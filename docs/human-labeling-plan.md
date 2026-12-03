# Human queries and labeling plan

Status: AWAITING_USER_VERIFICATION; no real sample cards or human labels supplied.

Retrieval: Mahrukh supplies permitted sample cards from HN/GitHub/Stack Exchange
with stable IDs and source metadata. Each human reads samples, independently
writes >=10 useful queries and records relevant card IDs and why. Version the
knowledge snapshot. Later run Recall@5 and/or nDCG@5 against a stored baseline.
Do not equate the model-generated query drafts with teacher-required handwritten
queries. Worksheet is `docs/handoffs/retrieval-query-worksheet.csv`; empty rows
are prompts to fill, not completed queries.

Scorer: collect >=420 usable rows as an initial target, group by idea across
train/validation/test, retain >=300 actual training rows plus >=60 hand-checked
held-out rows covering six dimensions and score levels. Humans each check >=30,
record name/date/original score/correction/reason; revisit shortages after grouping.
All variants of a held-out idea stay out of training. Pin rubric/model/prompt/data
versions. Report native raw model validity separately from repaired/fallback output.

Verdict: independently label a separate proposed >=24 ideas with profiles,
gate facts and evidence; include GO, NO-GO, borderline and thin evidence. Each
member writes their own label before reconciliation. Record both labels, names,
disagreement reasons and final consensus; split tuning and untouched holdout.
No calibration idea/variant enters scorer training. Tune weights/thresholds/floor
only on tuning set, report before/after confusion matrices and harmful false-GO
on holdout. Labels must be actual human judgment, never AI-generated signatures.

Agreement: Member1 reports Mahrukh agreed to the described evaluation plan
(2026-12-03). Record as reported verbal agreement; no actual human labels,
queries, signatures or GitHub review are inferred. Collection/evaluation waits
for the respective approved phases. No measured quality results exist.

