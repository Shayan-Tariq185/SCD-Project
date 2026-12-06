# Source review and reconciliations

Reviewed completely on 2026-12-03: all 786 guide lines (including human command
appendix), Description 6 pages and Guide 8 pages. Confirm exact guide line count
from the local audit if source edits change it. No teacher text was modified.

| Source pages | Contents read |
|---|---|
| Description 1 | Product, two journeys, group/tools/privacy/AI rules |
| Description 2 | U1-U10 and full architecture figure |
| Description 3 | Discover/Validate flow figures, modules M1-M6 |
| Description 4 | M6i-M14 and six dimension meanings |
| Description 5 | Ordered gates, flowchart, weighted/confidence/challenge/sensitivity/what-if rules |
| Description 6 | Worked example and complete submission/evidence/report requirements |
| Guide 1 | JSON/shared records, app/knowledge relationships |
| Guide 2 | Card/profile/evidence/score/verdict/trace examples and public APIs |
| Guide 3 | Internal APIs, repo/git/setup/Docker pattern |
| Guide 4 | Ethical collection, dataset/training/serving/model comparison and operations |
| Guide 5 | Registry/eval/drift/dashboard/behavior and Actions/Jenkins examples |
| Guide 6 | Jenkins example, Kubernetes diagram and objects |
| Guide 7 | Manifest/CronJob/policy examples, tuning and rubric requirements |
| Guide 8 | ADR/AI/contribution templates, common mistakes |

Rendered every page using installed pdfium; inspected complete document contact
sheets and figures. Text extraction covered all pages; Guide p2 was separately
re-read after output truncation. Source hashes/page counts recorded by local audit.
Rendered source pages are ignored temporary reading aids, not screenshots of a
running product. Bundled reader is separate from the project's Windows Python.

Reconciliations requiring human/partner agreement:

1. Description p5 prose "least confident score" vs Figure4 "weakest score":
   follow prose, tie order and 14 scenarios in ADR001.
2. Description p6 "stable GO" example checks one scenario; evaluate all scenarios
   before declaring stability. Preserve arithmetic, document limitation in ADR001.
3. Description p5 floor-breach wording vs below-T_no rule: score<50 is NO-GO
   first; floor only affects remaining GO/PIVOT choice. Learning excluded.
4. Guide p3 "at least 6 distinct images" is a floor, not permission to collapse
   modules. Description p3 says "Each module runs in its own container".
   Inventory retains every service/job deployable, including M2/M4.
5. Guide p3 short task branches and p5 main delivery diagram: master guide
   chooses persistent member branches through dev, final reviewed main release.
   ADR004 preserves protections, reviews, small scope and actual final main build.
6. Guide p5 "nothing is deployed" on failure applies to predeploy failures;
   postdeploy smoke failure requires rollback/health proof, per ADR004.
7. Description p1 source examples do not name Stack Exchange. ADR003 flags it
   as a proposed extension and teacher-clarification point if list is exclusive.
8. Guide p4 >=300 examples is strengthened by master guide to >=300 TRAIN after
   grouped split plus >=60 hand-checked held-out; do not count test rows as training.
9. Kubernetes diagram mentions probes on every workload: long-running services
   have probes; completed Jobs use successful termination/backoff, not HTTP health.
10. Phase0 protection is provisional until actual Phase1 Actions check names exist;
    no final E01 screenshot claim before they are selected/enforced on both branches.

Decisions are proposals until humans review; no silent omission of a teacher rule.


Current explicit user override (2026-12-03): only main is protected; dev is left
unprotected. This supersedes the master guide dual-protection plan above. Teacher
protected-main requirement is retained; dev reviews/checks are team procedure.
The source guide is preserved unchanged; ADR004 records the working decision.
