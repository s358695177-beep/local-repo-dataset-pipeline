# 2025 Interview Homework D Submission Checklist

**English** · [简体中文](submission-checklist.md) · [हिन्दी](submission-checklist.hi.md)

The primary acceptance repository is Kill Bill at commit `5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9`. The primary batch is `outputs/20261202-200009-889082/`. Run the commands in PowerShell from the project root and replace `$repo` with the appropriate local repository path. [Reproduction commands](../README.md#regenerate-the-full-kill-bill-dataset) · [System design and data format](dataset-format.en.md)

Historical report and test-output paths shown as code are from runs whose files are not included. Relative links for the primary batch point to the restored files.

| Check | Status | Verification result |
|---|---|---|
| System design and both record types | Passed | Documents the fields, metadata, evidence and reasoning, automatic design, three-language support, deduplication, and source-group splitting. [Data format](dataset-format.en.md) |
| Task 1 automatic question generation and source reasoning | Passed | 110 unique questions and 330 records in three languages. See the payment dispatch verification on this page. [Business Q&A JSONL](../outputs/20261202-200009-889082/business-qa.jsonl) |
| Task 2 design generation and rule mapping | Passed | 50 unique questions and 150 records in three languages. All 50 questions link to generated rules. [Design JSONL](../outputs/20261202-200009-889082/architecture-design.jsonl) · [Discovered rules](../outputs/20261202-200009-889082/design-rules.json) |
| Task 2 natural-language requirements and three-language coverage | Passed, reproduction artifacts included | Simplified Chinese, English, and Hindi inputs each produced output in the original language. Changing the same catalog branch from Accept negotiation to a query flag produced a design in all three languages. [Inputs, plans, and reports](requirement-validation.en.md#reproduction-runs-for-natural-language-and-three-language-coverage) |
| Source localization for external requirements | Passed, reproduction artifacts included | Plug-in fingerprinting and plan wrapping each have separate runs for the original request and its paraphrase. Other checks cover a name-specific constraint, invoice dry run, tag response header, and ambiguous candidates. [Inputs and verification results](requirement-validation.en.md#reproduction-runs-for-locating-external-requirements) |
| Trilingual evidence, pinned commit, and group split | Passed | 160 trilingual question groups and 579 source spans verified against Git. Source-group, question, and record IDs do not overlap between train and test. [Verification report](../outputs/20261202-200009-889082/delivery-verification.json) · [Split manifest](../outputs/20261202-200009-889082/dataset/split-manifest.json) |
| Module, entry-point, and rule coverage | Passed, Petclinic reproduction artifacts included | Kill Bill statistics appear below. The pinned Spring Petclinic run generated 2 business and 2 design questions. All 12 records in three languages and 9 source spans passed verification. [Kill Bill report](../outputs/20261202-200009-889082/generation-report.json) · [Petclinic generation report](../outputs/20261203-072710-575956/generation-report.json) · [Petclinic business questions](../outputs/20261203-072710-575956/business-qa.jsonl) · [Petclinic design questions](../outputs/20261203-072710-575956/architecture-design.jsonl) |
| Full-batch semantic quality and design feasibility | Data quality and static design review passed | Revised the wording of 10 business questions and 44 design questions. All 54 targeted issues were resolved with 0 pending. Reverified 160 questions, 480 records in three languages, 612 pinned-commit evidence spans, and the original group split. 0 post-implementation design tests were executed. [Original review](semantic-review.en.md) · [Revision and verification notes](data-quality-revision.en.md) · [Business data](../outputs/20261203-081908-448784/business-qa.jsonl) · [Design data](../outputs/20261203-081908-448784/architecture-design.jsonl) · [Verification report](../outputs/20261203-081908-448784/revision-report.json) |
| Pipeline regression | Passed | Windows verification from a fresh extraction passed all 65 Python tests. The `--auto-pilot 1 1` run produced two questions and 6 trilingual records. A full rerun matched all four SHA-256 hashes for the business, design, train, and test JSONL files. [Commands and hash comparison](../README.md#regenerate-the-full-kill-bill-dataset) |
| First-generation lookup metadata by response format | Generation and independent verification passed | Ran `--auto-pilot 110 50` directly on the pinned commit. The catalog XML and JSON array entry points keep their bodies intact and return the match state in a response header. The account JSON object entry point adds metadata to the body. Verification covered 160 questions, 480 records in three languages, and 627 Git evidence spans. [Examples and commands](reviewer-guide.en.md#xmljson-verification-on-first-generation) · [Design JSONL](../outputs/20261203-085409-537854/architecture-design.jsonl) · [Independent verification report](../outputs/20261203-085409-537854/delivery-verification.json) |
| Optional fine-tuning and evaluation on the same test set | Passed | Both adapters' weight hashes match their report. All three sets contain 96 answers with the same IDs and order as the original test records. [Fine-tuning run report](../outputs/20261202-200009-889082/finetuning/run-report.json) · [Sample blind review](reports/quality-evaluation.en.md) |

<a name="verified-external-requirement-runs"></a>
## Verified external requirement runs

This section retains the first delivery record. [This external requirement re-run](requirement-validation.en.md#reproduction-runs-for-natural-language-and-three-language-coverage) Attached input snapshots, schemes, and run reports.

Use [Four requirement commands for README](../README.md#generate-a-design-for-an-external-requirement). Each time, the original input, candidate, binding scheme, JSONL, and verification report are saved in the time directory. The following line numbers refer to fixed commits.

| Input | Positioning and Key Decisions | Actual Output |
|---|---|---|
| Simplified Chinese, directory query no matching events | `CatalogResource.java:391–393`。 In `lastEventBeforeRequestedDate == null`, retain pure text 400; add explicit Accept negotiation options. | Chinese JSONL `outputs/20261203-013635-124105/architecture-design.jsonl` · Report `outputs/20261203-013635-124105/generation-report.json` |
| The hit metadata for the account queried by ID | `AccountResource.java:212–215`。 The successful response from `getAccountById` plus `lookupMeta.matchState=FOUND`, enabled with `includeLookupMeta=true`, preserves the original response and existing errors. | English JSONL `outputs/20261203-013635-385551/architecture-design.jsonl` · Report `outputs/20261203-013635-385551/generation-report.json` |
| Hindi, query for cancelled subscription plans | `CatalogResource.java:396–399`。 First, perform event checking, then return an empty branch new diagnosis in `getNextPlan()`, retaining the original 400. | Hindi JSONL `outputs/20261203-013635-755044/architecture-design.jsonl` · Report `outputs/20261203-013635-755044/generation-report.json` |
| Simplified Chinese, if no matching events in the directory, use query parameters instead; output in three languages | Also `CatalogResource.java:391–393`. Enable `application/json` and `code=NO_MATCHING_EVENT` according to `diagnostics=true`. Three versions of shared `repo.qa.d916640680c99c9e0300` and five pieces of evidence Git. | Multilingual JSONL `outputs/20261203-013636-450406/architecture-design.jsonl` · Solution `outputs/20261203-013636-450406/design-rules.json` · Report `outputs/20261203-013636-450406/generation-report.json` |
| Simplified Chinese, unspecified which directory object to query | Return 4 concurrent candidates; narrowing the scope can be achieved by adding specific objects from the package, phase, product, or price list. | [Ambiguous Input](requirements/ambiguous-catalog.json) · Failure Report `outputs/20261203-013701-650664/generation-report.json` |

For the same catalog branch, the first design compares omitting and explicitly sending the Accept option. The revised design compares default behavior and enabling `diagnostics=true` under the same ordinary Accept header. Both assert the default plain-text 400. The revised case asserts JSON and `NO_MATCHING_EVENT` when enabled in all three languages. Both retain separate regression expectations for canceled and successful branches.

```powershell
$repo = 'C:/repos/killbill'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --requirement-file docs/requirements/ambiguous-catalog.json
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --auto-pilot 1 1
.\.flow-venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

<a name="verification-of-the-primary-batch"></a>
## Verification of the primary batch

```powershell
$repo = 'C:/repos/killbill'
.\.flow-venv\Scripts\python.exe -B src/verify_release.py --repo $repo --run-dir outputs/20261202-200009-889082
```

The SHA-256 of the two original Q&A datasets is identical to the partition list. Verify each original line and its division destination. 105 one source component on the training side 86 ones, on the test side 19 ones, and there is no intersection among the identifiers of the three granularities.

| Collection | Business Questions | Design Questions | Simplified Chinese / English / Hindi | Total Records |
|---|---:|---:|---:|---:|
| Original batch | 110 | 50 | 160／160／160 | 480 |
| Training | 88 | 40 | 128／128／128 | 384 |
| Testing | 22 | 10 | 32／32／32 | 96 |

[Recheck Report](../outputs/20261202-200009-889082/delivery-verification.json) · [Training Set](../outputs/20261202-200009-889082/dataset/train.jsonl) · [Test Set](../outputs/20261202-200009-889082/dataset/test.jsonl)

<a name="review-one-real-example-from-each-task"></a>
### Review one real example from each task

- **Business `repo.qa.509d700084a978c65b0b.en`.** `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java:745` dispatches on `transactionType`. `AUTHORIZE` calls `createAuthorizationWithPaymentControl` on line 747, `PURCHASE` calls `createPurchaseWithPaymentControl` on line 752, and `CREDIT` calls `createCreditWithPaymentControl` on line 757. The branches exit the switch at lines 750 and 755 and 760 respectively. The default on lines 761–762 returns 412 early. The chosen call's result goes to response assembly on line 764. The record's ordered trace limits 412 to the default branch. [Business Q&A JSONL](../outputs/20261202-200009-889082/business-qa.jsonl)
- **Design `repo.qa.3c072531438af21309df.en`.** `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java:212–215` First check the account, then read the audit logs and assemble `AccountJson` return 200. 379 – The external key variants of the 382 line are also queried first and then assembled. 203 – 205 Clarify the success and original error contract. Thus place the new fields at the response assembly point after hit, and when enabled, retain the original data and append `lookupMeta.matchState=FOUND`. Acceptance comparison switch, ID external keys, missing and dependency failures; missing and failures retain their original state and error bodies. [Design JSONL](../outputs/20261202-200009-889082/architecture-design.jsonl)

<a name="diversity-and-coverage"></a>
### Diversity and coverage

The scan covered 2,079 files and 4,187 indexed spans. The call graph found 285 HTTP, 42 event-bus, and 6 notification-queue entry points and tracked 1,174 states. The candidates included 31 branch topics and 415 call sites, normalized into 209 workflows and 160 candidate design rules. It excluded 202 non-primary calls and 56 semantically duplicate designs.

Business topic coverage covers 20 component, counted by entry module as JAX-RS 108, payment 1, invoice 1. HTTP 108 Event Bus 2. Components with a large number of questions include account 14, invoice 12, directory 10, service package 9, and payment and subscription each 8. Evidence also involves `usage`, `catalog`, `invoice`, `overdue`, `payment`, and `entitlement`.

The design topic covers 15 component, counted as JAX-RS 48, payment 1, and invoice 1 by entry module. HTTP 48 Event Bus 2. 19 In class design, projection 7, version and retry each 6, audit and sorting each 5, in addition to verification, pagination, reconciliation, preview, idempotency, reservation cancellation, and diagnostics. Samples primarily represent HTTP business rules; although the notification queue was identified, the final number of selected samples is 0. [Comprehensive coverage and per-question entry points](../outputs/20261202-200009-889082/generation-report.json)

### Spring Petclinic

Use local Spring Petclinic checkout fixed commit `6b2ad3e46f086bcafdb102314a605e837f582e1e`. In the following command, `$repo` can replace the checkout path from the same local commit.

```powershell
$repo = 'C:/repos/spring-petclinic'
$commit = '6b2ad3e46f086bcafdb102314a605e837f582e1e'
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --auto-pilot 2 2
```

Original batch `outputs/20261203-011926-123619/` not found.**This re-run**Identify 17 HTTP entry points and 42 tracking statuses. Reads for `OwnerController.showOwner` and writes for `PetController.processCreationForm`. The query projection designed for `OwnerController.showOwner` and the commit retry for `OwnerController.processCreationForm`. A total of 12 three-language record and 9 instances of Git evidence, divided into 9 / 3. What is verified are the source code generation and evidence, Spring application and Java business testing reserved for runtime verification. [Generation report](../outputs/20261203-072710-575956/generation-report.json) · [Business Q&A JSONL](../outputs/20261203-072710-575956/business-qa.jsonl) · [Design JSONL](../outputs/20261203-072710-575956/architecture-design.jsonl) · [Recheck Report](../outputs/20261203-072710-575956/delivery-verification.json)

<a name="optional-fine-tuning-and-evaluation"></a>
## Optional fine-tuning and evaluation

The base model is local Qwen2.5-1.5B-Instruct. Standard LoRA and Astra each trained for two epochs on 384 trilingual records and completed 96 optimizer updates. Both used training rank 4, with export ranks 4 and 8 respectively. Each of the three models produced 96 answers on the same test set. Parseable JSON counts for the base model, LoRA, and Astra were 0/96, 58/96, and 45/96 respectively. Truncation counts were 7/96, 18/96, and 24/96. [Running Configuration](../outputs/20261202-200009-889082/finetuning/run-report.json) · [Original Answer](../outputs/20261202-200009-889082/finetuning/base-test-answers.jsonl) · [LoRA Answer](../outputs/20261202-200009-889082/finetuning/lora-test-answers.jsonl) · [Astra Answer](../outputs/20261202-200009-889082/finetuning/astra-test-answers.jsonl)

Codex selected 12 independent questions, with 6 each for business and design, and scored 108 anonymous answers across 36 trilingual test records. Model identities were revealed after scores were locked. The respective mean scores for base, LoRA, and Astra were 2.50, 3.14, and 3.50 out of 6. Against base, Astra had 23 wins, 10 ties, and 3 losses across the 36 language records. These single-reviewer sample scores are separate from automated metrics on all 96 answers. [Quality Report](reports/quality-evaluation.en.md) · [Per question](../outputs/20261202-200009-889082/finetuning/quality-scores.jsonl)

10 The Hindi design question is 768 , 1536 Prefix, 2304 Three levels of verifiable acceptance are 2 ／ 20 Points, complete acceptance 0 ／ 10 . Extending reduced truncation occurrences, acceptance scores remained unchanged. Supervised audit confirms 120 record of design training entries, all acceptance fields are entered loss, and there are 9 records in the original reference with insufficient specificity. In 8 independent questions, reference rewrite comparisons on 24 three-language verification records, acceptance ranges from 5 ／ 48 to 6 ／ 48 , complete acceptance remains 0 ／ 24 , source code landing points range from 22 ／ 48 to 21 ／ 48 , branch judgment ranges from 11 ／ 48 to 10 ／ 48 , failing to meet adoption criteria. [Length Diagnosis](reports/astra-length-diagnostic.en.md) · [Supervised and Prompt Diagnosis](reports/astra-design-diagnostic.en.md) · [Rephrasing Comparison](reports/astra-design-v2-pilot.en.md)

[LoRA Weight](../outputs/20261202-200009-889082/finetuning/lora-adapter/adapter_model.safetensors) · [LoRA Configuration](../outputs/20261202-200009-889082/finetuning/lora-adapter/adapter_config.json) · [Astra Conversion weights](../outputs/20261202-200009-889082/finetuning/astra-converted-adapter/adapter_model.safetensors) · [Astra Configuration](../outputs/20261202-200009-889082/finetuning/astra-converted-adapter/adapter_config.json)

<a name="reproduce-the-astra-experiments"></a>
### Reproduce the Astra experiments

Run from the project root directory, with `$run` pointing to the batch replica to be rerun. The script reads data from replicas `dataset/` and `finetuning/`, runs the formal report and adapter, and writes it to the experiment subdirectory of the replica. Command records in historical reports indicate the execution path at that time. [Length Diagnosis Script](../finetuning/experiments/diagnose_astra_length.py) · [Supervised and Prompt Diagnosis Scripts](../finetuning/experiments/diagnose_astra_design.py) · [Rewriting Comparison Script](../finetuning/experiments/astra_design_v2_pilot.py)

Verify the running status for two diagnostic input absolute paths. When using a new copy, start from an empty diagnostic output directory. Supervision and prompt diagnosis also reads `astra-length-diagnostic/design-scores.jsonl`, please provide per-question scoring of length diagnosis before running. Rewriting Alignment Dependency Supervision Audit. Before starting a new control, use a copy of the un-locked validation list, and provide the reviewed `reference-rewrite-spec.jsonl` in its `finetuning/astra-design-v2-pilot/`.

```powershell
$run = 'outputs/astra-experiment-replay'  # 替换为已准备的批次副本
$repo = 'C:/repos/killbill'
.\.train-venv\Scripts\python.exe -B -u finetuning/experiments/diagnose_astra_length.py --run-dir $run
.\.train-venv\Scripts\python.exe -B -u finetuning/experiments/diagnose_astra_design.py --run-dir $run

$pilot = 'finetuning/experiments/astra_design_v2_pilot.py'
.\.train-venv\Scripts\python.exe -B -u $pilot --run-dir $run --stage prepare
.\.train-venv\Scripts\python.exe -B -u $pilot --run-dir $run --stage rewrite --source-repo $repo
foreach ($arm in @('control', 'improved')) {
    .\.train-venv\Scripts\python.exe -B -u $pilot --run-dir $run --stage train --arm $arm
    .\.train-venv\Scripts\python.exe -B -u $pilot --run-dir $run --stage evaluate --arm $arm
}
```
