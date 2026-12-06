# Final report package

Updated 6 December 2026 from integrated dev 2f8c41f and supplied evidence.
No new application tests, model inference or deployment ran during this update.

- output/pdf/fieldnote-final-report.pdf: 10-page core report.
- output/docx/fieldnote-final-report.docx: editable Word companion, regenerated from the same content.
- output/pdf/fieldnote-evidence-appendix.pdf: 29 pages, 26 original screenshots from both members with captions.
- output/pdf/fieldnote-construction-records.pdf: AI-use summary, three ADRs and contribution declaration (5 pages).
- output/pdf/fieldnote-contributions-to-sign.pdf: one-page declaration, restored at the user's latest request; both members sign personally.
- output/fieldnote-report-package.zip: report documents, AI log and model-file receipt.

Sources: build_report.py and build_report_docx.py. Editing final-report.md alone
does not rebuild either output. PDFs were rendered and visually reviewed; the
Word companion has native paragraphs/tables but its latest Word pagination was
not rendered. Use the ten-page PDF as the submission layout.

Member 2 originals are under docs/evidence/member-2/. The supplied GGUF remains
at C:/Users/PC/Downloads/scorer-q4_k_m.gguf; it is 1,646,572,704 bytes and matches
the manifest checksum. It is not embedded in the report ZIP or copied into Git.
Provide the actual model separately through the submission's artifact channel.
The static receipt records its header and checksum; no serving pass is claimed.

The report includes the supplied two-epoch training output and Actions/retrieval
screenshots. Unmeasured comparison/calibration/live acceptance remains explicit.
Both members review and sign; no automatic submission or final-main merge occurs.

S26 adds the actual documentation conflict/staging capture; the PR itself is not visible.
