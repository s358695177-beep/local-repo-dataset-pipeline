# Reviewer Guide

[Home](../README.md) · [完整中文评审指南](submission-guide.md)

Review the automated dataset, source citations, and design contracts for **2025 Interview Homework D**. The Kill Bill source revision is `5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9`.

## Assignment deliverables

| Assignment requirement | Evidence to review |
|---|---|
| Scenario 1. Generate business Q&A from a local repository | 110 questions, with claims and reasoning linked to fixed-commit source excerpts. [Business JSONL](../outputs/20261203-085409-537854/business-qa.jsonl) · [Business question example](#business-question-example) |
| Scenario 2. Generate architectural designs and explain their rationale | 50 design questions with observed facts, proposed changes, trade-offs, and acceptance checks. [Design JSONL](../outputs/20261203-085409-537854/architecture-design.jsonl) · [Discovered rules](../outputs/20261203-085409-537854/design-rules.json) · [XML and JSON contract examples](#xml-and-json-contract-examples) · [User-supplied requirement runs](requirement-validation.md) |
| Document the system and training set structure | Fields, source metadata, coverage, and grouping of related records. [System design and dataset format](dataset-format.md) · [Record schema](../schemas/record.schema.json) · [Generation report](../outputs/20261203-085409-537854/generation-report.json) |
| Generate and test with a public repository | Kill Bill provides the full batch. A 4-question Spring Petclinic run tests a second Java repository. [Pinned Kill Bill commit](https://github.com/killbill/killbill/commit/5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9) · [Independent verification](../outputs/20261203-085409-537854/delivery-verification.json) · [Petclinic report](../outputs/20261203-072710-575956/generation-report.json) |
| Optional multilingual data and model tuning | The first-pass run has 160 questions and 480 records, one per question in each of Simplified Chinese, English, and Hindi. The original fine-tuning batch supplied 384 training and 96 test records for the recorded LoRA and Astra runs. [First-pass split manifest](../outputs/20261203-085409-537854/dataset/split-manifest.json) · [Original split manifest](../outputs/20261202-200009-889082/dataset/split-manifest.json) · [Training and evaluation report](../outputs/20261202-200009-889082/finetuning/run-report.json) |

## Release batches

- **First-pass generation `20261203-085409-537854`.** Generated directly with `--auto-pilot 110 50`. Independent verification checked 160 questions, 480 records, 627 Git evidence spans, and the group-based train/test split. [Independent verification](../outputs/20261203-085409-537854/delivery-verification.json)
- **Item-by-item static revision `20261203-081908-448784`.** Records how 54 findings from the original batch were resolved. The review checked source grounding, compatibility, and acceptance criteria. The report records **0 post-implementation tests** for the proposed Kill Bill changes. [Revision notes](data-quality-revision.md) · [Revision report](../outputs/20261203-081908-448784/revision-report.json)
- **Original fine-tuning batch `20261202-200009-889082`.** Contains the dataset used for training and evaluation and the existing model results. [Original verification](../outputs/20261202-200009-889082/delivery-verification.json) · [Fine-tuning and evaluation](../outputs/20261202-200009-889082/finetuning/run-report.json)

The Python regression suite passed **57 tests**, including generation for XML, JSON arrays, and JSON objects.

## Reproduce and verify

Run from the project root in PowerShell with Python 3.14 and Git. Point `$repo` to a local Kill Bill repository containing the pinned commit. Its `origin` should be `https://github.com/killbill/killbill.git`. [Checkout setup in Chinese](../README.zh-CN.md#复跑-kill-bill-全量数据)

```powershell
$repo = 'C:/repos/killbill'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'
$batch = 'outputs/20261203-085409-537854'
py -3.14 -m venv .flow-venv
$flow = '.\.flow-venv\Scripts\python.exe'
& $flow -m pip install -r requirements-flow.txt
& $flow -B src/verify_release.py --repo $repo --run-dir $batch
& $flow -B -m unittest discover -s tests -v
& $flow -B src/generate_dataset.py --repo $repo --commit $commit --auto-pilot 110 50
```

The verification command reads the shipped batch. The generation command prints the path to a new timestamped batch. Set `$batch` to that path and rerun the verification command to check the new results. The commands above use the data pipeline environment and require no model weights.

## Business question example

**Which payment operation does `PaymentResource.createComboPayment` call for each transaction type?** Find English record `repo.qa.509d700084a978c65b0b.en` in the first-pass business JSONL. Lines 745–763 of `PaymentResource.java` show the switch. `AUTHORIZE` calls `createAuthorizationWithPaymentControl`, `PURCHASE` calls `createPurchaseWithPaymentControl`, and `CREDIT` calls `createCreditWithPaymentControl` on `paymentApi`. The default branch returns HTTP 412. Compare `reasoning_trace` with the cited `evidence`. [Business JSONL](../outputs/20261203-085409-537854/business-qa.jsonl)

## XML and JSON contract examples

The first-pass design records propose the following behavior for a successful match with `includeLookupMeta=true`. The acceptance checks cover each entry separately, including an omitted or disabled option and preservation of existing error responses. An `EMPTY` case requires an explicit successful empty branch in the source. [Design JSONL](../outputs/20261203-085409-537854/architecture-design.jsonl) · [Independent verification](../outputs/20261203-085409-537854/delivery-verification.json)

| Existing response and entry | Proposed contract | Evidence in the pinned source |
|---|---|---|
| XML · `CatalogResource.getCatalogXmlOriginal` · `repo.qa.3a784ab8c298c94e8491` | Keep the media type and XML document. Return `X-Lookup-Match: FOUND` as a response header. | `CatalogResource.java:145` declares `TEXT_XML`. Lines 182–195 stream and return the document. |
| Top-level JSON array · `CatalogResource.getCatalogJson` · same question | Keep the media type and array body. Return `X-Lookup-Match: FOUND` as a response header. | `CatalogResource.java:267–269` declares the array response. Lines 283 and 293 create and return the collection. |
| JSON object · `AccountResource.getAccount` · `repo.qa.3c072531438af21309df` | Keep existing object fields. Add `lookupMeta.matchState=FOUND` in the body and preserve the existing 400 and 404 responses. | `AccountResource.java:201–205` declares the JSON and error responses. Lines 214–215 return `AccountJson`. |
