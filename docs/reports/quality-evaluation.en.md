# Qwen2.5 Answer Quality Across Three Model Groups

**English** · [简体中文](quality-evaluation.zh-CN.md) · [हिन्दी](quality-evaluation.hi.md)

[Original report](../../outputs/20261202-200009-889082/finetuning/quality-evaluation.md)

In this **Codex review of 12 unique sampled questions**, mean scores were **2.50/6** for the base model, **3.14/6** for standard LoRA, and **3.50/6** for Astra. Both adapters improved the mean score on business questions. Designs still often omitted the commit boundary or gave acceptance checks without a specific trigger and observable result.

<a name="sampling-and-scoring-process"></a>
## Sampling and scoring process

Batch is `20261202-200009-889082`, evidence comes from the Kill Bill commit `5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9` in this batch test set. Extract 6 questions from the sorted question_id consisting of 22 business questions and 10 design questions, using seed `20261202`. Sampling only uses question types and ID. Each question retains all three languages, with a total of 36 record, 108 answers. Each record is shuffled into three answers based on the seed and an independent random sequence derived from record_id, presented as A/B/C. Save and verify 108 blind ratings of SHA-256, then open the model mapping. Samples, presentation order, input file hashes, and deblinding mappings can be reviewed in the inventory. [Sampling List](../../outputs/20261202-200009-889082/finetuning/quality-sample-manifest.json) · [Blind evaluation locked file](../../outputs/20261202-200009-889082/finetuning/quality-blind-scores.lock.jsonl) · [Post-deobfuscation per-question scoring](../../outputs/20261202-200009-889082/finetuning/quality-scores.jsonl)

Each dimension is scored from 0 to 2, corresponding to error or missing, partially correct, and correct with coverage of key points. The maximum score is 6 points. Business question verification of actual operations and results, input requirements of the question and conditions and exceptions supported by evidence, whether conclusions can be derived from code. Design review of current status and proposed changes, implementation location and key trade-offs, whether acceptance has provided executable scenarios and observable expectations. Accept equivalent expressions supported by source code and reasonable alternative designs. Score based on generated content; truncation itself does not incur fixed deduction points. JSON Can parsing also not count toward the quality score? [Original scoring rules](../../outputs/20261202-200009-889082/finetuning/scoring-rubric.json) · [Test questions, source code evidence, and reference answers](../../outputs/20261202-200009-889082/dataset/test.jsonl)

<a name="quality-scores"></a>
## Quality scores

The average score in the table is calculated based on each answer 6 points. The denominator of the total score is the product of the answers in this group multiplied by 6.

| Slice | Number of model answers per | Original Version Total Score / Average Score | LoRA Total Score / Average Score | Astra Total Score / Average Score |
|---|---:|---:|---:|---:|
| All | 36 | 90/216 · 2.50 | 113/216 · 3.14 | 126/216 · 3.50 |
| Simplified Chinese | 12 | 37/72 · 3.08 | 45/72 · 3.75 | 47/72 · 3.92 |
| English | 12 | 31/72 · 2.58 | 39/72 · 3.25 | 45/72 · 3.75 |
| Hindi | 12 | 22/72 · 1.83 | 29/72 · 2.42 | 34/72 · 2.83 |
| Business Questions | 18 | 65/108 · 3.61 | 82/108 · 4.56 | 89/108 · 4.94 |
| Design Questions | 18 | 25/108 · 1.39 | 31/108 · 1.72 | 37/108 · 2.06 |

| Question Types | Language | Number of model answers per | Original Distribution Score | LoRA Average Score | Astra Average Score |
|---|---|---:|---:|---:|---:|
| Business | Simplified Chinese | 6 | 4.17 | 5.17 | 5.33 |
| Business | English | 6 | 3.83 | 4.67 | 5.00 |
| Business | Hindi | 6 | 2.83 | 3.83 | 4.50 |
| Design | Simplified Chinese | 6 | 2.00 | 2.33 | 2.50 |
| Design | English | 6 | 1.33 | 1.83 | 2.50 |
| Design | Hindi | 6 | 0.83 | 1.00 | 1.17 |

Each dimension is scored out of 2 points per item, and each question type has 18 answers for each model.

| Model | Business Conclusion | Conditions and Exceptions | Source Code Support | Current State and Proposed Changes | LuoDing and Trade-offs | Verifiable Acceptance |
|---|---:|---:|---:|---:|---:|---:|
| Original version | 1.50 | 1.06 | 1.06 | 0.89 | 0.39 | 0.11 |
| LoRA | 1.94 | 1.28 | 1.33 | 1.00 | 0.50 | 0.22 |
| Astra | 1.94 | 1.56 | 1.44 | 0.94 | 0.61 | 0.50 |

<a name="section-a738cbadc"></a>
## Same-Question Comparison and Cases

The same language version is allocated according to the 6 total allocation. The independent question comparison adds the three-language scores according to the same question_id, with a full score of 18. Order is always win, draw, loss.

