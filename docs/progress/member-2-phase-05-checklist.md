# Member 2 — Phase 5 Checklist

Phase: **5 — Validation agents, AgenticOps and real integration**  
Overall Status: `AWAITING_USER_VERIFICATION`

| Requirement | Owning File(s) | Verification Method | Actual Result / Evidence Path | Status |
|---|---|---|---|---|
| M9 4 parallel validation agents (`demand`, `competition`, `feasibility`, `risk`) | `services/validators/src/agents.py`, `services/validators/src/main.py` | `pytest tests/unit/test_member2_phase5_validators_agentops.py` | Returns 6 mapped scores (`AgentReply`), effort hours, risk blockers, and timeout abstentions | `AWAITING_USER_VERIFICATION` |
| M13 persistent JSONL traces, secret redaction, replay isolation, metrics & drift | `services/agentops/src/store.py`, `services/agentops/src/main.py` | `pytest` AgenticOps tests | Redacts secrets, preserves originals on replay, tracks `$0` + tokens, computes drift | `AWAITING_USER_VERIFICATION` |
| Evaluation job suites (`behavior`, `retrieval`, `model-import`) | `jobs/evaluation/suites.py`, `jobs/evaluation/__main__.py` | `pytest` evaluation CLI test | Writes machine-readable JSON reports and enforces exit codes | `AWAITING_USER_VERIFICATION` |
| Live integrated run & Kubernetes telemetry screenshots (`E18–E20`) | `docs/evidence/` | Human runs integrated Compose/K8s stack with Member 1 | Pending live cluster integration (`E18–E20`) | `AWAITING_USER_VERIFICATION` |
| Phase 5 demo & teaching note | `docs/demo/member-2/phase-05.md` | File inspection | Created with end-to-end validation walkthrough & viva Q&As | `VERIFIED_AWAITING_APPROVAL` |
