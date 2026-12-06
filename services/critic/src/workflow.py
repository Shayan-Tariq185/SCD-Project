"""Deterministic citation/lexical screening, not a semantic truth or model-quality claim."""

import hashlib
import re
from typing import cast

from contracts.models import DIMENSIONS, Abstention, Dimension, Evidence
from contracts.verdict import Objection
from contracts.workflows import AgentReply, RejectedScore, WorkflowCriticReply
from services.critic.src.verifier import ClaimItem, verify_claim


def critique_context(context: dict) -> WorkflowCriticReply:
    evidence = {item["evidence_id"]: Evidence.model_validate(item) for item in context["evidence"]}
    rejected: list[RejectedScore] = []
    for candidate in context["scored"]:
        candidate_id = candidate["candidate"]["id"]
        for value in candidate["replies"]:
            reply = AgentReply.model_validate(value)
            for score in reply.scores:
                if isinstance(score, Abstention):
                    continue
                verdict = verify_claim(
                    ClaimItem(claim_id=f"{candidate_id}:{score.dimension}", text=score.reason,
                              evidence_ids=score.evidence_ids), evidence
                )
                if not verdict["supported"]:
                    rejected.append(RejectedScore(
                        candidate_id=candidate_id, dimension=score.dimension,
                        reason=f"Critic citation/text screen rejected this score: {verdict['reason']}",
                    ))

    objections: list[Objection] = []
    feedback = "Automated citation and text-overlap screening; inspect source meaning before relying on it."
    revision = context.get("revision")
    if revision:
        text = revision["text"]
        prefix, separator, reason = text.partition(":")
        if not separator or prefix.strip() not in DIMENSIONS:
            feedback += " Challenge needs a dimension prefix and bracketed evidence IDs; no score penalty applied."
        else:
            dimension = cast(Dimension, prefix.strip())
            refs = sorted(set(re.findall(r"\[([^\]\r\n]{1,200})\]", reason)))
            claim_text = re.sub(r"\[[^\]\r\n]*\]", "", reason).strip()
            checked = verify_claim(
                ClaimItem(claim_id="challenge", text=claim_text or reason, evidence_ids=refs), evidence
            )
            identity = hashlib.sha256(
                f"{dimension}:{claim_text}:{','.join(refs)}".encode()
            ).hexdigest()[:32]
            objections.append(Objection(
                id=f"user-{identity}", dimension=dimension, supported=checked["supported"],
                evidence_ids=checked["valid_evidence_ids"],
                reason=f"{claim_text or reason} (citation/text screen: {checked['reason']})"[:2000],
            ))
    return WorkflowCriticReply(
        assessment_id=context["assessment_id"], objections=objections,
        rejected_scores=rejected, feedback=feedback,
    )