| Paired Slice | logarithmic | LoRA The original version | Astra The original version |
|---|---:|---:|---:|
| Same test record, all | 36 | 20 / 13 / 3 | 23 / 10 / 3 |
| Same test record, Simplified Chinese | 12 | 6 / 6 / 0 | 8 / 4 / 0 |
| Same test record, English | 12 | 8 / 2 / 2 | 8 / 3 / 1 |
| Same test record, Hindi | 12 | 6 / 5 / 1 | 7 / 3 / 2 |
| Same test record, business | 18 | 12 / 4 / 2 | 13 / 4 / 1 |
| Same test record, design | 18 | 8 / 9 / 1 | 10 / 6 / 2 |
| Total of three languages for independent questions. | 12 | 11 / 0 / 1 | 10 / 1 / 1 |
| Three languages in total for independent questions, business | 6 | 6 / 0 / 0 | 5 / 1 / 0 |
| Total of three languages for independent questions, design | 6 | 5 / 0 / 1 | 5 / 0 / 1 |

- **LoRA Progress, B6 Simplified Chinese, 4 → 6.** Invoice details tag question, `repo.qa.abd0279bf397f1f02f36.zh-cn`. The original version lists outer calls and parameters, but describes the response as directly returning a list of tags. LoRA Base class invocation concatenated with `InvoiceItemResource.java:195`, `JaxRsResourceBase.java:202` actual tag reading, and `InvoiceItemResource.java:235–238` of `INVOICE_ITEM` type.
- **LoRA Backward, D6 English, 3 → 1.** Directory Rejection Diagnosis Question, `repo.qa.a733a0e0bba432581097.en`. The original version at least adds new information and proposes boundary tests in the correct 400 branch, although it still uses the unselectable plain text. LoRA Repeat repeatedly until the upper limit `CatalogResource.java:391–393` current status, has not reached optional diagnostic protocols, compatibility, or new behavior acceptance.
- **Astra Progress, D5 English, 1 → 4.** Refund revocation association question, `repo.qa.5840a6888fbe82d3c227.en`. The original example directly returns 200, omitting the original delegation. Astra Retain the internal call `PaymentResource.java:656`, propose storing opaque commits and source identifiers in the database, and provide log observation targets. Still missing failure cases for transaction consistency, access control, and the external key entry at line 680.
- **Astra Backward, D6 English, 3 → 0.** `repo.qa.a733a0e0bba432581097.en`。 The original version placed modifications within null rejection, Astra added diagnosis to the path where the event exists, preserving the original response for the truly rejection path, with direction opposite to `CatalogResource.java:391–393` and the question statement.

<a name="section-256465a94"></a>
## Hindi truncation check

Truncation refers to reaching 768 new token without generating an end character. Blind evaluation samples consist of 23 truncated answers, 15 of which are in Hindi.

| Model | Sampling Hindi truncation | Among business questions | Among them, design questions | Full Hindi truncation |
|---|---:|---:|---:|---:|
| Original version | 1/12 | 0/6 | 1/6 | 2/32 |
| LoRA | 7/12 | 1/6 | 6/6 | 15/32 |
| Astra | 7/12 | 2/6 | 5/6 | 18/32 |

- Three truncated Hindi business answers retain the main calls and actual parameters. Astra In B2 (custom field), truncated is duplicate derivation, still gets 6 points. B3 （payment method）'s Astra reserved read call, but generated text misnomer write data, missing clear explanation of assignment. B4 of （Create Refusal）'s LoRA provides the complete refusal call and nine parameters, lacking clarity on the prior payment query and derivation of parameter sources. The evidence for the three corresponding questions did not show an independent exception branch, therefore it is impossible to determine whether the truncated sub-sample makes the exception branch more likely to be lost this time.
- 12 A truncated Hindi design answer, 11 of them have an acceptance score of 0 points, 1 of them are 1 points. Common deficiencies are that in D1, D3, and D5, commit failures must not generate successful association records; in D2, the same key is out of order, replayed, and isolated from different keys; in D4, content conflicts for the same key and concurrency result in only one write; and in D6, there is a comparison between default 400 and optional structured 400. Astra of D4 provides the duplicate commit scenario; observable expectations for conflicts and concurrency still lack. The per-question file marks the missing items for each truncated answer, and scoring is based on the content that has appeared by the output deadline. [Question Scoring](../../outputs/20261202-200009-889082/finetuning/quality-scores.jsonl)

<a name="section-5519916e5"></a>
## Full Automatic Metrics

The following metrics are derived from three full answer sets, and they have been checked against the run report one by one. Literal code hit statistics count the number of all extracted items that appear in the response. Business items use the reference answer. Design items use the reference's statement of current behavior. JSON Rate is calculated based on the entire answer as an object, accepting a single JSON code fence. Automatic metric measurement outputs and text appearance, while the semantic quality score comes from the above sampling review. [Full Run Report](../../outputs/20261202-200009-889082/finetuning/run-report.json)

| Model | Generate | JSON Parsable | Exact match of all business code literals | Current design status: all literal code matches | Truncation |
|---|---:|---:|---:|---:|---:|
| Original version | 96/96（100%） | 0/96（0.00%） | 13/66（19.70%） | 4/30（13.33%） | 7/96（7.29%） |
| LoRA | 96/96（100%） | 58/96（60.42%） | 15/66（22.73%） | 8/30（26.67%） | 18/96（18.75%） |
| Astra | 96/96（100%） | 45/96（46.88%） | 24/66（36.36%） | 10/30（33.33%） | 24/96（25.00%） |

The review scope covers fixed 12 items question_id, completed by Codex single reviewers. 36 Three-language shared evidence for the same question in one language record, use of the 12 table from independent questions comparison. 96 record of the full automatic metric coverage test set.
