# Member 2 — Phase 2 Checklist

Phase: **2 — Real collection, controlled tools and measurable retrieval**  
Overall Status: `AWAITING_USER_VERIFICATION`

| Requirement | Owning File(s) | Verification Method | Actual Result / Evidence Path | Status |
|---|---|---|---|---|
| M5 allowlist, HTTPS-only, anti-SSRF, payload cap, sanitizer | `services/tools/src/security.py`, `services/tools/src/main.py` | `pytest tests/unit/test_member2_phase2_rag.py` | Blocks private/metadata IPs, non-allowlisted domains, and injection directives while auditing | `AWAITING_USER_VERIFICATION` |
| M4 normalizers (HN, GitHub, Stack Exchange) & M5-only fetching | `services/scouts/src/normalizer.py`, `services/scouts/src/main.py` | `pytest` normalizer unit checks | Preserves `record_type`, `license`, `attribution`, `provenance_group`, `stage=None` | `AWAITING_USER_VERIFICATION` |
| M6i deduplication, chunking, embedding, repeatable snapshot | `jobs/ingestion/pipeline.py`, `jobs/ingestion/__main__.py` | `pytest` idempotency check | Repeatable run reports `added=0, updated=0`, SHA-256 snapshot version | `AWAITING_USER_VERIFICATION` |
| Separate knowledge Alembic schema (`cards`, `chunks`, `niches`, `niche_stats`) | `services/kb/migrations/versions/0001_kb_schema.py` | File inspection & Postgres migration run | Separate `kb` branch history created | `AWAITING_USER_VERIFICATION` |
| M6 hybrid retrieval (keyword + dense + RRF + deterministic reranker) | `services/kb/src/retrieval.py`, `services/kb/src/main.py` | `pytest` hybrid search & filter checks | Supports `keyword`, `dense`, `hybrid` + `sources`/`niche`/`date_from` filters | `AWAITING_USER_VERIFICATION` |
| Retrieval evaluation (`Recall@5`, `nDCG@5`, regression gate) | `eval/retrieval/evaluate.py`, `eval/retrieval/baseline.json` | `pytest` evaluation & regression gate | Evaluates `Recall@5`/`nDCG@5` and fails on >0.05 drop | `AWAITING_USER_VERIFICATION` |
| Live 1,500+ card ingestion & 20+ human retrieval queries | `artifacts/kb-snapshot.json`, `docs/handoffs/retrieval-query-worksheet.csv` | Human runs `jobs.ingestion` + fills Mahrukh queries | Pending human live ingestion run (`E21`) | `AWAITING_USER_VERIFICATION` |
| Phase 2 demo & teaching note | `docs/demo/member-2/phase-02.md` | File inspection | Created with function walkthroughs & viva Q&As | `VERIFIED_AWAITING_APPROVAL` |
