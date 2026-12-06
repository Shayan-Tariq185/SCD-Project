# Record A - Deterministic decisions

Submission summary of the detailed ADRs; human acceptance is not fabricated.

**Status:** Implemented in M11; human batch acceptance is not recorded as a signature.

**Context:** Model responses can be inconsistent and cannot safely own hard gates, thresholds or resource constraints.

**Options:** Let an LLM choose the verdict; implement only a weighted score; use ordered deterministic gates plus tested scoring.

**Decision:** Use fixed Python gates, exact Fraction arithmetic, versioned goal presets, confidence, sensitivity and bounded what-if.

**Why:** Boundary cases and the 70.5 worked example are reproducible. Missing facts cause explicit abstention instead of fabricated zeros.

**Cost:** More contracts and tests; exact rules still require independent human calibration and do not prove model accuracy.

**AI use:** AI drafted implementation and tests. Humans executed runtime checks; no human labels or accepted-design signature invented.

**References:** docs/decisions/001-verdict.md and 005-verdict-engine.md; services/verdict/src/engine.py.
