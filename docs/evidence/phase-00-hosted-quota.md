# Hosted quota observation

Status: VERIFIED_AWAITING_APPROVAL (provisioning access only).
Observed in user-supplied AI Studio screenshots, 2026-12-03 Asia/Karachi.
Project: Default Gemini Project, Free tier. All-models table expanded.

| Candidate display name | RPM | Input TPM | RPD |
|---|---:|---:|---:|
| Gemini 3.5 Flash Lite | 15 | 250000 | 500 |
| Gemini 3.1 Flash Lite | 15 | 250000 | 500 |
| Gemini 3.8 Flash | 5 | 250000 | 20 |
| Gemini 4 Hydrogen | 5 | 250000 | 20 |

These are displayed account limits, not measured throughput or guaranteed capacity.
Selected provisioning candidate: `gemini-3.5-flash-lite`. Official model code and
text/structured-output capabilities verified from
https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite .
No inference request has run. Use human-only scripts/preflight-hosted.ps1 for one
bounded request; key entered privately. No billing, built-in grounding or retry.
Candidate is not yet accepted as tested fallback or evaluated for rubric quality.
Screenshot images inspected in chat; no local image files supplied.

Subsequent human request succeeded: model gemini-3.5-flash-lite, input4/output2/
total6 tokens, elapsed11285 ms. Safe metadata transcribed from terminal screenshot
to phase-00-hosted.json. Historical candidate/pending notes above describe the
pre-request state. This verifies provisioning access, not M5 runtime integration,
score quality, final hosted comparison or future guaranteed availability.
