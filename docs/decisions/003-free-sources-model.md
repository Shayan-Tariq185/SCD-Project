# ADR 003: Free evidence sources and a trainable small model

Status: IN_PROGRESS (proposed; access blocked pending human checks).
Context: Windows/16 GB/no GPU and no spending. At least three source platforms,
1,500 useful deduplicated cards and an actually fine-tuned 1B-3B model are required.
Options: public official APIs; restricted scraping; paid model/compute (unauthorized).
Decision: HN Firebase, GitHub REST and Stack Exchange API. Description p1 lists
"YC directory, Hacker News, GitHub, Product Hunt or Reddit". Stack Exchange is
an extension proposed by the master guide, not a source named by the teacher.
Flag for teacher clarification if that list is exclusive; replace with a permitted
official source by reviewed decision if needed. Q&A is problem evidence, not a
fictional launched startup. Preserve type, URL, license, attribution and unknowns.

Target initially ~500 usable cards/platform, actual total >=1,500; provenance
groups handle cross-posts independently of platform counts. M5 controls runtime
egress, quotas, caching, redirects and sanitization. Snapshot only permitted text.

Candidate: Qwen/Qwen2.5-1.5B-Instruct, model card Apache 2.0. Real QLoRA/LoRA on
free Colab (Kaggle backup), immutable revision after smoke. >=300 training examples
after grouped splitting and >=60 human-checked held-out rows; aim >=420 total.
Each human checks >=30; no scorer-training overlap with verdict calibration ideas.
Merge our adapter, test CPU export and serve our artifact; no base-only substitute.
Gemini is a hosted free-tier candidate, not a tested model ID. Provisioning-only
human preflight precedes M5; later every runtime hosted request goes through M5.

Cost: quota/GPU availability and CPU latency are unknown. No measured performance
claims. Record blocker instead of enabling billing or substituting mock evidence.
Verification: human access probes Phase 0; actual ingestion, training and identical
base/fine-tuned/hosted held-out comparison in later phases. AI drafted.

