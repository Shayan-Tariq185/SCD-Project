# Shared schema skeleton

Phase1: `models.py` is the canonical Pydantic source, version `0.1.0-draft`.
Run `python -m contracts.export_schema` to regenerate `schema.json`; tests fail
if the checked-in schema drifts. Do not hand-edit a second implementation.
The following Phase0 history describes the original review skeleton.

`schema.json` is JSON Schema draft 2020-12, contract version `0.1.0-draft`.
It defines records once under `$defs`; select a record by local `$ref`.
It is a Phase 0 review skeleton, not a runtime package or complete OpenAPI document.
Business rules across records (exactly six unique dimensions, reference integrity,
budget transactions, weight sums and ownership) need Phase 1+ validation/tests.
Do not mistake JSON parsing/reference checks for full contract validation.

Examples use hypothetical data and are not collected evidence. The skeleton keeps
unknown stage/funding nullable, abstention separate from a score, and optional
aggregate score/confidence nullable for early-gate results. No rule engine lives here.
Mahrukh must acknowledge the handoff before integration interfaces change.

Phase 2 adds validated account/edit API inputs in accounts.py to the generated
schema; existing canonical records stay at 0.1.0-draft. Mahrukh acknowledgement
is pending before partner integration. Detailed endpoints/security/ownership:
[Phase 2 handoff](../docs/handoffs/member-1-phase-02.md). Canonical Verdict/Evidence
preview fixtures validate offline; they are not observed source/model results.

Phase3 adds contracts/verdict.py to the canonical export: internal assessment,
engine result, what-if and server rule settings. Existing0.1.0-draft fields stay
compatible; missing score dimensions become explicit abstentions. See
[Phase3 handoff](../docs/handoffs/member-1-phase-03.md) for strict metadata/source
bookkeeping and pending partner acknowledgement. Generated schema is not a
substitute for semantic evidence review or actual model evaluation.

Phase4 adds workflows.py to canonical export: starts/clarification/approval,
exact four-agent/six-dimension mapping, capabilities, gaps/proposals and scoped
reservation receipts. Protocol m1-workflow-v1 is proposed to the partner, awaiting
acknowledgement. Existing draft routes remain compatible. See
[Phase4 handoff](../docs/handoffs/member-1-phase-04.md).

Phase6 adds ReservationCall and ReservationCallSettlement for internal
authorize-call/settle-call routes. A claimed operation remains the parent budget;
each attempt needs separate atomic authorization. Duplicate dispatch is denied,
uncertain calls stay held and final usage must match the durable call receipts.
Provider adoption and human live verification remain pending.
