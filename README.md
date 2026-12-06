# Local Repository Q&A Dataset Pipeline

**English** · [简体中文](README.zh-CN.md) · [हिन्दी](README.hi.md)

<a name="start-here"></a>
This project turns a local Java Git repository into source-backed business Q&A and architecture design records. It also drafts a design for a supplied requirement. The **2025 Interview Homework D** delivery uses Kill Bill and contains 160 questions in English, Simplified Chinese and Hindi, with one record per language for each question.

[Scenarios and examples](#core-scenarios) · [Delivery files](#formal-delivery) · [Quick start](#first-run-setup)

## 1. Target repository

[Kill Bill](https://github.com/killbill/killbill) is an open-source Java billing and payments platform. The analysis covers business entry points and traceable Java calls, including payments, invoices, accounts, subscriptions, bundles and product catalog operations. The source is read from the [pinned commit](https://github.com/killbill/killbill/tree/5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9) `5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9` without modifying the checkout.

<a name="core-scenarios"></a>
<a name="two-core-scenarios"></a>
## 2. Supported scenarios

<a name="business-qa-example"></a>
### Business Q&A: payment dispatch

**Question.** How does `PaymentResource.createComboPayment` handle each transaction type?

**Answer.** `AUTHORIZE` calls `createAuthorizationWithPaymentControl`, `PURCHASE` calls `createPurchaseWithPaymentControl`, and `CREDIT` calls `createCreditWithPaymentControl` on `paymentApi`. An unsupported type returns HTTP 412. For the three supported types, the method builds the payment response after calling the payment API.

**Evidence.** Find question `repo.qa.509d700084a978c65b0b` in the business JSONL. Follow `reasoning_trace` to the cited `evidence` and lines 745–764 of `PaymentResource.java`. [Business JSONL](outputs/killbill-formal-release/business-qa.jsonl) · [Pinned source](https://github.com/killbill/killbill/blob/5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9/jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java#L745-L764)

<a name="external-requirement-example"></a>
<a name="architecture-design-invoice-item-dry-run"></a>
### Architecture design: invoice-item custom-field dry run

**Requirement.** Add `dryRun=true` to invoice-item custom-field updates so callers can validate without persisting changes.

**Proposal and acceptance.** Run the existing field validation before branching. With valid input and `dryRun=true`, return HTTP 204 without writing. With the flag omitted, retain the existing write and response. Invalid input still follows the existing error path. The local Qwen model generated this proposal. Independent Git verification checked the citations. The acceptance cases describe the proposed behavior and are pending human review. The Java change has yet to be implemented, so post-implementation tests have not run.

**Evidence.** `InvoiceItemResource.java` lines 144–158 show the entry point. `JaxRsResourceBase.java` lines 277–289 show validation, persistence and the current response. The design JSONL links these excerpts to `design_trace`. [Input](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/input.json) · [Design and trace](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/architecture-design.jsonl) · [Structured plan](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/requirement-plan.json) · [Model run report](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/generation-report.json) · [Git verification](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/delivery-verification.json)

## 3. Core design principles

1. **Use the call graph to locate relevant code.** Parse complete Java files with Tree-sitter. Find entry points, follow resolvable calls and retain unresolved boundaries so the evidence has a clear scope.
2. **Check citations against the pinned Git commit.** Read the original lines by repository-relative path and inclusive line range. Validate record structure and references, then compare the cited excerpts against Git in a separate run.
3. **Split by source group.** Use `group_id` to keep questions backed by the same operation and evidence and all their language versions together in either training or test data.

<a name="pipeline-overview"></a>
## 4. End-to-end workflow

```
Read Java source from the specified Git commit in a local repository
↓
Parse Java and index classes, methods and call sites
↓
Resolve method call targets and build the call graph
↓
Identify business entry points, trace business flows through the call graph, and extract source evidence from the specified commit
↓
Generate business Q&A and architecture design Q&A from business flows and source evidence
↓
Validate records in all three languages and their source citations, then split the data by source group into training and test sets
↓
Export the datasets and validation reports
↓
(Optional) Fine-tune a small model, generate answers on the test set, and evaluate them
```

## 5. Documentation guide

| Document | What it covers |
| --- | --- |
| [System design and data format](docs/dataset-format.en.md) | Pipeline internals, record fields, business reasoning, design decisions and coverage. |
| [JSON Schema](schemas/record.schema.json) | Machine-readable validation rules for both kinds of record. |
| [Windows desktop guide](docs/windows-desktop.md) | Tkinter launch, workspaces, local question lookup and optional model setup. |

## 6. Pipeline steps

| Step | Python package or file | Purpose |
| --- | --- | --- |
| **1. Entry point and task dispatch** | `src/data_pipeline/` | Accept inputs and dispatch the requested workflow. Manage run directories and output files. |
| 1-1 | `src/data_pipeline/generate_dataset.py` | Route requests to automatic batch generation, design from a supplied requirement, or question-bank lookup. In automatic mode, run validation (4-1), write outputs (1-2), then split the data (4-2) if the question targets are met. |
| 1-2 | `src/data_pipeline/run_output.py` | Create timestamped run directories, handle output paths, and write records and generation reports. |
| **2. Repository analysis** | `src/source_analysis/` | Read the pinned commit, build the Java call graph, and locate source evidence. |
| 2-1 | `src/source_analysis/git_source.py` | Identify the repository and read the bytes of files stored in Git. |
| 2-2 | `src/source_analysis/discover_flows.py` | Parse Java, index classes and methods, resolve calls, and trace reachable code from business entry points. |
| 2-3 | `src/source_analysis/source_evidence.py` | Extract source by file and line range from the pinned commit and verify quoted excerpts against Git. |
| 2-4 | `src/source_analysis/design_source_search.py` | Rank relevant entry points and follow their calls to locate implementation evidence for a requirement or question. |
| **3. Q&A and design generation** | `src/qa_generation/` · `src/model_runtime/` · `finetuning/` | Use rules for batch generation, compose designs from requirements, answer questions from the bank, and use local inference where needed. |
| 3-1 | `src/qa_generation/automatic_question_generation.py` | Select business flows and design cases from the call graph, deduplicate them, and build records using rules. Automatic batches do not call the local model. |
| 3-2 | `src/qa_generation/lookup_response.py` | Inspect Java lookup responses for status, media type and body shape to support design rules for optional metadata. |
| 3-3 | `src/qa_generation/design_rules.py` | Infer design approaches and their scope from the operations and conditions found in source workflows. |
| 3-4 | `src/qa_generation/compose_automatic_qa.py` | Compose business answers and design proposals in three languages from the same source-backed facts, rules and evidence. |
| 3-5 | `src/qa_generation/requirement_design.py` | Read the requirement, call 2-4 to locate relevant source, then hand the evidence to 3-6 to build the design. Model calls go through 3-8 to 3-9. |
| 3-6 | `src/qa_generation/design_plan_content.py` | Generate and validate a shared design plan, then render it in the requested languages with source references. |
| 3-7 | `src/qa_generation/question_answer.py` | Look up an answer for the same repository and commit first. On a miss, 1-1 calls 5-4 to prepare a matching Astra adapter, then this branch uses 3-8 for local inference. |
| 3-8 | `src/model_runtime/local_model_client.py` | Start 3-9 as a local subprocess and exchange model requests and responses as JSON lines. |
| 3-9 | `finetuning/local_model_backend.py` | Load the local base model and any supplied Astra adapter, run inference, and return generated text. |
| **4. Dataset delivery** | `src/data_pipeline/` | Validate, split, export, recheck and revise datasets. Reuse 1-2 to write run artifacts. |
| 4-1 | `src/data_pipeline/dataset_validation.py` | Check record schemas, source citation references, and consistency across language versions. |
| 4-2 | `src/data_pipeline/split_dataset.py` | Keep each source group in one partition. Write train and test JSONL, a split manifest and Alpaca exports. |
| 4-3 | `src/data_pipeline/release_layout.py` | Resolve historical batch IDs and shared artifacts after a release moves folders. |
| 4-4 | `src/data_pipeline/verify_release.py` | Provide an independent entry point to recheck records and evidence against the pinned source, and validate a split when present. |
| 4-5 | `src/data_pipeline/revise_dataset.py` | Provide a separate entry point to apply reviewed corrections, recheck the data, and write a new batch. |
| **5. Optional fine-tuning and evaluation** | `finetuning/` · `src/model_runtime/` | Train and evaluate model adapters and prepare a matching Astra adapter for local Q&A. |
| 5-1 | `finetuning/train_and_evaluate.py` | Fine-tune Qwen with LoRA and Astra and coordinate evaluation of the base model and both adapters. |
| 5-2 | `finetuning/smoke_test.py` | Run a small CUDA training and reload check. Supply shared helpers for data encoding, Astra calibration and adapter export. |
| 5-3 | `finetuning/evaluation.py` | Generate answers on the test set, run deterministic checks, and export materials for human review. |
| 5-4 | `src/model_runtime/astra_adapter_manager.py` | Verify the training batch and adapter compatibility. Reuse a matching adapter or call 5-5 if training is needed and the prerequisites are met. |
| 5-5 | `finetuning/train_question_astra.py` | Train Astra on the matched data for offline Q&A, export the adapter and verify that it reloads. |

### Supporting tests

| Related step | Python file | Coverage |
| --- | --- | --- |
| 1-1 | `tests/test_generate_dataset.py` | The generation entry point, including validation before writing and splitting. |
| 2-2 | `tests/test_discover_flows.py` | Call target resolution, callbacks, and unconfirmed candidates. |
| 3-1 | `tests/test_automatic_question_generation.py` | Business and design rules, deduplication, and three-language evidence alignment. |
| 3-5 | `tests/test_requirement_design.py` | Requirement input, source search, and design contracts. |
| 3-7 | `tests/test_question_answer.py` | Question-bank matches, evidence verification, and the adapter fallback on a miss. |
| 4-1 | `tests/test_dataset_format.py` | Record schema, language coverage and citation validation. |
| 4-2 | `tests/test_split_dataset.py` | Source-group partitioning, reproducibility, and Alpaca export. |

<a name="formal-delivery"></a>
## 7. Delivery artifacts

| Artifact | Where to open it | Purpose |
| --- | --- | --- |
| [Formal release](outputs/killbill-formal-release) | [Business JSONL](outputs/killbill-formal-release/business-qa.jsonl) · [Design JSONL](outputs/killbill-formal-release/architecture-design.jsonl) · [Generation report](outputs/killbill-formal-release/generation-report.json) · [Git verification](outputs/killbill-formal-release/delivery-verification.json) | Training and evaluation batch. 110 business questions and 50 design questions produce 480 records. Git verification checked 579 source excerpts. |
| Formal train/test split | [Original train](outputs/killbill-formal-release/dataset/train.jsonl) · [Original test](outputs/killbill-formal-release/dataset/test.jsonl) · [Split manifest](outputs/killbill-formal-release/dataset/split-manifest.json) | 384 train and 96 test records. Source groups are disjoint. |
| Alpaca compatibility export | [Alpaca train](outputs/killbill-formal-release/dataset/train_alpaca.jsonl) · [Alpaca test](outputs/killbill-formal-release/dataset/test_alpaca.jsonl) · [LLaMA-Factory registry](outputs/killbill-formal-release/dataset/dataset_info.json) | Compatibility files derived from the original split. Formal training used the original JSONL. |
| [Item-by-item static revision](outputs/killbill-reviewed-dataset) | [Revision report](outputs/killbill-reviewed-dataset/revision-report.json) · [Full static review](outputs/killbill-reviewed-dataset/revision-full-review.jsonl) · [Business JSONL](outputs/killbill-reviewed-dataset/business-qa.jsonl) · [Design JSONL](outputs/killbill-reviewed-dataset/architecture-design.jsonl) · [Generation report](outputs/killbill-reviewed-dataset/generation-report.json) · [Git verification](outputs/killbill-reviewed-dataset/delivery-verification.json) | Issues in 54 targeted questions were resolved, and 612 Git evidence spans were verified. Tests run after implementing the proposed changes: 0. |
| [Full regeneration reference](outputs/killbill-regeneration-reference) | [Hash comparison](outputs/killbill-regeneration-reference/evidence-migration.json) · [Business JSONL](outputs/killbill-regeneration-reference/business-qa.jsonl) · [Design JSONL](outputs/killbill-regeneration-reference/architecture-design.jsonl) · [Generation report](outputs/killbill-regeneration-reference/generation-report.json) · [Git verification](outputs/killbill-regeneration-reference/delivery-verification.json) | 627 Git evidence spans. Two recorded runs matched all four JSONL SHA-256 hashes. |
| [Spring Petclinic cross-repository check](outputs/spring-petclinic-validation) | [Business JSONL](outputs/spring-petclinic-validation/business-qa.jsonl) · [Design JSONL](outputs/spring-petclinic-validation/architecture-design.jsonl) · [Generation report](outputs/spring-petclinic-validation/generation-report.json) · [Git verification](outputs/spring-petclinic-validation/delivery-verification.json) | At commit `6b2ad3e46f086bcafdb102314a605e837f582e1e`, the Spring MVC check produced 2 business and 2 design questions, 12 records and 10 verified Git evidence spans. |

<a name="run-it-yourself"></a>
## 8. How to run

<a name="first-run-setup"></a>
<a name="pipeline-environment"></a>
### Prepare the environment

Open **Windows PowerShell** at this project’s root. Install Git and Python 3.14 with the Windows `py` launcher. Set `$repo` to your local Kill Bill checkout or a new path under an existing writable parent directory. Cloning, fetching and installing dependencies require network access. The setup checks that `origin` is `https://github.com/killbill/killbill.git` and that the pinned commit is available. Keep this session open for the following commands.

```powershell
git --version
py -3.14 -V
Get-Item -LiteralPath './requirements-flow.txt' -ErrorAction Stop
$repo = 'C:/repos/killbill'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'
if (-not (Test-Path -LiteralPath $repo)) {
    git clone --no-checkout https://github.com/killbill/killbill.git $repo
    if ($LASTEXITCODE -ne 0) { throw 'Kill Bill clone failed' }
}
$sourceOrigin = git -C $repo config --get remote.origin.url
if ($LASTEXITCODE -ne 0 -or $sourceOrigin -cne 'https://github.com/killbill/killbill.git') {
    throw 'Set $repo to the Kill Bill checkout with the expected origin'
}
git -C $repo cat-file -e "$commit^{commit}" 2>$null
if ($LASTEXITCODE -ne 0) {
    git -C $repo fetch origin
    if ($LASTEXITCODE -ne 0) { throw 'Kill Bill fetch failed' }
    git -C $repo cat-file -e "$commit^{commit}"
    if ($LASTEXITCODE -ne 0) { throw 'Pinned Kill Bill commit is missing' }
}
py -3.14 -m venv .flow-venv
if ($LASTEXITCODE -ne 0) { throw 'Could not create .flow-venv' }
$flow = '.\.flow-venv\Scripts\python.exe'
$env:PYTHONPATH = (Join-Path (Get-Location) 'src')
& $flow -m pip install -r requirements-flow.txt
if ($LASTEXITCODE -ne 0) { throw 'Pipeline dependencies failed to install' }
```

<a name="verify-the-delivery-and-generate-a-sample"></a>
### Verify the formal delivery

This command is read-only. Expect 160 questions, 480 validated records and 579 Git evidence spans, with the same source group never appearing in both partitions.

```powershell
$formal = 'outputs/killbill-formal-release'
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir $formal
if ($LASTEXITCODE -ne 0) { throw 'Formal release verification failed' }
```

### Generate a minimal sample

This run generates 2 questions and 6 records: one business question, one design question and three language versions of each. Open `business-qa.jsonl`, `architecture-design.jsonl` and `generation-report.json` in the timestamped folder printed after `Run directory:`.

```powershell
& $flow -B -m data_pipeline.generate_dataset --repo $repo --commit $commit --auto-pilot 1 1
if ($LASTEXITCODE -ne 0) { throw 'Quick generation failed' }
```

<a name="regenerate-the-full-kill-bill-dataset"></a>
<details>
<summary>Full Kill Bill regeneration and hash comparison</summary>

Run [the environment setup](#first-run-setup) first. Expect the same question and record counts as the formal batch, including the sizes of the train and test sets. Paste the new run directory when prompted. Compare its four JSONL files with the bundled regeneration reference. With the recorded reference configuration, expect 627 evidence spans and four `Match = True` results.

```powershell
$reference = 'outputs/killbill-regeneration-reference'
& $flow -B -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw 'Python regression failed' }
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir $reference
if ($LASTEXITCODE -ne 0) { throw 'Reference release verification failed' }
& $flow -B -m data_pipeline.generate_dataset --repo $repo --commit $commit --auto-pilot 110 50
if ($LASTEXITCODE -ne 0) { throw 'Generation failed. See generation-report.json.' }
$run = Read-Host 'Paste only the path after Run directory:'
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir $run
if ($LASTEXITCODE -ne 0) { throw 'New run verification failed' }
foreach ($file in 'business-qa.jsonl','architecture-design.jsonl','dataset/train.jsonl','dataset/test.jsonl') {
    $actual = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $run $file)).Hash
    $expected = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $reference $file)).Hash
    [pscustomobject]@{ File = $file; Match = ($actual -eq $expected); Actual = $actual; Expected = $expected }
}
```

</details>

<a name="question-bank-and-alpaca-export"></a>
<details>
<summary>Question-bank lookup and Alpaca export</summary>

Run [the environment setup](#first-run-setup) first. The question about undoing a subscription cancellation should be answered from the question bank without a model. The new `generation-report.json` should show `question_route` as `corpus_hit`. The next command verifies the bundled example. Export-only validates the existing split and refreshes the two Alpaca JSONL files and `dataset_info.json`. It preserves the original split and row order and stores the question, serialized evidence and serialized structured answer as `instruction`, `input` and `output`.

```powershell
$formal = 'outputs/killbill-formal-release'
& $flow -B -m data_pipeline.generate_dataset --repo $repo --commit $commit --question-file docs/questions/uncancel-paraphrase.json
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir (Join-Path $formal 'examples/uncancel-question')
& $flow -B -m data_pipeline.split_dataset --run-dir $formal --export-alpaca-only
```

In LLaMA-Factory, point `dataset_dir` to the formal `dataset/` directory and select `killbill_train` and `killbill_test`. Each language contributes 128 train and 32 test records. The JSONL rows and registry were validated locally. The LLaMA-Factory preprocessing step was not run. [Qwen format](https://qwen15.readthedocs.io/en/stable/training/llama_factory.html) · [LLaMA-Factory format](https://github.com/hiyouga/LlamaFactory/blob/main/data/README.md) · [Recorded question-bank hit](outputs/killbill-formal-release/examples/uncancel-question/question-answer.jsonl) · [Git verification](outputs/killbill-formal-release/examples/uncancel-question/delivery-verification.json)

</details>

<a name="check-the-other-reference-batches"></a>
<details>
<summary>Verification of the static revision and Spring Petclinic</summary>

Run [the environment setup](#first-run-setup) first. Set `$petclinic` to a local checkout with `https://github.com/spring-projects/spring-petclinic.git` as `origin`, or to a new path under an existing writable parent directory. The verifier uses each batch’s pinned commit. Keep the four delivery folders together under `outputs/` so they can resolve shared files. The last command regenerates the Petclinic sample.

```powershell
$revision = 'outputs/killbill-reviewed-dataset'
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir $revision

$petclinic = 'C:/repos/spring-petclinic'
$petclinicCommit = '6b2ad3e46f086bcafdb102314a605e837f582e1e'
if (-not (Test-Path -LiteralPath $petclinic)) {
    git clone --no-checkout https://github.com/spring-projects/spring-petclinic.git $petclinic
    if ($LASTEXITCODE -ne 0) { throw 'Spring Petclinic clone failed' }
}
$petclinicOrigin = git -C $petclinic config --get remote.origin.url
if ($LASTEXITCODE -ne 0 -or $petclinicOrigin -cne 'https://github.com/spring-projects/spring-petclinic.git') {
    throw 'Set $petclinic to the Spring Petclinic checkout with the expected origin'
}
git -C $petclinic cat-file -e "$petclinicCommit^{commit}" 2>$null
if ($LASTEXITCODE -ne 0) {
    git -C $petclinic fetch origin
    if ($LASTEXITCODE -ne 0) { throw 'Spring Petclinic fetch failed' }
    git -C $petclinic cat-file -e "$petclinicCommit^{commit}"
    if ($LASTEXITCODE -ne 0) { throw 'Pinned Spring Petclinic commit is missing' }
}
& $flow -B -m data_pipeline.verify_release --repo $petclinic --run-dir outputs/spring-petclinic-validation
& $flow -B -m data_pipeline.generate_dataset --repo $petclinic --commit $petclinicCommit --auto-pilot 2 2
```

The following command applies the same review cases to the formal batch and writes a separate timestamped revision.

```powershell
$formal = 'outputs/killbill-formal-release'
& $flow -B -m data_pipeline.revise_dataset --repo $repo --run-dir $formal --review-cases docs/data-quality-revision-cases.json
```

</details>

<a name="local-model-and-adapter-setup"></a>
<a name="optional-local-model-and-adapters"></a>
## 9. Optional fine-tuning and evaluation

The formal split was used for local **Qwen2.5-1.5B-Instruct** fine-tuning with LoRA and Astra. The base model and both adapters produced 96 answers each on the full test set. A Codex blind review sampled 12 distinct questions (6 business, 6 design) in all three languages, for 36 answers per model and 108 in total. On this sample, the means for Base, LoRA and Astra were 2.50, 3.14 and 3.50 out of 6. Some truncated Hindi design answers omitted acceptance conditions.

[Training and evaluation report](outputs/killbill-formal-release/finetuning/run-report.json) · [Blind-review method and results](outputs/killbill-formal-release/finetuning/quality-evaluation.md) · [Blind scores](outputs/killbill-formal-release/finetuning/quality-blind-scores.lock.jsonl) · [Base answers](outputs/killbill-formal-release/finetuning/base-test-answers.jsonl) · [LoRA answers](outputs/killbill-formal-release/finetuning/lora-test-answers.jsonl) · [Astra answers](outputs/killbill-formal-release/finetuning/astra-test-answers.jsonl) · [LoRA adapter](outputs/killbill-formal-release/finetuning/lora-adapter) · [Astra adapter](outputs/killbill-formal-release/finetuning/astra-converted-adapter)

<details>
<summary>Model setup, local design and inference demo, and training</summary>

Complete [the pipeline setup](#first-run-setup) first. Install Python 3.12 with the Windows `py` launcher for the separate model environment. Installing dependencies or downloading weights requires network access. The commands below use the recorded Windows CUDA 12.8 configuration. Inference can use a compatible CPU PyTorch build. Astra training needs a BF16-capable CUDA GPU. Set `$model` to your existing checkpoint if already downloaded.

```powershell
py -3.12 -m venv .train-venv
if ($LASTEXITCODE -ne 0) { throw 'Could not create .train-venv' }
$train = '.\.train-venv\Scripts\python.exe'
& $train -m pip install torch==2.9.1+cu128 --index-url https://download.pytorch.org/whl/cu128
if ($LASTEXITCODE -ne 0) { throw 'PyTorch installation failed' }
& $train -m pip install -r requirements-train.txt
if ($LASTEXITCODE -ne 0) { throw 'Model dependencies failed to install' }
$model = Join-Path (Split-Path (Get-Location).Path -Parent) 'models/Qwen2.5-1.5B-Instruct'
if (-not (Test-Path -LiteralPath (Join-Path $model 'model.safetensors'))) {
    .\.train-venv\Scripts\hf.exe download Qwen/Qwen2.5-1.5B-Instruct --revision 989aa7980e4cf806f80c7fef2b1adb7bc71aa306 --local-dir $model --include '*.json' '*.safetensors' 'merges.txt'
    if ($LASTEXITCODE -ne 0) { throw 'Base model download failed' }
}
$expected = 'dd924a11b4c220f385b51ffa522daea7c9f3d850e31b162bb5661df483c6d3ee'
if ((Get-FileHash -Algorithm SHA256 (Join-Path $model 'model.safetensors')).Hash -ne $expected) {
    throw 'Base model weight hash mismatch'
}
$env:REQUIREMENT_MODEL_DIR = $model
```

Run the bundled `dryRun` input on the local model and open the new design and run report. Paste the new run path to verify its Git citations.

```powershell
$formal = 'outputs/killbill-formal-release'
$inputFile = Join-Path $formal 'examples/invoice-item-field-dry-run/input.json'
& $flow -B -m data_pipeline.generate_dataset --repo $repo --commit $commit --requirement-file $inputFile
if ($LASTEXITCODE -ne 0) { throw 'Design generation failed. See generation-report.json.' }
$designRun = Read-Host 'Paste only the path after Run directory:'
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir $designRun
```

The explicit-path demo checks the bundled Astra weight hash and runs inference. Use it if the base model path differs from the path recorded during training, which affects automatic adapter matching. On a CLI question-bank miss, training starts only if the local model, its Python environment and a matching, verified training split are available and there is no reusable adapter.

```powershell
$finetuning = Join-Path $formal 'finetuning'
$adapter = Join-Path $finetuning 'astra-converted-adapter'
$report = Get-Content -Encoding UTF8 -Raw (Join-Path $finetuning 'run-report.json') | ConvertFrom-Json
if ((Get-FileHash -Algorithm SHA256 (Join-Path $adapter 'adapter_model.safetensors')).Hash -ne $report.training.astra.adapter_sha256) {
    throw 'Astra weight hash mismatch'
}
'{"messages":[{"role":"user","content":"Summarize the role of a billing subscription."}],"max_new_tokens":32}' |
    & $train -B finetuning/local_model_backend.py $model $adapter
```

This command uses the original JSONL and the retained calibration sample list. It writes new weights and evaluation files to a separate directory.

```powershell
$trainingRun = Join-Path 'outputs' ('training-' + (Get-Date -Format 'yyyyMMdd-HHmmss-ffffff'))
& $train -B finetuning/train_and_evaluate.py --model-dir $model --dataset-dir (Join-Path $formal 'dataset') --smoke-report (Join-Path $formal 'finetuning-smoke/smoke-report.json') --output-dir $trainingRun
```

</details>

## 10. Windows desktop app

The desktop app provides a graphical interface for importing repositories, generating example questions and answers, and viewing source evidence. Add a local Git repository or import one from a public GitHub URL. The app pins the current Git commit. For a new project without a question bank, it starts a batch of 2 business questions and 2 architecture design questions, each in Simplified Chinese, English and Hindi.

After selecting a project, choose an example from the question bank and view its answer, cited source excerpts and line numbers. An existing question bank can be searched directly. For questions outside the bank, configure a local model and a matching Astra adapter to generate answers.

[Windows desktop guide](docs/windows-desktop.md)
