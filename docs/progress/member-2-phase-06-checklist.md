# Member 2 — Phase 6 Checklist

Phase: **6 — Complete CI gates and joint acceptance measurements**  
Overall Status: `AWAITING_USER_VERIFICATION`

| Requirement | Owning File(s) | Verification Method | Actual Result / Evidence Path | Status |
|---|---|---|---|---|
| Behavior & retrieval CI gate wired into `required-ci-gate` | `.github/workflows/ci.yml` | PR `member-2 -> dev` (`E04`, `E05`) | Added `behavior-and-retrieval-gate` running `jobs.evaluation --suite behavior` | `AWAITING_USER_VERIFICATION` |
| NetworkPolicy `netcheck` diagnostic | `scd_shared/netcheck.py`, `tests/unit/test_member2_phase6_gates.py` | Offline unit test + human Minikube E11 run | Tested offline; pending live Calico E11 run with Member 1 | `AWAITING_USER_VERIFICATION` |
| Hosted M5 check script | `scripts/check-hosted.ps1` | Human runs against M5 | Prints model/status/tokens/cost without echoing keys | `AWAITING_USER_VERIFICATION` |
| Conflict exercise baseline | `docs/conflict-demo.md` | Both members create PRs & resolve (`E03`) | Baseline file created; pending joint PR conflict exercise | `AWAITING_USER_VERIFICATION` |
| Phase 6 demo & teaching note | `docs/demo/member-2/phase-06.md` | File inspection | Created with evaluation, gate, and viva Q&As | `VERIFIED_AWAITING_APPROVAL` |
