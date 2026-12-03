# Small-Sample Validation of Revised Astra Design References

**English** · [简体中文](astra-design-v2-pilot.zh-CN.md) · [हिन्दी](astra-design-v2-pilot.hi.md)

[Original report](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/report.md) · [Current experiment commands](../submission-checklist.en.md#reproduce-the-astra-experiments). The commands below are retained from the original runs.

**Both training and evaluation runs finished. The revised reference answers did not meet the adoption criteria.** The blind-review acceptance total increased from **5/48** to **6/48**, with full acceptance still at **0/24 → 0/24**. Source change-point scores fell from **22/48 → 21/48**, and branch judgment from **11/48 → 10/48**. Hindi acceptance stayed at **0/16**. The sample consisted of 8 unique design questions in all three languages.

<a name="validation-set-and-reference-rewriting"></a>
## Validation set and reference rewriting

Extract 8 groups using seed `20261202` from 40 design source groups sorted by ID. The validation set retains three languages per question, totaling 24 entries. There are another 42 business record within the group, which has also been removed from both training and calibration candidate sets. The verification checklist is locked before training and rewriting begins, SHA-256 is `408a47c90f0494d23aa4bfb939193650c0815b2e4a15418dc5de8ad882ed3855`. The original test set and the previously diagnosed 10 Hindi record continue to serve as historical evaluations; in this round, only the locked validation set was subjected to reasoning and scoring. [Lock Verification Checklist](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/validation-manifest.json) · [Validation Data](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/validation.jsonl)

Two groups share the remaining 318 records, 106 per language. There are 222 business items and 96 design items. The improvement group only updates the design record `output`, retaining the original JSON field and its order. For all 32 design questions, verify the question text, existing calls, tri-language triggers, and expectations item by item; in practice, fixed commits were verified at 240 locations of tri-language source code snippets, involving 11 Java files. Text rewriting treats acceptance verification as observable behavior. Three groups of original audit gaps were also simultaneously filled with proposed rules and corresponding design derivations, preventing acceptance references from referencing undefined rules. Two sets of training records are verified through schema, pairing ID, group isolation, and field comparison. [Before and after rewrite and reasons](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/reference-rewrites.jsonl) · [Source code verification records](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/rewrite-report.json) · [Previous supervised audit round](astra-design-diagnostic.en.md)

- Explicit comparison of authorization capture and transaction completion text `paymentId` with parsed payments, and verification of allowed plugin names. Test asserts `400 PAYMENT_ID_MISMATCH` and `400 PLUGIN_NOT_ALLOWED` respectively, and no transaction writes occur in failure cases. Retain the existing delegation of ID and external keys.
- Refresh payment methods as a proposed rule for plugins enabled to account tenants. None `pluginName` Continue with the original unnamed overload; legal plugins use the named overload; cross-tenant plugins return `400 PLUGIN_NOT_AVAILABLE` and do not invoke both overloads. The default success still returns `204`.
- The remaining design questions shall include assertable returns and value changes per requirement. For example, check whether the migration invoice is returned 409 and only one is created using the same key variable amount. When a valid empty response is returned, clearly distinguish between an empty list, failure, and dependency exceptions.

<a name="training-and-inference-runs-for-both-groups"></a>
## Training and inference runs for both groups

Both groups loaded the same base Qwen2.5-1.5B-Instruct offline. They used the same order, seed, AdamW, learning rate `2e-4`, BF16, batch size 1, gradient accumulation of 8, training rank 4, and target layers `q_proj` and `v_proj`. Each ran for 1 epoch, accumulating 8 records for each of the first 39 updates and 6 for the last. Calibration used the first 8 business records in the shared order and their original assistant text. Both groups had the same SHA-256 for the initial Astra weights. For each converted rank 8 adapter, 112 tensors were verified after loading the base weights again. Inference used the original question and source-evidence chat template, greedy decoding, left padding, batch size 8, and `max_new_tokens=1536` for both groups. [Control run report](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/control/run-report.json) · [Revised run report](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/improved/run-report.json)

| Training metrics | Control group | Improvement Group |
|---|---:|---:|
| Completion Records and Update Count | 318 · 40 | 318 · 40 |
| Simplified Chinese valid supervision token | 42,657 | 42,772 |
| Valid English Supervision token | 40,820 | 40,834 |
| Hindi valid supervision token | 90,284 | 91,419 |
| Training of the longest complete sequence | 2,677 | 2,329 |
| Training truncation | 0/318 | 0/318 |
| Training, Calibration, and Export Time | 270.24 seconds | 309.37 seconds |
| Training phase peak, PyTorch allocated / reserved MiB | 4,607 / 7,334 | 4,246 / 6,634 |
| Inference time for reloading and validation sets | 147.83 seconds | 213.44 seconds |

The command executed in the root directory of the project is as follows. All training and evaluation commands exit with 0.

```powershell
$run = 'outputs/20261202-200009-889082'
$script = 'finetuning/astra_design_v2_pilot.py'
.\.train-venv\Scripts\python.exe -B -u $script --run-dir $run --stage prepare
.\.train-venv\Scripts\python.exe -B -u $script --run-dir $run --stage train --arm control
.\.train-venv\Scripts\python.exe -B -u $script --run-dir $run --stage evaluate --arm control
.\.train-venv\Scripts\python.exe -B -u $script --run-dir $run --stage rewrite --source-repo D:/Helltravel/HSBCDREAM/source-repos/killbill
.\.train-venv\Scripts\python.exe -B -u $script --run-dir $run --stage train --arm improved
.\.train-venv\Scripts\python.exe -B -u $script --run-dir $run --stage evaluate --arm improved
```

<a name="section-dfe9c6f68"></a>
## Blind evaluation results

Two groups each generate 24/24 answer, with truncation being 0/24. Each record shuffles the two sets of answers independently using the seed and record_id-derived sequence, presented as A/B. 48 Scoring is completed and locked according to the existing design guidelines and pre-listed source code metrics, then the group mapping is opened. Source code landing points and branch determination are recorded according to 0 – 2, and the total score is designed separately from the 6 scoring system. JSON Accuracy is calculated based on complete answers as objects, and single JSON code fences are also accepted. [Blind evaluation rules](astra-design-v2-scoring.en.md) · [Blind evaluation locked file](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/blind-scores.lock.jsonl) · [Deblurring Mapping](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/blind-manifest.json) · [Question Scoring](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/validation-scores.jsonl)

| Language or Scope | Each denominator group | Total Acceptance | Complete Acceptance | Total Score Design | Source Code Landing Point | Branch determination | JSON Parsable |
|---|---:|---:|---:|---:|---:|---:|---:|
| Total | 24 | 5/48 → 6/48 | 0/24 → 0/24 | 39/144 → 41/144 | 22/48 → 21/48 | 11/48 → 10/48 | 11/24 → 12/24 |
| Simplified Chinese | 8 | 4/16 → 3/16 | 0/8 → 0/8 | 17/48 → 18/48 | 9/16 → 9/16 | 4/16 → 5/16 | 4/8 → 4/8 |
| English | 8 | 1/16 → 3/16 | 0/8 → 0/8 | 14/48 → 15/48 | 10/16 → 9/16 | 4/16 → 3/16 | 3/8 → 3/8 |
| Hindi | 8 | 0/16 → 0/16 | 0/8 → 0/8 | 8/48 → 8/48 | 3/16 → 3/16 | 3/16 → 2/16 | 4/8 → 5/8 |

Arrows indicate the control group to the improved group. The following table lists the wins, draws, and losses for the improvement group relative to the control group, respectively. Independent question lines are compared based on the sum of the three languages for each question.

| Scope | logarithmic | Acceptance | Total Score Design | Source Code Landing Point | Branch determination |
|---|---:|---:|---:|---:|---:|
| All records in the same language | 24 | 3 / 19 / 2 | 6 / 12 / 6 | 3 / 17 / 4 | 4 / 15 / 5 |
| Simplified Chinese | 8 | 1 / 5 / 2 | 3 / 2 / 3 | 1 / 6 / 1 | 1 / 7 / 0 |
| English | 8 | 2 / 6 / 0 | 3 / 2 / 3 | 1 / 5 / 2 | 2 / 3 / 3 |
| Hindi | 8 | 0 / 8 / 0 | 0 / 8 / 0 | 1 / 6 / 1 | 1 / 5 / 2 |
| Total Independent Questions | 8 | 2 / 5 / 1 | 4 / 2 / 2 | 2 / 3 / 3 | 2 / 3 / 3 |

<a name="section-d9edfc70f"></a>
### Representative Steps

- **Advance, English account read `repo.qa.3c072531438af21309df.en`.** Acceptance 0 → 1 , Design 1 → 4 . The improvement team points out that when a hit occurs, `AccountJson` is constructed and retained, followed by `FOUND`, which matches the successful landing point of `AccountResource.java:212–215`. It simultaneously invokes `auditUserApi.getAccountByKey` upon lookup failure, the external key entry in the original implementation uses `accountUserApi`, and the missing account follows the failure path.
- **Advance, Chinese service package field reading `repo.qa.6a134b5baaa0e508604f.zh-cn`.** Acceptance 0 → 1 , Design 1 → 4 . The improvement group returns the original data for hits and adds `FOUND` specific expectations, and identifies the base class and the `ObjectType.BUNDLE` read chain. Default responses, valid empty lists, and failure mappings are still not covered.
- **Backtrack, Chinese plugin information fingerprint `repo.qa.c704f9ed975d6eed48d4.zh-cn`.** Acceptance 1 → 0 , Design 4 → 1 . The control group compares at least two readings of unchanged versus changed content. The improvement team only treated the existing immutable list mapping in `PluginInfoResource.java:85–87` as changes, omitting fingerprints and acceptance criteria.
- **Source code regression, English tax reconciliation `repo.qa.54d3b8de26215b2008b0.en`.** Acceptance remains 0, design 3 → 1. The control group schedules reconciliation before insertion and commit. The improved group expects success 201 and insertion exceptions to be unified as 400, while `InvoiceResource.java:650–655`'s visible success path returns 200, and there is no evidence for exception expectations either.

The total acceptance score in small samples only increases by 1 points, and the new score is partial acceptance. Both source code landing points and branch judgment have declined, so they did not pass the pre-agreed adoption threshold. [Machine aggregation and threshold determination](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/validation-summary.json) · [Control group answers](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/control/astra-test-answers.jsonl) · [Improved Group Answer](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/improved/astra-test-answers.jsonl)
