# Member 2 — Phase 0 Checklist

Phase: **0 — Freeze contracts and prove the free path is possible**  
Overall Status: `AWAITING_USER_VERIFICATION`

| Requirement | Owning File(s) | Verification Method | Actual Result / Evidence Path | Status |
|---|---|---|---|---|
| Track `member-2` branch from `origin/dev` | Git branch `member-2` | `git branch --show-current` | Checked out on `member-2` from `origin/dev` (`af4bb73`) | `VERIFIED_AWAITING_APPROVAL` |
| Review shared contracts & ownership | `contracts/models.py`, `contracts/workflows.py`, `docs/handoffs/member-1-contracts.md` | Offline `pytest tests/contracts tests/unit -q` | Schema, IDs, abstention, and 4-agent mapping reviewed; awaiting local pytest run output | `AWAITING_USER_VERIFICATION` |
| Author Member 2 service & job handoff | `docs/handoffs/member-2-services.md` | File inspection & partner review | Written with ports, Dockerfiles, egress, DB boundaries, and initial estimates | `VERIFIED_AWAITING_APPROVAL` |
| Author data, source allowlist & split plan | `data/README.md` | File inspection | Allowlist (HN/GH/SE), `>=1500` card plan, grouped split (`>=300` train / `>=60` held-out) | `VERIFIED_AWAITING_APPROVAL` |
| Verify free hosted model API preflight (Member 2) | `.env` (private), `docs/evidence/phase-00-hosted-m2.json` | Human runs `scripts/preflight-hosted.ps1` | Pending Member 2's own Google AI Studio key check | `AWAITING_USER_VERIFICATION` |
| Verify free Colab GPU access (Member 2) | `docs/evidence/phase-00-gpu-m2.json` | Human checks `nvidia-smi` in Colab | Pending Member 2's Colab GPU check | `AWAITING_USER_VERIFICATION` |
| Write 10+ human retrieval queries (Member 2) | `docs/handoffs/retrieval-query-worksheet.csv` | Human reads `phase-00-samples/cards.json` and fills rows | Rows `Mahrukh,1..10` currently blank | `AWAITING_USER_VERIFICATION` |
| Phase 0 demo & teaching note | `docs/demo/member-2/phase-00.md` | File inspection | Created with all 9 required sections & 5+ viva Q&As | `VERIFIED_AWAITING_APPROVAL` |
