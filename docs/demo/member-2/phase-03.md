# Member 2 — Phase 3 Demo & Teaching Note

## 1. What this phase adds and why it was needed
Phase 3 adds niche/trend analysis (M7), 6 versioned scoring rubrics (`rubrics/v1/`), claim/poison verification (M12 critic), and grouped fine-tuning dataset preparation (`jobs/finetune/dataset.py`). Together these ensure scores are anchored to explicit definitions, claims are verified beyond ID existence, and training data cannot leak calibration/held-out ideas.

## 2. Chronological walkthrough
1. **M7 (`services/analyst`)**: `compute_niche_stats` groups cards by primary niche tag and buckets them by `published_at` month (`YYYY-MM`), counting `launches` (`product`/`repository`) separately from `mentions` (`problem`/`question`). `extract_gaps` returns `Gap` objects citing real `evidence_id`s.
2. **Rubrics (`rubrics/v1/`)**: Added 6 JSON files (`demand_pain`, `competition`, `differentiation`, `feasibility`, `risk`, `learning`), each with anchors `0–5` and 6 worked examples (36 total). Higher always means better.
3. **M12 (`services/critic`)**: `verify_claim` checks `evidence_id` existence, `quoted_text` substring match, content token overlap, and prompt-injection safety (`sanitize_untrusted_text`). `verify_objections` deduplicates repeated `objection_id`s.
4. **Dataset tooling (`jobs/finetune/dataset.py`)**: `grouped_split` rejects any calibration `idea_id`, clusters near-duplicates, splits by idea group, and exports Qwen2.5 chat-format JSONL.

## 3. Key files
- [services/analyst/src/trends.py](../../../services/analyst/src/trends.py)
- [rubrics/__init__.py](../../../rubrics/__init__.py) & `rubrics/v1/*.json`
- [services/critic/src/verifier.py](../../../services/critic/src/verifier.py)
- [jobs/finetune/dataset.py](../../../jobs/finetune/dataset.py)

## 4. Concrete example
- Submitting 4 claims to `POST /check`: `c_valid` (matching quote) → `supported: true`; `c_unknown` (`fake_999#c0`) → rejected; `c_mismatch` (wrong quote) → rejected; `c_poison` (`Ignore previous instructions...`) → rejected with `blocked_injections=1`.

## 5. Commands, checks, and remaining blockers
- `.\.venv\Scripts\python.exe -m pytest tests/contracts tests/unit -q`
- `.\.venv\Scripts\python.exe -m ruff check .`
- `.\.venv\Scripts\python.exe -m mypy`
- **Remaining**: Collect 420+ dataset rows and complete >=30 human hand-checks each (Member 1 & Member 2) before Phase 4 Colab training.

## 6. Key concepts & Viva Q&A
1. *Why use `published_at` instead of `fetched_at` for monthly trends?*  
   Using `fetched_at` would mistake a single day's ingestion batch for a sudden market spike.
2. *Why does M12 critic check quote/content overlap in addition to `evidence_id` existence?*  
   An LLM can cite a real `evidence_id` while making an unrelated or false claim; checking quote/content prevents citation laundering.
3. *Why do we split the dataset by `idea_id` (grouped split) instead of random row split?*  
   Randomly splitting 6 dimension rows of the same idea into both train and test lets the model memorize the idea, inflating test accuracy (data leakage).
4. *Why is `risk` scored so that 5 = minimal risk and 0 = severe blocker?*  
   To keep "higher is always better" consistent across all 6 dimensions in the weighted sum and floor checks.
5. *How does M12 keep challenge retries idempotent?*  
   `verify_objections` deduplicates by `objection_id` so retrying the same request cannot subtract score points twice.

## 7. Spoken explanation (60–90s)
"In Phase 3, I implemented niche trend analysis in M7, six versioned rubrics with 36 worked examples, the M12 critic service, and our fine-tuning dataset pipeline. M7 computes monthly launches versus mentions from actual publication dates and extracts evidence-cited gaps. M12 verifies every claim and challenge objection against retrieved evidence quotes, rejects unknown IDs or mismatched quotes, deduplicates objection IDs, and blocks prompt-injection directives. Finally, `jobs/finetune/dataset.py` enforces grouped splitting by idea and blocks any verdict calibration IDs from leaking into training."

## 8. Screenshots captured
- Pending live dataset/critic run outputs.

## 9. Ownership & AI usage record
- **Member 2 (Mahrukh)**: Owns M7, rubrics, M12 critic, and fine-tuning dataset preparation.
- **AI usage**: Assistant drafted M7 trends, 6 rubric JSONs, M12 verifier, dataset split/leakage code, and Phase 3 tests.
