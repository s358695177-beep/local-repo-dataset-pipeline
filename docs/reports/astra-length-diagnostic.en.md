# Astra Output Length Diagnostic for Hindi Design Questions

**English** · [简体中文](astra-length-diagnostic.zh-CN.md) · [हिन्दी](astra-length-diagnostic.hi.md)

[Original report](../../outputs/20261202-200009-889082/finetuning/astra-length-diagnostic/report.md) · [Current experiment commands](../submission-checklist.en.md#reproduce-the-astra-experiments). The commands below are retained from the original runs.

At the 2304-token limit, the run completed generation once for each of the **10 Hindi design records** in batch `20261202-200009-889082`. All 10/10 completed and the exit code was 0. 9 answers ended naturally by 1536 tokens. **Raising the limit to 1536 or 2304 did not make any of the 10 questions meet all acceptance criteria for the first time.** Compared with 1536, the 2304 limit only lengthened the catalog rejection diagnostic. The added text kept repeating the same null condition.

<a name="run-and-comparison-method"></a>
## Run and comparison method

Execute the following PowerShell command from the project root directory.

```powershell
.\.train-venv\Scripts\python.exe -B -u finetuning/diagnose_astra_length.py --run-dir outputs/20261202-200009-889082
```

The base Qwen2.5-1.5B-Instruct and converted Astra adapter were loaded offline, with 112 adapter tensors verified. Questions, evidence, chat template, greedy decoding, EOS, and left padding matched the original evaluation. Batch sizes, row positions, and padding widths were kept for all 4 affected batches. Nontarget rows emitted EOS on the first generation step. Reference answers were used for scoring. The run took 283.29 seconds and wrote targeted answers to JSONL one by one. No memory fallback was needed. Generation peak CUDA memory was 3,725.09 MiB allocated and 4,072 MiB reserved. Per-question timings reflect elapsed wall time for the corresponding batch to return. [Run record](../../outputs/20261202-200009-889082/finetuning/astra-length-diagnostic/generation-run.json) · [Full generated text and token IDs](../../outputs/20261202-200009-889082/finetuning/astra-length-diagnostic/length-diagnostic.jsonl)

768 The list is taken directly from the original evaluation text. 1536 Column **2304 Running prefix diagnosis**, decoded by the first 1536 newly added token decoding; if termination occurs prematurely, use the complete answer. 2304 The column is generated in its entirety for this instance. Compare the newly run 768 prefix with `skip_special_tokens=True` and `.strip()` according to the original evaluation.**10/10 Text consistency, generated length and EOS status are also consistent; discrepancy records are 0**。 The original evaluation preserves the decoded text and token numbers, and the bit-level consistency between old and new token ID cannot be verified from the original file. Baseline inputs and weight hashes are verified both before and after. [Original evaluation answer](../../outputs/20261202-200009-889082/finetuning/astra-test-answers.jsonl) · [Original evaluation configuration](../../outputs/20261202-200009-889082/finetuning/run-report.json)

<a name="scores-and-output-lengths"></a>
## Scores and output lengths

Codex Based on the design question guidelines, review the current status and proposed changes, milestones and trade-offs, and verifiable acceptance across three dimensions. Each dimension 0 – 2 points, each question total score 0 – 6 points. The 6 question of 768 follows the score locked in the previous round, while the remaining 4 questions are re-evaluated according to the same rules. Partial acceptance receives 1 points, indicating that part of the observable results is addressed. Full acceptance receives 2 points, which must cover the key scenarios required by the question and be verifiable expectations. Truncated answers are scored based on actual content. [Scoring rules](../../outputs/20261202-200009-889082/finetuning/scoring-rubric.json) · [Question Scoring](../../outputs/20261202-200009-889082/finetuning/astra-length-diagnostic/design-scores.jsonl)

| Version | Truncation | Natural End | Total Acceptance Dimensions | Full Score Acceptance Question | Total Score Design | Parsable JSON |
|---|---:|---:|---:|---:|---:|---:|
| 768 Original evaluation | 9/10 | 1/10 | 2/20 | 0/10 | 12/60 | 1/10 |
| 1536 , 2304 Pre-run diagnostics | 1/10 | 9/10 | 2/20 | 0/10 | 12/60 | 3/10 |
| 2304 This complete generation | 1/10 | 9/10 | 2/20 | 0/10 | 12/60 | 3/10 |

Eight old truncated answers in **895–1127 token** Natural termination. This interval completed the design derivation or formatting conclusion; two new entries became parseable JSON; both acceptance and design scores did not increase. Another section originally ended at 646 token. Directory: `1537–2304` Interval rejects diagnosis questions only by adding duplicate fields. The first complete acceptance interval for all questions is empty. Payment method query and subscription re-posting 768 have both completed the acceptance of 1 parts.

The following table lists the acceptance score (full score 2) and design total score (full score 6) for each tier in sequence. Record ID, the original evidence text and the three levels of detailed scoring basis are provided in the question-by-question document.

| Hindi Questions | 768 | 1536 Prefix | 2304 | 2304 Actual Length and Stop | Main Missing Items and Basis |
|---|---:|---:|---:|---|---|
| Expiration configuration fingerprint | 0 · 1 | 0 · 1 | 0 · 1 | 1023，EOS | Compare two reads only. The verified equivalence field rearrangement hash is the same, while the hash differs when business fields change. Two configurations for reading according to `OverdueResource.java:100,120,122`. |
| Refund Revocation Association | 0 · 1 | 0 · 1 | 0 · 1 | 646，EOS | It restates the delegation without designing how to link records at commit time. It omits lookup after commit, absence of success records on failure, and external-key coverage. Per `PaymentResource.java:656,680`. |
| Payment Rejection Association | 0 · 1 | 0 · 1 | 0 · 1 | 1127，EOS | New segment duplicate internal calls; no assertions for successful commits, failures, and external key queries. Per `PaymentResource.java:577,601`. |
| Payment method query metadata | 1 · 2 | 1 · 2 | 1 · 2 | 1009，EOS | It is specified that the switch is enabled and the original data upon detection is marked with `FOUND`. Still missing default, 404, dependency failure and external key mapping. The actual builder and error conventions are evidenced in `PaymentMethodResource.java:124–137,155–156`. |
| Sub-account credit transfer association | 0 · 2 | 0 · 2 | 0 · 2 | 981，EOS | The new segment only repeats the integration location and target; it does not define that after commit, query according to `childAccountId` and commit failures have no successful records. Per `AccountResource.java:1614,1623`. |
| Custom Field Pagination Snapshot | 0 · 1 | 0 · 1 | 0 · 1 | 919，EOS | Verification that no insertion is performed after the first page, continuation of the original cursor without duplication or omission, and rejected range cursor. Pagination reading according to `CustomFieldResource.java:98,103`. |
| Idempotent replay with additional subscription | 1 · 2 | 1 · 2 | 1 · 2 | 895，EOS | The duplicate submission case exists. It still needs explicit expectations for returning the first success, rejecting different content under the same key, and creating only once under concurrency. Based on the question and `SubscriptionResource.java:255,270`. |
| Directory rejection diagnosis | 0 · 1 | 0 · 1 | 0 · 1 | 2304 , top hit | Reiterate the null value conditions, without specifying the default pure text 400, explicit request structuring 400 fields, and regression of the success path. Per `CatalogResource.java:391–393`. |
| Payment gateway notification deduplication | 0 · 0 | 0 · 0 | 0 · 0 | 941，EOS | No proof has been provided that key reuse or out-of-orderness does not trigger the second change, nor has independent testing of different keys been verified. The actual caller is referenced in `PaymentGatewayResource.java:193`. |
| Sub-account invoice event deduplication | 0 · 1 | 0 · 1 | 0 · 1 | 1109，EOS | The conclusion only repeats `handleEvent(event)`, with no key deduplication, old events, or key isolation for observable expectations. Per `InvoiceListener.java:311–312`. |

<a name="section-6c1d12872"></a>
## New Errors and Ongoing Missing Items

View the new section after 768 and the new section after 1536.**No newly added source code branch misjudgments, fabricated interface behaviors, or compatibility errors were found.**。 Some new segments repeat the original errors. The payment method answer still assigns `paymentApi.getPaymentMethodById` to the resource class. Subscription replay answers at 768 is misnamed entry without `SubscriptionJson`, conflicting with line 255. The payment gateway still attributes dependency calls to resource classes, without explaining why inclusion of old events does not result in duplicate changes. API compatibility is primarily missing, especially the existing error responses for payment methods and the default plain-text convention in directory 400. The naturally ended 9 item still has these design or acceptance gaps, and another one continues to repeat up to the upper limit.

<a name="section-9fc88888f"></a>
## Existing English directory rejection diagnostic questions

The original answer for Astra in the English record `repo.qa.a733a0e0bba432581097.en` requires adding diagnostics when the event exists, and returning the original error when the event does not exist; this change has been placed on the opposite path. Lines 391 – 393 of the source code are **`lastEventBeforeRequestedDate == null`** Return early with HTTP 400 and pure text errors. Optional diagnostics should be placed before the return of this rejected branch, retaining the rejection conditions and HTTP 400. The default request still follows the original pure text response. Clients explicitly requesting structured diagnostics can receive the agreed error codes and field names; requests for events that exist proceed along the original business path. [Original Quality Report](quality-evaluation.en.md) · [Original per-question scoring](../../outputs/20261202-200009-889082/finetuning/quality-scores.jsonl) · [Test source code evidence](../../outputs/20261202-200009-889082/dataset/test.jsonl)
