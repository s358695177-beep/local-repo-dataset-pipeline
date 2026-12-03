# Data quality revisions and verification

**English** · [简体中文](data-quality-revision.md) · [हिन्दी](data-quality-revision.hi.md)

The revised batch is `outputs/20261203-081908-448784/`, based on formal batch `20261202-200009-889082` and Kill Bill commit `5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9`. SHA-256 hashes for all 84 files in the original batch were checked before and after revision. Existing fine-tuning and evaluation still use the original batch. [Original static review](semantic-review.en.md) · [Verification report](../outputs/20261203-081908-448784/revision-report.json)

| Check | Observed result | Verification evidence |
|---|---|---|
| Targeted issues | 10 business question wording issues and 44 issues in design contracts, evidence, or acceptance. All 54 were resolved and 0 remain pending. | [Question-by-question revision log](../outputs/20261203-081908-448784/revision-progress.jsonl) |
| Full output | 110 business questions, 50 design questions, and 160 records per language. 106 questions retain their previously reviewed content. A record-by-record field comparison confirmed equality. | [Full verification index](../outputs/20261203-081908-448784/revision-full-review.jsonl) · [Business Q&A JSONL](../outputs/20261203-081908-448784/business-qa.jsonl) · [Design JSONL](../outputs/20261203-081908-448784/architecture-design.jsonl) |
| Evidence and trilingual consistency | 480 records passed schema and reference validation. Verified 612 source spans, 33 more than the original batch. All 50 design questions map to rules. Each question's translations cite the same evidence. Revised plans preserve the same API, error, and key status literals. | [Pinned-commit verification](../outputs/20261203-081908-448784/delivery-verification.json) · [Design rules](../outputs/20261203-081908-448784/design-rules.json) |
| Data split | 105 source groups. Training has 128 questions and 384 records. Testing has 32 questions and 96 records. `group_id`, `question_id`, and `record_id` do not overlap between splits, and every record stays in the same split as in the original batch. | [Split manifest](../outputs/20261203-081908-448784/dataset/split-manifest.json) · [Training set](../outputs/20261203-081908-448784/dataset/train.jsonl) · [Test set](../outputs/20261203-081908-448784/dataset/test.jsonl) |
| Acceptance and regression | 50 design questions specify 127 distinct proposed acceptance checks. **0 tests** were actually run after implementing a Kill Bill design. At the time of the revision, 55 Python tests passed and a generation regression run produced 16 questions and 48 records. | [Verification report](../outputs/20261203-081908-448784/revision-report.json) |

The full verification index also keeps 26 notes from the original review about business scope or call boundaries. Use these notes to see which branches a question covers, which branches it leaves out, and where static call resolution ends. Static design verification checks the pinned source, change points, compatibility constraints, and observable acceptance outcomes. HTTP negotiation, transaction rollback, plug-in calls, and race outcomes require running the proposed checks after implementation.

<a name="before-and-after-examples"></a>
## Before and after examples

| Question ID | Revision and source basis |
|---|---|
| `repo.qa.a179cfe41dda6978aa87` | The question asks for the price list on a specified date. It retains the original answer's core call to `CatalogResource.getPriceListForSubscriptionAndDate` and its preceding branch. See the per-question log for source locations. |
| `repo.qa.3a784ab8c298c94e8491` | JAXB streams the catalog XML. Opting into metadata preserves the original XML and uses `X-Lookup-Match`. The JSON proposal adds `lookupMeta` to the body. Acceptance checks both media types, the default request, and dependency errors. Source `CatalogResource.java:145,182–186`. |
| `repo.qa.a733a0e0bba432581097` | `CatalogResource.java:382,391–398` shows the response declarations and two 400 branches. An explicit request for problem details returns structured diagnostics only for the missing prior event. The other 400 and legacy `text/plain` behavior stay in place. |
| `repo.qa.946e33f1ba346e3f004e` | Keep a single child-account summary line on the parent invoice. Deduplicate by parent account and child invoice ID while retaining late, distinct child invoices. Check the total, replay, and failure outcomes. Source `InvoiceListener.java:150–156` and `InvoiceDispatcher.java:1342–1348,1367–1375`. |

<a name="reproduce-the-run"></a>
## Reproduce the run

Run from the project root. Replace `$repo` with a local Kill Bill checkout containing the commit object.

```powershell
$repo = 'D:/Helltravel/HSBCDREAM/source-repos/killbill'
.\.flow-venv\Scripts\python.exe -B src/revise_dataset.py --run-dir outputs/20261202-200009-889082 --repo $repo --review-cases docs/data-quality-revision-cases.json
.\.flow-venv\Scripts\python.exe -B src/verify_release.py --run-dir outputs/20261203-081908-448784 --repo $repo
.\.flow-venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

The revision command prints the new directory. Each question is written to `revision-progress.jsonl` after its checks pass. The entry records the original issue, change, all three record IDs, source spans, and check results. If revision fails, inspect the checkpoint in the new directory, then run the same command again. The composition module supplies shared wording for actions, business objects, and selector acceptance checks. Per-question contracts come from the revision cases. [Revision command](../src/revise_dataset.py) · [Shared composer](../src/compose_automatic_qa.py) · [Revision cases](data-quality-revision-cases.json)
