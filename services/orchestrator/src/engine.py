"""Checkpointed M3 coordinator; operational summaries only, no hidden reasoning trace."""

import asyncio
import copy
import time
from uuid import uuid4

from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from contracts.models import Abstention, DimensionScore, Profile, Versions
from contracts.verdict import ChallengeAssessment, EngineVerdict, VerdictRequest
from contracts.workflows import (
    AgentReply,
    Gap,
    IdeationInput,
    SearchReply,
    WorkflowCriticReply,
    WorkflowStart,
    usage,
)
from services.ideation.src.debate import debate
from services.profile.src.accounts_repository import (
    AccountProfile,
    IdeaRecord,
    IdeaVersion,
    VerdictReference,
)

from .providers import LIVE_DISPATCH_SECONDS
from .store import TERMINAL, Store, digest

AGENTS = ("demand", "competition", "feasibility", "risk")
ALLOWANCE = usage(requests=1, tokens=2000, pages=3, steps=1).model_dump()


class Coordinator:
    def __init__(self, store: Store, provider, verdict_call, config_call):
        self.store, self.provider = store, provider
        self.verdict_call, self.config_call = verdict_call, config_call

    async def start(self, owner, key, payload: WorkflowStart, kind="validate", revision=None):
        # No provider capability probe here: an unaffordable run must not invoke a model.
        with Session(self.store.engine) as db:
            profile = db.get(AccountProfile, owner)
            if (
                profile is None
                or profile.owner_id != owner
                or profile.version != payload.profile_version
            ):
                raise HTTPException(409, "Save/reload the current profile before starting")
            data = {
                "profile": Profile.model_validate(profile.payload).model_dump(mode="json"),
                "kind": kind,
                "mode": self.provider.mode,
                "caps": payload.caps.model_dump(),
                "customer": payload.customer,
                "query": payload.query,
                "seed_run_id": payload.seed_run_id,
                "revision": revision,
                "debate_rounds": payload.debate_rounds,
                "source_idea_version": payload.idea_version or 0,
                "notice": "SYNTHETIC REPLAY: no model calls, no real evidence evaluation"
                if self.provider.mode == "replay"
                else "Live integration requires partner provenance",
            }
            if payload.idea_id:
                idea = db.get(IdeaRecord, payload.idea_id)
                if idea is None or idea.owner_id != owner:
                    raise HTTPException(404, "Idea not found")
                if idea.version != payload.idea_version:
                    raise HTTPException(409, "Idea version changed")
                data["idea"] = {"id": idea.id, "version": idea.version, **idea.payload}
                if revision:
                    data["idea"]["version"] += 1
                    if kind == "whatif":
                        data["idea"]["description"] += "\nRevised scope: " + revision["text"]
            elif payload.title and payload.description:
                data["idea"] = {
                    "id": "new",
                    "version": 1,
                    "title": payload.title,
                    "description": payload.description,
                }
            elif kind != "discover" or not payload.query:
                raise HTTPException(422, "Choose a saved idea or supply title and description")
            else:
                data["idea"] = {
                    "id": "new",
                    "version": 1,
                    "title": payload.query[:200],
                    "description": payload.query,
                }
        return self.store.create(owner, key, data)

    async def operation(self, run_id, name, context, grant):
        if grant["state"] == "SETTLED" and grant["output"] is not None:
            return grant["output"]
        if grant["state"] != "RESERVED":
            self.store.uncertain(run_id, name)
            raise HTTPException(409, "Previous dispatch requires reconciliation, not a blind retry")
        try:
            if self.provider.mode == "replay":
                receipt = self.store.receipt(grant)
                if not receipt.get("authorized"):
                    raise HTTPException(409, "Reservation already claimed")
            # Live M5 must claim this capability BEFORE spending, then settle actual usage.
            credential = {key: value for key, value in grant.items() if key != "state"}
            result = await asyncio.wait_for(
                self.provider.dispatch(name.split(":")[-1], context, credential),
                LIVE_DISPATCH_SECONDS if self.provider.mode == "live" else 35,
            )
            if self.provider.mode == "replay":
                self.store.receipt(grant, result["actual"], result["output"])
            self.store.save_output(run_id, name, result["output"])
            return result["output"]
        except Exception:
            self.store.uncertain(run_id, name)
            raise

    async def batch(self, run_id, operations, context):
        allowances = {op: ALLOWANCE for op in operations}
        if self.provider.mode == "live":
            for op in operations:
                role = op.rsplit(":", 1)[-1]
                if role in AGENTS:
                    dimensions = 2 if role in {"competition", "feasibility"} else 1
                    # Per dimension: native attempt + JSON retry + hosted count + generation.
                    # Held capacity is returned only after actual per-call receipts.
                    allowances[op] = usage(
                        requests=4 * dimensions, tokens=10240 * dimensions, steps=1
                    ).model_dump()
                elif role in {"ideator", "gap_analyst", "skeptic"}:
                    allowances[op] = usage(requests=2, tokens=8192, steps=1).model_dump()
        grants = self.store.reserve(run_id, allowances)
        if grants is None:
            return None
        results = await asyncio.gather(
            *(self.operation(run_id, op, context, grants[op]) for op in operations),
            return_exceptions=True,
        )
        if any(isinstance(value, BaseException) for value in results):
            raise HTTPException(503, "A provider dispatch failed; inspect the retained usage state")
        return dict(zip(operations, results))

    def seed(self, run):
        seed_id = run.get("seed_run_id")
        if not seed_id:
            return None
        seed = self.store.get(seed_id, run["profile"]["user_id"])
        if (
            seed["state"] != "COMPLETED"
            or seed["mode"] != run["mode"]
            or time.time() - seed.get("completed_at", 0) > 300
        ):
            return None
        # Every run still has its own identity/version metadata; only unchanged component inputs reuse.
        return seed

    async def drive(self, run_id):
        worker = uuid4().hex
        if not self.store.lease(run_id, worker):
            return
        try:
            run = self.store.get(run_id)
            if run["state"] in TERMINAL or run["state"] == "WAITING_APPROVAL":
                return
            if run["state"] == "CREATED":
                if not run.get("customer"):
                    self.store.clarify(run_id, worker)
                    return
                run = self.store.checkpoint(run_id, worker, "RETRIEVING")
            if run["state"] == "CLARIFYING":
                return
            artifacts = run["artifacts"]
            if "capabilities" not in artifacts:
                caps = await self.provider.capabilities()
                settings = await self.config_call()
                versions = {
                    "engine": settings["engine_version"],
                    "config": settings["configs"][run["profile"]["goal"]]["version"],
                }
                artifacts = {
                    **artifacts,
                    "capabilities": caps.model_dump(),
                    "decision_versions": versions,
                }
                run = self.store.checkpoint(run_id, worker, run["state"], artifacts)
            seed = self.seed(run)
            context = {
                "run_id": run_id,
                "profile": run["profile"],
                "idea": run["idea"],
                "customer": run["customer"],
                "query": run.get("query"),
                "versions": {**artifacts["capabilities"], **artifacts["decision_versions"]},
                "assessment_id": run_id,
                "revision": run.get("revision"),
            }
            retrieval_key = digest(
                {
                    "idea": {k: run["idea"][k] for k in ("title", "description")},
                    "query": run.get("query"),
                    "customer": run["customer"],
                    "versions": artifacts["capabilities"],
                    "decision_versions": artifacts["decision_versions"],
                    "interests": run["profile"]["interests"],
                    "mode": run["mode"],
                }
            )
            if run["state"] == "RETRIEVING":
                if run["kind"] == "challenge":
                    source = self.store.get(
                        run["revision"]["source_run_id"], run["profile"]["user_id"]
                    )
                    if source["artifacts"]["capabilities"] != artifacts["capabilities"]:
                        raise ValueError(
                            "Challenge snapshot/model changed; start a fresh validation"
                        )
                    artifacts.update(
                        {name: source["artifacts"][name] for name in ("search", "scored")}
                    )
                    artifacts["source_challenge"] = source["artifacts"]["challenge"]
                    run = self.store.checkpoint(run_id, worker, "SCORING", artifacts)
                    run = self.store.checkpoint(run_id, worker, "CRITIQUING")
            if run["state"] == "RETRIEVING":
                if seed and seed["artifacts"].get("retrieval_key") == retrieval_key:
                    search = seed["artifacts"]["search"]
                    self.store.note(
                        run_id, "cache", "Reused unchanged retrieval snapshot within 300-second TTL"
                    )
                else:
                    result = await self.batch(run_id, ["search"], context)
                    if result is None:
                        return
                    search = SearchReply.model_validate(result["search"]).model_dump(mode="json")
                if search["snapshot"] != artifacts["capabilities"]["snapshot"]:
                    raise ValueError("Evidence snapshot changed during retrieval")
                artifacts.update(search=search, retrieval_key=retrieval_key)
                if run["kind"] == "discover":
                    result = await self.batch(run_id, ["gaps"], {**context, **search})
                    if result is None:
                        return
                    gaps = [Gap.model_validate(g) for g in result["gaps"].get("items", [])[:10]]
                    debate_input = IdeationInput(
                        query=run["query"],
                        profile=run["profile"],
                        gaps=gaps,
                        evidence=search["evidence"],
                        rounds=run["debate_rounds"],
                    )

                    async def call(role, body):
                        operation = f"debate:{body['round']}:{role}"
                        out = await self.batch(run_id, [operation], {**context, **body})
                        if out is None:
                            raise HTTPException(409, "Debate paused for approval")
                        return out[operation]

                    proposals = await debate(debate_input, call)
                    artifacts["proposals"] = proposals
                    # Validate every surviving proposal, not just the first in a ranked list.
                    artifacts["candidates"] = proposals["items"]
                else:
                    artifacts["candidates"] = [run["idea"]]
                run = self.store.checkpoint(run_id, worker, "SCORING", artifacts)
            artifacts = run["artifacts"]
            if run["state"] == "SCORING":
                scored = []
                agent_cache = {}
                for i, candidate in enumerate(artifacts["candidates"]):
                    score_context = {**context, "idea": candidate, **artifacts["search"]}
                    names = [f"candidate{i}:{agent}" for agent in AGENTS]
                    keys = {agent: self.agent_key(agent, score_context) for agent in AGENTS}
                    old_cache = seed["artifacts"].get("agent_cache", {}) if seed else {}
                    needed = [
                        name for agent, name in zip(AGENTS, names) if keys[agent] not in old_cache
                    ]
                    if len(needed) < len(names):
                        self.store.note(
                            run_id,
                            "cache",
                            f"Reused {len(names) - len(needed)} unchanged validator outputs",
                        )
                    results = await self.batch(run_id, needed, score_context) if needed else {}
                    if results is None:
                        return
                    replies = []
                    for agent, name in zip(AGENTS, names):
                        try:
                            reply = AgentReply.model_validate(
                                old_cache[keys[agent]]
                                if keys[agent] in old_cache
                                else results[name]
                            )
                            self.check_reply(
                                reply,
                                agent,
                                artifacts["capabilities"],
                                artifacts["search"]["evidence"],
                            )
                        except (ValidationError, ValueError):
                            # One bounded schema retry, charged separately, then explicit failure.
                            retry = await self.batch(run_id, ["retry:" + name], score_context)
                            if retry is None:
                                return
                            try:
                                reply = AgentReply.model_validate(retry["retry:" + name])
                                self.check_reply(
                                    reply,
                                    agent,
                                    artifacts["capabilities"],
                                    artifacts["search"]["evidence"],
                                )
                            except (ValidationError, ValueError):
                                dims = {
                                    "demand": ["demand_pain"],
                                    "competition": ["competition", "differentiation"],
                                    "feasibility": ["feasibility", "learning"],
                                    "risk": ["risk"],
                                }[agent]
                                versions = {
                                    "rubric": artifacts["capabilities"]["rubric"],
                                    "prompt": artifacts["capabilities"]["prompt"],
                                    "model": artifacts["capabilities"]["model"],
                                    "engine": "m11-v1",
                                    "config": "unavailable",
                                    "profile": str(run["profile"]["version"]),
                                    "idea": str(run["idea"]["version"]),
                                    "evidence_snapshot": artifacts["capabilities"]["snapshot"],
                                }
                                reply = AgentReply.model_validate(
                                    {
                                        "agent": agent,
                                        "scores": [
                                            Abstention.model_validate(
                                                dict(
                                                    dimension=d,
                                                    status="ABSTAINED",
                                                    reason="Invalid producer output after one schema retry",
                                                    missing=["valid_dimension_output"],
                                                    evidence_ids=[],
                                                    versions=versions,
                                                )
                                            ).model_dump()
                                            for d in dims
                                        ],
                                    }
                                )
                        replies.append(reply.model_dump(mode="json"))
                        agent_cache[keys[agent]] = reply.model_dump(mode="json")
                    scored.append({"candidate": candidate, "replies": replies})
                run = self.store.checkpoint(
                    run_id, worker, "CRITIQUING", {"scored": scored, "agent_cache": agent_cache}
                )
            if run["state"] == "CRITIQUING":
                result = await self.batch(
                    run_id,
                    ["critic"],
                    {**context, "scored": run["artifacts"]["scored"], **run["artifacts"]["search"]},
                )
                if result is None:
                    return
                critique = WorkflowCriticReply.model_validate(result["critic"])
                if critique.assessment_id != run_id:
                    raise ValueError("Critic returned another assessment's result")
                screened = self.screen_scores(run, critique)
                challenge = ChallengeAssessment(
                    assessment_id=run_id, objections=critique.objections
                )
                previous = run["artifacts"].get("source_challenge", {}).get("objections", [])
                challenge = ChallengeAssessment.model_validate(
                    {
                        "assessment_id": run_id,
                        "objections": previous + [o.model_dump() for o in challenge.objections],
                    }
                )
                run = self.store.checkpoint(
                    run_id, worker, "DECIDING", {
                        "challenge": challenge.model_dump(), "scored": screened,
                        "critic_rejections": [item.model_dump() for item in critique.rejected_scores],
                        "critic_feedback": critique.feedback,
                    }
                )
            if run["state"] == "DECIDING":
                settings = await self.config_call()
                expected = run["artifacts"]["decision_versions"]
                if (
                    settings["engine_version"] != expected["engine"]
                    or settings["configs"][run["profile"]["goal"]]["version"] != expected["config"]
                ):
                    raise ValueError("Decision configuration changed during run")
                results = []
                for scored in run["artifacts"]["scored"]:
                    assessment = self.assessment(run, scored, settings)
                    decision = EngineVerdict.model_validate(await self.verdict_call(assessment))
                    results.append(
                        {
                            "candidate": scored["candidate"],
                            "request": assessment.model_dump(mode="json"),
                            "decision": decision.model_dump(mode="json"),
                        }
                    )
                results.sort(
                    key=lambda r: (r["decision"]["verdict"] == "GO", r["decision"]["score"] or 0),
                    reverse=True,
                )
                self.publish(run_id, worker, results)
        except Exception:
            # No exception text: remote errors can contain private prompts/credentials.
            current = self.store.get(run_id)
            if current["state"] not in TERMINAL | {"WAITING_APPROVAL"}:
                self.store.checkpoint(
                    run_id,
                    worker,
                    "FAILED",
                    {"failure": "Dependency output invalid or unavailable; no verdict published"},
                )
        finally:
            self.store.release_lease(run_id, worker)

    @staticmethod
    def screen_scores(run, critique):
        """Replace only explicitly rejected candidate/dimensions with visible abstentions."""
        scored = copy.deepcopy(run["artifacts"]["scored"])
        targets = {(item["candidate"]["id"], score["dimension"])
                   for item in scored for reply in item["replies"] for score in reply["scores"]}
        caps = run["artifacts"]["capabilities"]
        versions = Versions(
            **run["artifacts"]["decision_versions"], rubric=caps["rubric"], prompt=caps["prompt"],
            model=caps["model"], evidence_snapshot=caps["snapshot"],
            profile=str(run["profile"]["version"]), idea=str(run["idea"]["version"]),
        )
        for rejection in critique.rejected_scores:
            if (rejection.candidate_id, rejection.dimension) not in targets:
                raise ValueError("Critic rejected an unknown candidate or dimension")
            for item in scored:
                if item["candidate"]["id"] != rejection.candidate_id:
                    continue
                for reply in item["replies"]:
                    reply["scores"] = [
                        Abstention(
                            dimension=rejection.dimension, status="ABSTAINED", reason=rejection.reason,
                            missing=["supported_score_reason"], evidence_ids=[], versions=versions,
                        ).model_dump(mode="json")
                        if score["dimension"] == rejection.dimension else score
                        for score in reply["scores"]
                    ]
                    if rejection.dimension == "feasibility" and reply["agent"] == "feasibility":
                        reply["estimated_effort_hours"] = None
        return scored

    @staticmethod
    def check_reply(reply, agent, capabilities, evidence):
        if reply.agent != agent:
            raise ValueError("Agent identity mismatch")
        for score in reply.scores:
            if not set(score.evidence_ids) <= {e["evidence_id"] for e in evidence}:
                raise ValueError("Unknown citation")
            if isinstance(score, DimensionScore) and (
                score.rubric_version != capabilities["rubric"]
                or score.prompt_version != capabilities["prompt"]
                or score.model not in {capabilities["model"], capabilities["hosted_model"]}
            ):
                raise ValueError("Unacknowledged score provenance")

    @staticmethod
    def agent_key(agent, context):
        fields = {
            "demand": ("interests",),
            "competition": (),
            "feasibility": (
                "skills",
                "interests",
                "hours_per_week",
                "weeks_available",
                "team_size",
                "compute",
                "goal",
            ),
            "risk": ("skills", "compute"),
        }[agent]
        return digest(
            {
                "agent": agent,
                "idea": {k: context["idea"][k] for k in ("title", "description")},
                "profile": {key: context["profile"][key] for key in fields},
                "owner": context["profile"]["user_id"],
                "customer": context["customer"],
                "versions": context["versions"],
                "evidence": context["evidence"],
            }
        )

    @staticmethod
    def assessment(run, scored, settings):
        replies = [AgentReply.model_validate(r) for r in scored["replies"]]
        scores = [score.model_dump(mode="json") for reply in replies for score in reply.scores]
        evidence = run["artifacts"]["search"]["evidence"]
        used_ids = {key for score in scores for key in score["evidence_ids"]}
        for objection in run["artifacts"]["challenge"]["objections"]:
            if objection["supported"]:
                used_ids.update(objection["evidence_ids"])
        used = [e for e in evidence if e["evidence_id"] in used_ids]
        groups = sorted({e["provenance_group"] for e in used})
        platforms = sorted({e["source"] for e in used})
        caps = run["artifacts"]["capabilities"]
        profile = run["profile"]
        facts = {
            "independent_sources": len(groups),
            "platform_count": len(platforms),
            "provenance_groups": groups,
            "platforms": platforms,
            "estimated_effort_hours": next(
                r.estimated_effort_hours for r in replies if r.agent == "feasibility"
            ),
            "available_hours": profile["hours_per_week"]
            * profile["weeks_available"]
            * profile["team_size"],
            "risk_blocker": next(r.risk_blocker for r in replies if r.agent == "risk"),
            "duplicate_product_id": next(
                r.duplicate_product_id for r in replies if r.agent == "competition"
            ),
            "duplicate_product_name": next(
                r.duplicate_product_name for r in replies if r.agent == "competition"
            ),
            "same_user_core_features": next(
                r.same_user_core_features or False for r in replies if r.agent == "competition"
            ),
            "evidence_ids": sorted(used_ids),
        }
        versions = {
            "engine": settings["engine_version"],
            "config": settings["configs"][profile["goal"]]["version"],
            "rubric": caps["rubric"],
            "prompt": caps["prompt"],
            "model": "|".join(sorted({s["model"] for s in scores if "model" in s}))
            or caps["model"],
            "evidence_snapshot": caps["snapshot"],
            "profile": str(profile["version"]),
            "idea": str(run["idea"]["version"]),
        }
        return VerdictRequest.model_validate(
            {
                "idea_id": run["idea"]["id"],
                "version": run["idea"]["version"],
                "run_id": run["id"],
                "profile": profile,
                "scores": scores,
                "evidence": evidence,
                "facts": facts,
                "versions": versions,
                "challenge": run["artifacts"]["challenge"],
            }
        )

    def publish(self, run_id, worker, results):
        with self.store.transaction(run_id) as (db, row):
            if (
                row.lease_owner != worker
                or row.lease_until <= time.time()
                or row.state != "DECIDING"
            ):
                raise HTTPException(409, "Run no longer owns publication lease")
            profile = db.scalar(
                select(AccountProfile).where(AccountProfile.id == row.owner_id).with_for_update()
            )
            idea_id = row.payload["idea"]["id"]
            idea = db.scalar(select(IdeaRecord).where(IdeaRecord.id == idea_id).with_for_update())
            source_version = row.payload["source_idea_version"]
            if (
                profile is None
                or profile.version != row.payload["profile"]["version"]
                or (
                    source_version
                    and (
                        idea is None
                        or idea.owner_id != row.owner_id
                        or idea.version != source_version
                    )
                )
            ):
                row.state = "FAILED"
                self.store.event(
                    db, row, "stale", "Profile or idea changed; stale result was not published"
                )
                return
            row.payload["artifacts"]["results"] = results
            row.payload["completed_at"] = time.time()
            if row.payload["kind"] != "discover" and (
                source_version == 0 or row.payload.get("revision")
            ):
                value = row.payload["idea"]
                if idea:
                    idea.version = value["version"]
                    idea.payload = {"title": value["title"], "description": value["description"]}
                else:
                    db.add(
                        IdeaRecord(
                            id=idea_id,
                            owner_id=row.owner_id,
                            version=value["version"],
                            payload={"title": value["title"], "description": value["description"]},
                        )
                    )
                db.add(
                    IdeaVersion(
                        id=f"{idea_id}:{value['version']}",
                        owner_id=row.owner_id,
                        version=1,
                        payload={
                            "idea_id": idea_id,
                            "idea_version": value["version"],
                            "title": value["title"],
                            "description": value["description"],
                        },
                    )
                )
            row.state = "COMPLETED"
            self.store.event(
                db,
                row,
                "result",
                "Ranked decisions saved" if results else "No supported proposals found",
            )
            db.add(
                VerdictReference(
                    id=row.id,
                    owner_id=row.owner_id,
                    version=1,
                    payload={
                        "workflow_id": row.id,
                        "mode": row.payload["mode"],
                        "results": results,
                    },
                )
            )
