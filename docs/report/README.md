# Report and submission records

Prepared 2026-12-06 from the human-pulled main snapshot `26a430e` and supplied
evidence. The report is formatted; mandatory missing evidence remains explicit.

| File under `output/pdf/` | Purpose |
|---|---|
| `fieldnote-final-report.pdf` | Ten-page core report, architecture, measured results, model/calibration limitations and references |
| `fieldnote-evidence-appendix.pdf` | Checklist plus 21 unchanged screenshots and captions; 24 pages, outside the core limit |
| `fieldnote-construction-records.pdf` | AI-use summary, three one-page design decision records and unsigned contribution sheet; 5 pages |
| `fieldnote-contributions-to-sign.pdf` | One-page declaration for both humans to review and sign |

Editable report text: `final-report.md`. Reproducible PDF content/layout source:
`build_report.py`; changing Markdown alone does not rebuild the PDF. The script
uses installed ReportLab, Pillow and pypdf, without network or infrastructure
commands. Update genuine results in the script and rebuild when evidence arrives.
PDF checks: `report-build-checks.json`; data audit: `report-data-audit.json`.

Complete chronological AI log: `../ai-usage-log.md`. Short design records also
exist in `../decisions/report-summary-*.md`; existing detailed ADRs remain.
Contribution details and history links: `../contributions.md`.

`screenshot-index.json` records original paths, hashes and captions;
`evidence-checklist.md` lists missing/partial E01-E25 evidence. Screenshots remain
in `SCD Project Pics Member 1/` and were not altered or duplicated.

Both humans must sign. The 25-hour estimates were supplied by Member 1; they are
not measured from Git timestamps. Review approval is not inferred from a merge.
No model quality, rollback or final main deployment is fabricated.
