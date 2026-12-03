# Member 1 real samples and handwritten queries

Phase0 only. No search server, database, embedding or model is involved.
Human runs `py -3.12 scripts/phase0_samples.py` from cloned repository root.
It performs at most eight sequential public official API requests with timeouts,
no API key, package install, retry or linked-page crawling. It saves up to five
Show HN submissions, five productivity repositories and five programming questions.
Three sample platforms remain the proposed guide choice; teacher source-list
clarification is still recorded in ADR003. No claim of 1500-card ingestion.

Outputs: `docs/evidence/phase-00-samples/cards.json`, `snapshot-id.txt` and readable
`read-samples.txt`. No source data exists until the human runs the script.
An error saves partial observations and stops; report it before rerunning.
Existing snapshots are preserved and reused without new calls. Do not delete a
snapshot casually because handwritten query/card references need to stay stable.

Read the real titles, descriptions, question bodies and attribution. Manually
open source links as needed. Title-only HN records may not support a useful query;
do not infer unmentioned capabilities, audience, funding or product launch status.
If samples are too thin to support useful queries, report that and improve the
sample selection rather than count invented relevance. Repeated source origins
need human provenance grouping later; platform count alone is not independence.

Write ten useful searches in your own words in the existing worksheet:
`docs/handoffs/retrieval-query-worksheet.csv`, Member1 rows only.
For each: query_human_written, relevant_card_ids (semicolon-separated), exact
snapshot_version from snapshot-id.txt, source_urls, relevance_reason and your real
human_name_date. Leave Mahrukh's rows for her. No assistant-written query should
be labeled human-written. The same card may be relevant to different useful
queries; avoid ten trivial paraphrases simply to meet the count.

Send the script summary first so the assistant can inspect the actual local
snapshot before guiding the writing step. A script exit0 means collection,
not human query completion, source-license acceptance or measured retrieval quality.
Phase1+ schema mapping/indexing must preserve these card IDs or record an explicit
reviewed migration map; expected relevant IDs will be checked against indexed data.
