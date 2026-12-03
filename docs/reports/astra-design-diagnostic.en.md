# Astra Design Supervision Audit and Prompt Diagnostic

**English** · [简体中文](astra-design-diagnostic.zh-CN.md) · [हिन्दी](astra-design-diagnostic.hi.md)

[Original report](../../outputs/20261202-200009-889082/finetuning/astra-design-diagnostic/report.md) · [Current experiment commands](../submission-checklist.en.md#reproduce-the-astra-experiments). The commands below are retained from the original runs.

**Training supervision preserved every `acceptance_checks` entry in all 120 design records. Asking for acceptance checks first did not improve scores on these 10 previously inspected Hindi test records.** Acceptance fell from 2/20 to 0/20 and the design total from 12/60 to 9/60.

<a name="formal-training-supervision"></a>
## Formal training supervision

The audit used the recorded SHA-256 hashes of `train.jsonl` and `training-order.json`. Both training orders included every design record. The formal script builds samples with `encode_example`, which serializes all of `row["output"]` as the assistant message and labels questions, source evidence, and delimiters with `-100`. The loss aligns `labels[1:]` with hidden states from the preceding position and uses only labels other than `-100`. The audit rebuilt the examples and decoded the assistant text from those valid labels. Each result was checked against the recorded prompt, full sequence, supervised token count, and complete decoded `output` object. [Sample construction, lines 67–82 of smoke_test.py](../../finetuning/smoke_test.py#L67) · [Current training sample entry, line 70](../../finetuning/train_and_evaluate.py#L70) · [Current loss implementation, lines 115–130](../../finetuning/train_and_evaluate.py#L115-L130)

The actual acceptance fields are `output.acceptance_checks[].scenario` and `output.acceptance_checks[].expected`. In the table, the "verifiable" requirement must have at least one trigger condition that can be constructed using this problem or proposed design, and assert specific observable results. Additional pairs of non-empty fields are listed to facilitate distinguishing the verifiability of content from the preservation status of fields.

| Language | Design Record | Original non-empty scenarios and expectations | All acceptations go into supervision as-is | At least one verifiable item | Verifiable acceptance is available and fully preserved | Each round of valid supervision token |
|---|---:|---:|---:|---:|---:|---:|
| Simplified Chinese | 40 | 40 entries, total 60 pairs | 40/40 | 37/40 | 37/37 | 19,849 |
| English | 40 | 40 entries, total 60 pairs | 40/40 | 37/40 | 37/37 | 18,523 |
| Hindi | 40 | 40 entries, total 60 pairs | 40/40 | 37/40 | 37/37 | 52,758 |
| Total | 120 | 120 entries, total 180 pairs | 120/120 | 111/120 | 111/111 | 91,130 |

Field omission is **0/120**, 180 Equals for acceptance and the entire assistant object item by item. 120 The field order of the line is `summary → current_facts → proposed_changes → constraints → acceptance_checks → design_trace`, and acceptance ranks fifth. This order comes from the serialization of the original target JSON.

Three question groups, a total of 9 record, have missing existing content. Proposed schemes for payment authorization capture `repo.qa.99245affae94687eae4f`, transaction completion `repo.qa.9cd81f4a8a09843d9974`, and payment method refresh `repo.qa.ff958c9a66b8b3138fb2` only mention the validation field combinations, acceptance requirements of inputs that "only violate new rules" and "corresponding rule codes", but do not define which combination is invalid or which code corresponds. All three languages fully supervise this generalization description. This gap occurs in the raw records.

The reviewable example is `repo.qa.c1ca16ab2cc6bc3b727c.hi`. Its 1, 681 valid supervision token specify that either cancel or first submit and retry respectively. The expected values are `CANCELLED` and `ALREADY_EXECUTED`, retry reading the existing state, and the final state is converted only once. The two entry points for canceling appointments and making payments are shown in the evidence at `PaymentResource.java:782,801` of this record. The per-item audit saved the assistant's decoding of the full text, acceptance arrays in raw and supervised settings, and the token count for each record participating in loss. [Original training set](../../outputs/20261202-200009-889082/dataset/train.jsonl) · [One-to-One Supervision Audit](../../outputs/20261202-200009-889082/finetuning/astra-design-diagnostic/supervision-audit.jsonl) · [Audit statistics](../../outputs/20261202-200009-889082/finetuning/astra-design-diagnostic/supervision-audit.json)

<a name="prompt-diagnostic-run"></a>
## Prompt diagnostic run

For**The same set of 10 Hindi design test records reviewed in the previous round**Diagnostics. The baseline is a version of the existing 2304 production intercept 1536 version. New run fixed `max_new_tokens=1536` , load the same original model and after transformation Astra , and verified 112 adapter tensors. Adopt greedy decoding, EOS, left padding, original batch position and batch size 8. Non-target lines end at the first step. The only change in the prompt is that the following Hindi text has been appended at the end of the original question; continue with the original output field and language. Source code evidence is provided verbatim; reference answers are used for scoring.

> मौजूदा आउटपुट फ़ील्ड और उत्तर की भाषा बनाए रखते हुए, पहले चलाकर जाँची जा सकने वाली स्वीकृति शर्तें लिखें। हर शर्त में इनपुट या उसे सक्रिय करने वाली स्थिति और अपेक्षित रूप से दिखाई देने वाला परिणाम साफ़ बताएं। उसके बाद स्रोत में मौजूदा व्यवहार, बदलाव कहाँ करना है और डिज़ाइन के लाभ व समझौते समझाएं।

The following command ran from the project root and exited with code 0. The full audit and inference took 323.13 seconds. Inference completed 10/10 with no memory fallback. Peak generation memory was 3,732.81 MiB allocated and 4,330 MiB reserved. Input and adapter hashes matched before and after the run.

```powershell
.\.train-venv\Scripts\python.exe -B -u finetuning/diagnose_astra_design.py --run-dir outputs/20261202-200009-889082
```

See [Generation and Audit Run Records](../../outputs/20261202-200009-889082/finetuning/astra-design-diagnostic/generation-run.json) · [Old and new answers, prompts, and token IDs](../../outputs/20261202-200009-889082/finetuning/astra-design-diagnostic/prompt-diagnostic.jsonl) · [Original Length Diagnosis](astra-length-diagnostic.en.md)

<a name="section-10c391e75"></a>
## Two versions comparison

Current status and proposed changes, landing points and trade-offs, and three scoring criteria of verifiable acceptance — each 0 – 2 points. The 1536 prefix score of the direct length-based diagnosis is taken as the original score, while the new score is evaluated based on the actual generated content. Acceptance must include the actual trigger of this question and observable results; write "Test Passed", restate the question or ask someone to supplement the acceptance, both are 0. [Scoring Rules](../../outputs/20261202-200009-889082/finetuning/scoring-rubric.json) · [Question-scoring and source code evidence](../../outputs/20261202-200009-889082/finetuning/astra-design-diagnostic/design-scores.jsonl)

| 1536 Version | Acceptance Score | At least partially acceptance | Complete Acceptance | Total Score Design | Truncation | Parseable JSON object |
|---|---:|---:|---:|---:|---:|---:|
| Original prompt, 2304 prefix for running | 2/20 | 2/10 | 0/10 | 12/60 | 1/10 | 3/10 |
| Additional acceptance priority requirements | 0/20 | 0/10 | 0/10 | 9/60 | 4/10 | 0/10 |

Acceptance score 8 questions are flat, 2 questions have declined, design total score 7 questions are flat, 3 questions have declined. None of the new answers place acceptance before the current state of the source code. 4 There appears a literal `acceptance_checks` key, and none of the contents form verifiable assertions. 2 A full additional instruction was word-for-word repeated. Other answers contain missing fields, fabricated fields, or incomplete JSON.

| Question | Acceptance Original → New | Design Original → New | Main missing features of the new version and source code assessment |
|---|---:|---:|---|
| Expiration configuration fingerprint | 0 → 0 | 1 → 1 | Identified line 122 reading, but the receiver case is incorrect, omitted line 100 XML same-origin reading. When no assertion is made and only reordering occurs, the summary remains unchanged; when business fields are changed, the summary changes. |
| Refund Revocation Association | 0 → 0 | 1 → 1 | Line 656 primary delegation is correct. Missing the external key path on line 680, no association is written upon design commit, and there are no success or failure test cases. |
| Payment Rejection Association | 0 → 0 | 1 → 1 | Identify line 577 invocation, but place the empty payment ID external key invocation of line 601 at the same invocation point description. The acceptance criteria is merely "supplementary selection rationale". |
| Payment method query metadata | 1 → 0 | 2 → 1 | Line 136 `paymentApi` recipient receives correction. The original hit plus `FOUND` acceptance rollback to question paraphrasing, the main text not implemented - line 137 successful builder, 404, dependency failure or external key comparison. |
| Sub-account credit transfer association | 0 → 0 | 2 → 1 | The call in line 1623 is correct. The proposed change repeats the prompt and adds an instruction. Acceptance is an evidence index and omits a concrete integration point, post-commit lookup, and failure assertions. |
| Custom Field Pagination Snapshot | 0 → 0 | 1 → 1 | Mentioning the pagination method on line 103 but not clarifying the dependency call. Executable comparison for missing first page, new data addition, continued old cursor, and rejected error range cursor. |
| Idempotent replay with additional subscription | 1 → 0 | 2 → 1 | Delegation basic identification in line 270 is correct, but the method name in the proposed change is off. The misjudgment of the old answer for entry `SubscriptionJson` no longer occurs, but some replay cases are prompted to be replaced by retelling. |
| Directory rejection diagnosis | 0 → 0 | 1 → 1 | Reference to the null value condition on line 391, does not specify that line 392 originally had 400, nor does it attach the diagnosis before this return. Missing default plain text, explicit structured responses, and valid requests. |
| Payment gateway notification deduplication | 0 → 0 | 0 → 0 | The call of line 193, which is not explicitly preserved, and the suppression path for duplicates or old events are missing. General statements such as "only processes valid notifications" and "test passed" lack scenario and side-effect assertions, and irrelevant guides and schedules were generated. |
| Sub-account invoice event deduplication | 0 → 0 | 1 → 1 | Lines 311 – 312 can prove event forwarding, but cannot confirm the new business check. Answer repetition prompt; no expectations for key reuse, old events, and key isolation. |

The results for this round support two observations limited to this dataset. Training samples have been provided with supervision of acceptance fields. For the same weights and this 10 previously reviewed test record, the current general additional requirement does not bring verifiable acceptance improvements.
