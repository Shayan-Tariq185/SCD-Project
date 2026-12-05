# Member 2 — Phase 3 Checklist

Phase: **3 — Trends, versioned rubrics, critic and dataset preparation**  
Overall Status: `AWAITING_USER_VERIFICATION`

| Requirement | Owning File(s) | Verification Method | Actual Result / Evidence Path | Status |
|---|---|---|---|---|
| M7 niche clustering, monthly launches/mentions & real `Gap` IDs | `services/analyst/src/trends.py`, `services/analyst/src/main.py` | `pytest tests/unit/test_member2_phase3_rubrics_critic.py` | Uses `published_at`, distinguishes launches vs mentions, cites `card_id#c0` | `AWAITING_USER_VERIFICATION` |
| 6 versioned rubrics (`0-5` anchors + `>=36` worked examples) | `rubrics/v1/*.json`, `rubrics/__init__.py` | `pytest` rubric coverage check | 6 dimensions × 6 score levels = 36 examples | `AWAITING_USER_VERIFICATION` |
| M12 critic (ID check, quote match, injection block, deduplicated objections) | `services/critic/src/verifier.py`, `services/critic/src/main.py` | `pytest` critic + poison fixture test | Rejects unknown IDs/mismatched quotes, blocks injection, deduplicates objections | `AWAITING_USER_VERIFICATION` |
| Dataset grouped split, leakage guard & chat JSONL export | `jobs/finetune/dataset.py` | `pytest` grouped split & leakage test | Blocks calibration `idea_id`s, groups near-duplicates, exports chat JSONL | `AWAITING_USER_VERIFICATION` |
| 420+ dataset collection & 60+ human-checked held-out labels | `data/finetune/` | Human + hosted draft CLI + 30+ checks each | Pending human dataset collection & hand-checks | `AWAITING_USER_VERIFICATION` |
| Phase 3 demo & teaching note | `docs/demo/member-2/phase-03.md` | File inspection | Written with leakage, rubric, critic, and viva Q&As | `VERIFIED_AWAITING_APPROVAL` |
