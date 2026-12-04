# Repository Q&A Dataset Pipeline

**English** · [简体中文](README.zh-CN.md) · [हिन्दी](README.hi.md)

## Start here

| Review | Where to start | What to expect |
|---|---|---|
| Verify the formal batch, then generate a quick sample | Run the two PowerShell commands below. | Read-only verification of 160 questions, 480 records and 579 source spans. The quick run creates two questions and 6 records in English, Simplified Chinese and Hindi. |
| Follow a business answer to source | [Payment dispatch and reasoning](docs/reviewer-guide.en.md#business-qa-example) · [Source lines 745–764](https://github.com/killbill/killbill/blob/5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9/jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java#L745-L764) · [Business JSONL](outputs/20261202-200009-889082/business-qa.jsonl) | Find `repo.qa.509d700084a978c65b0b`. Follow `reasoning_trace` from `AUTHORIZE`, `PURCHASE` and `CREDIT` to their payment API calls, and from the default branch to HTTP 412. |
| Follow an external requirement through design | [Invoice-item `dryRun` input](outputs/20261203-070929-286989/requirement-input.json) · [Design, source evidence and `design_trace`](outputs/20261203-070929-286989/architecture-design.jsonl) · [Run report](outputs/20261203-070929-286989/generation-report.json) | The proposed change preserves validation and returns HTTP 204 with no write when `dryRun=true` and input is valid. The existing write path remains the default. |
| Review the full submission | [Reviewer guide](docs/reviewer-guide.en.md) · [Submission checklist](docs/submission-checklist.en.md) · [Full regeneration](#regenerate-the-full-kill-bill-dataset) | Full question index, coverage, source and split checks, and model evaluation details. |

Open PowerShell at the project root from a clone or an extracted GitHub archive. Replace `$repo` with the path to your local Kill Bill checkout. [Set up the pinned checkout and Python](#regenerate-the-full-kill-bill-dataset). If reusing a pipeline environment, point `$flow` to its absolute Python path.

```powershell
$repo = 'C:/repos/killbill'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'
$flow = '.\.flow-venv\Scripts\python.exe'
& $flow -B src/verify_release.py --repo $repo --run-dir 'outputs/20261202-200009-889082'
& $flow -B src/generate_dataset.py --repo $repo --commit $commit --auto-pilot 1 1
```

### Which batch to use

| Batch | Purpose | Git evidence spans |
|---|---|---:|
| `20261202-200009-889082` | Formal training and evaluation. [Train](outputs/20261202-200009-889082/dataset/train.jsonl) · [Test](outputs/20261202-200009-889082/dataset/test.jsonl) · [LoRA](outputs/20261202-200009-889082/finetuning/lora-adapter/adapter_model.safetensors) · [Astra](outputs/20261202-200009-889082/finetuning/astra-converted-adapter/adapter_model.safetensors) · [Run report](outputs/20261202-200009-889082/finetuning/run-report.json) · [Base answers](outputs/20261202-200009-889082/finetuning/base-test-answers.jsonl) · [LoRA answers](outputs/20261202-200009-889082/finetuning/lora-test-answers.jsonl) · [Astra answers](outputs/20261202-200009-889082/finetuning/astra-test-answers.jsonl) · [Blind review](docs/reports/quality-evaluation.en.md) | 579 |
| `20261203-081908-448784` | Item-by-item static revision. In parent-child invoice aggregation, count late distinct child invoices and deduplicate replays of the same child invoice. [Design example `repo.qa.946e33f1ba346e3f004e`](docs/data-quality-revision.en.md#before-and-after-examples) · [Revision report](outputs/20261203-081908-448784/revision-report.json) | 612 |
| `20261203-085409-537854` | Full automatic-generation reference. Compare the four JSONL hashes in the [full rerun](#regenerate-the-full-kill-bill-dataset). [XML/JSON contracts](docs/reviewer-guide.en.md#xmljson-verification-on-first-generation) · [Design JSONL](outputs/20261203-085409-537854/architecture-design.jsonl) · [Verification](outputs/20261203-085409-537854/delivery-verification.json) | 627 |

Git verification checks excerpts, locations and record associations. Acceptance checks describe proposed Java changes. The static revision records 0 tests executed after implementation. On the formal test set, the base model, LoRA and Astra each produced 96 answers. The Codex blind review sampled 12 unique questions in three languages, covering 36 test records and 108 answers. [Scoring and sampling method](docs/reports/quality-evaluation.en.md)

Windows verification passed 65 Python tests. A full rerun matched all four JSONL SHA-256 hashes in the automatic-generation reference batch. The local-model `dryRun` run passed Git evidence checks. Both released adapters are in the formal batch. The [explicit-path Astra demo](#load-the-released-astra-adapter-on-another-machine) passed after relocation, where automatic matching rejected the old absolute paths. Download the [pinned base checkpoint](#local-model-and-adapter-setup) separately.

Generate business Q&A and architecture design questions from a local Java Git repository, with every question available in Simplified Chinese, English, and Hindi. Entry discovery supports JAX-RS, composed Spring MVC routing annotations, and recognized event subscriptions. New artifacts go to the output directory. Source is read from Git objects at the pinned commit.

Start with the [Reviewer Guide and Deliverables](docs/reviewer-guide.en.md). It maps the assignment to submission files, reproduction commands, workflow diagrams, and the full question index.

The [Documentation language map](docs/documentation-languages.json) lists every documentation page and its original report, where applicable.

For *2025 Interview Homework D*, see the [Submission Checklist](docs/submission-checklist.en.md) and [System Design and Data Format](docs/dataset-format.en.md). The [accepted Kill Bill batch](outputs/20261202-200009-889082/generation-report.json) contains 110 business questions and 50 design questions, totaling 480 records across three languages. The source-group split has 384 training and 96 test records.

The checklist walks through [payment dispatch as a business example and account lookup as a design example](docs/submission-checklist.en.md#review-one-real-example-from-each-task). [Business data](outputs/20261202-200009-889082/business-qa.jsonl) · [Design data](outputs/20261202-200009-889082/architecture-design.jsonl) · [Split manifest](outputs/20261202-200009-889082/dataset/split-manifest.json)

<a name="windows-desktop-app"></a>
## Windows desktop app

Launch the Tkinter app from the repository root. The first launch is in English. Switch between English, Simplified Chinese, and Hindi in the top right. The app remembers the workspace and language.

```powershell
.\.flow-venv\Scripts\python.exe -B src/desktop_app.py
```

Add a local Git repository or a public GitHub link to the workspace. The app generates and reuses a trilingual question bank for each project and pinned commit. It searches the bank first. On a miss, it can use a matching Astra adapter or ask whether to set up a model. Windows tests covered inference with an existing model and adapter and automatic retry after training. The first download was simulated. The delivery includes Python source and has no packaged EXE. [Desktop launch, workspace, and model setup](docs/windows-desktop.md)

<a name="regenerate-the-full-kill-bill-dataset"></a>
## Regenerate the full Kill Bill dataset

Open PowerShell at the project root. Replace `C:/repos/killbill` in each example with the root of the Kill Bill Git repository on your machine. Single quotes are allowed around the path. To verify a delivered batch or find a question-bank match, the repository must contain the pinned commit below and have `origin` set to `https://github.com/killbill/killbill.git`.

For a fresh source repository, replace `C:/repos/killbill` with a destination outside this project and run the following commands. For an existing repository, run the last two commands to verify the URL and commit. If the commit is missing, run `git -C $repo fetch origin` first. The tool reads objects at the pinned Git commit directly.

```powershell
$repo = 'C:/repos/killbill'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'
git clone --no-checkout https://github.com/killbill/killbill.git $repo
git -C $repo remote get-url origin
git -C $repo cat-file -e "$commit^{commit}"
```

Create `.flow-venv` using Python 3.14. [Data pipeline dependencies](requirements-flow.txt)

```powershell
py -3.14 -m venv .flow-venv
$flow = '.\.flow-venv\Scripts\python.exe'
& $flow -m pip install -r requirements-flow.txt
```

The full run writes 110 business and 50 design questions. Verify the printed run directory, then compare the two Q&A files and the train and test files to the bundled reference. Expect 480 records, 627 Git evidence spans and disjoint source groups, with 384 training and 96 test rows.

```powershell
& $flow -B src/generate_dataset.py --repo $repo --commit $commit --auto-pilot 110 50
$run = Read-Host 'Paste the Run directory printed above'
& $flow -B src/verify_release.py --repo $repo --run-dir $run
$baseline = 'outputs/20261203-085409-537854'
foreach ($file in 'business-qa.jsonl','architecture-design.jsonl','dataset/train.jsonl','dataset/test.jsonl') {
    $actual = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $run $file)).Hash
    $expected = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $baseline $file)).Hash
    [pscustomobject]@{ File = $file; Match = ($actual -eq $expected); Actual = $actual; Expected = $expected }
}
```

Each run creates a `YYYYMMDD-HHMMSS-ffffff` directory under the project's `outputs/` using the local system time and prints its actual path. `source-scan/` and `flow-discovery/` hold the index, call graph, and stage reports. The two Q&A JSONL files contain 330 and 150 records respectively. After validation the tool splits the data into training and test sets. `design-rules.json` records discovered design candidates and evidence. `generation-report.json` records coverage, validation results, and gaps. If a stage fails, the files already written remain available and the terminal and report identify the failed stage and cause.

<a name="generate-a-design-for-an-external-requirement"></a>
## Generate a design for an external requirement

Save the requirement as UTF-8 JSON. The only mandatory field is `requirement`. Write it once in Simplified Chinese, English, or Hindi. The default response language is the input language.

```json
{
  "requirement": "查询目录中某个订阅在指定日期的套餐时，如果找不到匹配事件，允许调用方选择获取结构化诊断。默认响应保持兼容。"
}
```

Select the output languages with `output_languages`. This example also specifies a query parameter, a media type, and a diagnostic code.

```json
{
  "requirement": "查询目录中某个订阅在指定日期的套餐时，如果找不到匹配事件，仅在查询参数 `diagnostics=true` 时以 `application/json` 返回结构化诊断 `code=NO_MATCHING_EVENT`。默认响应保持兼容。",
  "output_languages": ["zh-CN", "en", "hi"]
}
```

Run from the project root. The input JSON files are in [docs/requirements](docs/requirements).

```powershell
$repo = 'C:/repos/killbill'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'

.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --requirement-file docs/requirements/before-subscription-start.json
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --requirement-file docs/requirements/account-lookup-metadata.json
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --requirement-file docs/requirements/after-subscription-cancel.json
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --requirement-file docs/requirements/catalog-diagnostics-query.json
```

Each run emits a monolingual or multilingual design JSONL. All versions share the same `question_id`, source group, Git evidence, and structured plan. The tool searches the source index and call graph for business entry points and downstream implementations. A local Qwen2.5-1.5B-Instruct generates the current behavior, proposed changes, trade-offs, and acceptance criteria. Where the graph cannot resolve a binding, the report provides candidate locations and gaps. A request that says only “catalog lookup found no matching event” can refer to plans, phases, products, or price lists. The tool lists locations to help clarify the target.

You can request functionality outside the bank, such as a validation-only dry run for updates to invoice-item custom fields. This example has a single natural-language field.

```json
{
  "requirement": "For invoice item custom-field updates, support `dryRun=true`. Validate the same fields as the normal request and return HTTP 204 for valid input without calling the persistence operation. With the flag omitted, preserve the usual write and response. Show an invalid field still follows the existing error path."
}
```

```powershell
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --requirement-file docs/requirements/invoice-item-field-dry-run.json
```

External requirements load weights from the sibling `models/Qwen2.5-1.5B-Instruct` directory by default and use PyTorch and Transformers in `.train-venv`. The model runs offline without an API key. Statements about current behavior cite the pinned commit. The tool checks the plan against explicit flags, statuses, and compatibility constraints in the request and keeps the original model proposal in the report. The result directory contains an input snapshot, `requirement-plan.json`, `design-rules.json`, and `architecture-design.jsonl`. The generation report includes source candidates, backend, device, stages, checks, and failure reasons. `--auto-pilot` uses local rules and runs without the training environment or model. [Local model and adapter setup](#local-model-and-adapter-setup)

See [External Requirement Validation Runs](docs/requirement-validation.en.md) for the results and reproduction commands for original questions, paraphrases, changed constraints, and features outside the bank.

<a name="answer-questions-with-the-local-bank-and-astra"></a>
## Answer questions with the local bank and Astra

`--question-file` accepts both business and design questions. Its input is UTF-8 JSON with one nonempty `question` string. It answers in Simplified Chinese, English, or Hindi according to the input language by default. See [offline Q&A](src/question_answer.py) and [Astra adapter management](src/astra_adapter_manager.py).

```json
{"question": "网络超时后，客户端可能重发取消订阅请求，怎样保证只生效一次？"}
```

Run the following two Kill Bill examples from the project root.

```powershell
$repo = 'C:/repos/killbill'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --question-file docs/questions/uncancel-paraphrase.json
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --question-file docs/questions/tag-header-constraint.json
```

The bank search is restricted to the same repository, Git commit, and language. Conservative phrase normalization allows equivalent wording while preserving the objective, object, and all constraints. On a hit the tool verifies the Git evidence again and writes the original record to `question-answer.jsonl` in the new run directory. If equivalence cannot be established or the question adds a constraint, it tries local generation.

On a miss the default base model is the sibling `models/Qwen2.5-1.5B-Instruct` directory. Download the safetensors weights and tokenizer from `Qwen/Qwen2.5-1.5B-Instruct`, or point `REQUIREMENT_MODEL_DIR` to an existing local directory. The run report must verify the base-model path, source commit, training batch, hashes of the training file and split manifest, and hash of the converted weights. The formal Kill Bill adapter is at `outputs/20261202-200009-889082/finetuning/astra-converted-adapter`.

Automatic reuse also matches the absolute model, dataset, and adapter paths recorded in the original run report. On a reviewer machine with different project or model paths, the workflow may train an adapter. Read-only verification and bank hits only require a matching source repository and commit. To try the released weights on another machine, explicitly pass the local model and adapter paths. [Load the released Astra adapter on another machine](#load-the-released-astra-adapter-on-another-machine)

If an adapter is missing, Astra starts only when a matching training set is available. Training, export, and reload reuse the existing workflow. The new adapter goes into `astra-training/astra-converted-adapter/` in the run directory and can be reused for subsequent requests with the same training source. `--question-data-root` selects a separate set of generated batches for isolated validation. If the model or data is missing, the report gives the path or missing items together with the original command.

Every run saves `question-input.json` and `generation-report.json` in the timestamped directory printed to the terminal. Success also writes `question-answer.jsonl`. `question_route` distinguishes a bank hit, generation with an existing adapter, generation following training, and missing dependencies. The report lists the adapter actually loaded, Git evidence, and model stages.

The table links to available artifacts. `outputs/` paths shown as code are historical run records whose files are not included in the current workspace.

| Verified run | Result | Artifact or historical path |
|---|---|---|
| Paraphrased business question with the model path set to a nonexistent isolation directory | Matched the original English question and pinned Git evidence without invoking the model | Answer `outputs/20261203-031519-439314/question-answer.jsonl` · Report `outputs/20261203-031519-439314/generation-report.json` |
| Added a constraint for the name response header | Bank miss. Loaded the released Astra adapter and verified 112 tensors. The design covers opt-in, default off, and legacy errors. | Answer `outputs/20261203-031659-141828/question-answer.jsonl` · Report `outputs/20261203-031659-141828/generation-report.json` |
| Business question adds context order and success status | Bank miss. Loaded the released Astra adapter. Its identified uncancel call and line-by-line source verification established the order of the two context creations and HTTP 204. | Answer `outputs/20261203-032416-136454/question-answer.jsonl` · Report `outputs/20261203-032416-136454/generation-report.json` |
| Missing base model or matching data | Both runs exited with code 1 and reported the specific gap | Missing model `outputs/20261203-031048-408959/generation-report.json` · Missing data `outputs/20261203-031049-931112/generation-report.json` |
| Missing adapter on an isolated small batch | Trained for two epochs on 6 records with 2 actual updates. Answered after reload. A subsequent run reused the new adapter. | [Isolated batch](outputs/question-astra-isolation-c23ef42cb3c2490ea31804149f36f017/isolation.json) · Training report `outputs/20261203-031405-875864/astra-training/run-report.json` · Answer after training `outputs/20261203-031405-875864/question-answer.jsonl` · Reuse report `outputs/20261203-031638-469015/generation-report.json` |
| Regression checks for existing generation entry points | `--requirement-file` generated 3 records and `--auto-pilot 1 1` generated 6 | Requirement report `outputs/20261203-031756-938458/generation-report.json` · Automatic generation report `outputs/20261203-031045-089621/generation-report.json` |

Run the following commands to reproduce isolated training. If the export is already cached, the tool reuses it.

```powershell
$isolation = 'outputs/question-astra-isolation-c23ef42cb3c2490ea31804149f36f017'
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --question-file docs/questions/tag-header-constraint.json --question-data-root $isolation
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --question-file docs/questions/uncancel-context.json
```

<a name="split-an-existing-batch"></a>
## Split an existing batch

Run this command from the project root. It reads the two original Q&A JSONL files from the batch.

```powershell
.\.flow-venv\Scripts\python.exe -B src/split_dataset.py --run-dir outputs/20261202-200009-889082
```

Training and evaluation read `train.jsonl` and `test.jsonl` respectively under the batch's `dataset/`. `split-manifest.json` records input hashes, source commit, random seed, target and actual counts, and the source groups assigned to each set. The default seed is `20261202`. The split assigns whole groups to get as close as possible to 80/20 by unique question count, then to the target proportions by task. Both tasks and all language records are grouped by `group_id`. A rerun updates the same `dataset/`. Use the input hashes to confirm that the original Q&A is unchanged.

Use the following command to verify an existing batch without modifying it. It checks the JSONL, pinned Git evidence, and existing split again.

```powershell
$repo = 'C:/repos/killbill'
.\.flow-venv\Scripts\python.exe -B src/verify_release.py --repo $repo --run-dir outputs/20261202-200009-889082
```

<a name="switch-repositories"></a>
## Switch repositories

When `--commit` is omitted, the tool resolves the input repository's `HEAD`. Each run scans and builds the call graph from one pinned commit. Stages read upstream files in the current run directory. The source repository is read-only.

The Spring Petclinic reproduction used `--auto-pilot 2 2` at `6b2ad3e46f086bcafdb102314a605e837f582e1e` and covered Spring MVC reads and writes. [Command and scope](docs/submission-checklist.en.md#spring-petclinic) · [Generation report](outputs/20261203-072710-575956/generation-report.json)

<a name="optional-local-fine-tuning"></a>
## Optional local fine-tuning

Formal training and evaluation used the accepted batch `20261202-200009-889082`. Base Qwen2.5-1.5B-Instruct, standard LoRA, and Astra each produced 96 answers on the same test set. A trilingual Codex blind review sampled 12 unique questions and gave average scores of 2.50, 3.14, and 3.50 respectively out of 6. The [Submission Checklist](docs/submission-checklist.en.md) covers the run configuration, item-level results, Astra acceptance-test limitations, and the answer-rewriting comparison. [Formal run report](outputs/20261202-200009-889082/finetuning/run-report.json) · [Blind review](docs/reports/quality-evaluation.en.md) · [Standard LoRA](outputs/20261202-200009-889082/finetuning/lora-adapter/adapter_model.safetensors) · [Converted Astra weights](outputs/20261202-200009-889082/finetuning/astra-converted-adapter/adapter_model.safetensors)

Astra's length diagnostic, supervision and prompt diagnostic, and reference-answer rewriting comparison use scripts in `finetuning/experiments/`. [Current reproduction commands](docs/submission-checklist.en.md#reproduce-the-astra-experiments)

<a name="local-model-and-adapter-setup"></a>
### Local model and adapter setup

The formal run used the following Windows Python 3.12 and PyTorch CUDA 12.8 setup. Adapter training requires CUDA with BF16. Keep the base model outside the project directory. Point to an existing directory containing `config.json`, tokenizer files, and `model.safetensors`, or indexed sharded weights. Set `REQUIREMENT_PYTHON` to use another compatible interpreter. [Model page](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/tree/989aa7980e4cf806f80c7fef2b1adb7bc71aa306) · [Training and inference dependencies](requirements-train.txt)

Use the pinned base checkpoint below and check the weight hash before inference.

```powershell
py -3.12 -m venv .train-venv
.\.train-venv\Scripts\python.exe -m pip install torch==2.9.1+cu128 --index-url https://download.pytorch.org/whl/cu128
.\.train-venv\Scripts\python.exe -m pip install -r requirements-train.txt
$model = Join-Path (Split-Path (Get-Location).Path -Parent) 'models/Qwen2.5-1.5B-Instruct'
# Download only if needed. Otherwise set $model to the existing model directory.
.\.train-venv\Scripts\hf.exe download Qwen/Qwen2.5-1.5B-Instruct --revision 989aa7980e4cf806f80c7fef2b1adb7bc71aa306 --local-dir $model --include '*.json' '*.safetensors' 'merges.txt'
$expected = 'dd924a11b4c220f385b51ffa522daea7c9f3d850e31b162bb5661df483c6d3ee'
if ((Get-FileHash -Algorithm SHA256 (Join-Path $model 'model.safetensors')).Hash -ne $expected) {
    throw 'Base model weight hash mismatch'
}
$env:REQUIREMENT_MODEL_DIR = $model
```

<a name="load-the-released-astra-adapter-on-another-machine"></a>
### Load the released Astra adapter on another machine

For existing results, open the formal run report and evaluation answers. To try the released weights at a new location, verify the hash against the original report and pass explicit local model and adapter paths to the backend. These commands run one independent inference and preserve the original report and evaluation files. The first JSON result gives `adapter_path` and the number of `adapter_reload` tensors verified. The second gives the sample answer. [Original run report](outputs/20261202-200009-889082/finetuning/run-report.json) · [Local backend](finetuning/local_model_backend.py)

```powershell
$formal = 'outputs/20261202-200009-889082/finetuning'
$adapter = Join-Path $formal 'astra-converted-adapter'
$report = Get-Content -Encoding UTF8 -Raw (Join-Path $formal 'run-report.json') | ConvertFrom-Json
$actual = (Get-FileHash -Algorithm SHA256 (Join-Path $adapter 'adapter_model.safetensors')).Hash
if ($actual -ne $report.training.astra.adapter_sha256) { throw 'Astra weight hash mismatch' }
'{"messages":[{"role":"user","content":"Summarize the role of a billing subscription."}],"max_new_tokens":32}' |
    .\.train-venv\Scripts\python.exe -B finetuning/local_model_backend.py $env:REQUIREMENT_MODEL_DIR $adapter
```

Run the Python regression suite with `.\.flow-venv\Scripts\python.exe -B -m unittest discover -s tests -v`.

See [Data Format](docs/dataset-format.en.md) for fields and evidence validation rules.
