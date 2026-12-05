# Local Repository Q&A Dataset Pipeline

**English** · [简体中文](README.zh-CN.md) · [हिन्दी](README.hi.md)

## Start here

This submission for **2025 Interview Homework D** turns a local Java Git repository into source-backed business Q&A and design examples. It also accepts a new design requirement. The Kill Bill dataset contains 110 business questions and 50 design questions, with one English, one Simplified Chinese and one Hindi record per question (480 records).

Open the formal delivery and the two examples below. To run the pipeline yourself, follow the Windows PowerShell steps in order. The automatic pipeline needs neither model weights nor an API key.

[Formal delivery](#formal-delivery) · [Two core scenarios](#core-scenarios) · [Run it yourself](#first-run-setup) · [System design and Schema](docs/dataset-format.en.md)

<a name="formal-delivery"></a>
## Formal delivery

| Material | Where to look | Why it is included |
|---|---|---|
| [Formal release](outputs/killbill-formal-release) | [Business JSONL](outputs/killbill-formal-release/business-qa.jsonl) · [Design JSONL](outputs/killbill-formal-release/architecture-design.jsonl) · [Generation report](outputs/killbill-formal-release/generation-report.json) · [Git verification](outputs/killbill-formal-release/delivery-verification.json) | The only batch used to train and evaluate the released LoRA and Astra adapters. 579 Git evidence spans. The original split has 384 train and 96 test records with disjoint source groups. |
| [Static revision](outputs/killbill-reviewed-dataset) | [Revision report](outputs/killbill-reviewed-dataset/revision-report.json) · [Full static review](outputs/killbill-reviewed-dataset/revision-full-review.jsonl) · [Design JSONL](outputs/killbill-reviewed-dataset/architecture-design.jsonl) | The item-by-item review resolved 54 issues and rechecked 612 spans. For example, a late distinct child invoice must still count toward its parent, while a replay of the same child must be deduplicated. The proposed Java changes were not implemented. Post-implementation tests executed: 0. |
| [Regeneration reference](outputs/killbill-regeneration-reference) | [Design JSONL](outputs/killbill-regeneration-reference/architecture-design.jsonl) · [Git verification](outputs/killbill-regeneration-reference/delivery-verification.json) · [SHA-256 comparison](outputs/killbill-regeneration-reference/evidence-migration.json) | The current generator reproduced all four reference JSONL hashes on two independent runs. Its 627 Git evidence spans verify directly against the pinned commit. Its optional lookup metadata uses `X-Lookup-Match` for XML and top-level JSON arrays, and `lookupMeta.matchState` for confirmed JSON objects. |
| [Cross-repository check](outputs/spring-petclinic-validation) | [Business JSONL](outputs/spring-petclinic-validation/business-qa.jsonl) · [Design JSONL](outputs/spring-petclinic-validation/architecture-design.jsonl) · [Generation report](outputs/spring-petclinic-validation/generation-report.json) · [Git verification](outputs/spring-petclinic-validation/delivery-verification.json) | At Spring Petclinic commit `6b2ad3e46f086bcafdb102314a605e837f582e1e`, 2 business and 2 design questions demonstrate Spring MVC support. The delivery contains 12 records and 10 verified Git spans. |

[Original train](outputs/killbill-formal-release/dataset/train.jsonl) · [Original test](outputs/killbill-formal-release/dataset/test.jsonl) · [Split manifest](outputs/killbill-formal-release/dataset/split-manifest.json) · [Alpaca train](outputs/killbill-formal-release/dataset/train_alpaca.jsonl) · [Alpaca test](outputs/killbill-formal-release/dataset/test_alpaca.jsonl) · [LLaMA-Factory registry](outputs/killbill-formal-release/dataset/dataset_info.json)

On the same formal test set, Base Qwen2.5-1.5B-Instruct, LoRA and Astra each produced 96 answers. A Codex blind review sampled 12 distinct questions in three languages (36 answers per model, 108 in total). Their means were 2.50, 3.14 and 3.50 out of 6. The review identified missing acceptance criteria in truncated Hindi design answers. These scores apply only to the sample. The Alpaca files are a compatibility export from the unchanged formal split.

[Training and evaluation report](outputs/killbill-formal-release/finetuning/run-report.json) · [Scoring method and results](outputs/killbill-formal-release/finetuning/quality-evaluation.md) · [Blind scores](outputs/killbill-formal-release/finetuning/quality-blind-scores.lock.jsonl) · [Base](outputs/killbill-formal-release/finetuning/base-test-answers.jsonl) · [LoRA](outputs/killbill-formal-release/finetuning/lora-test-answers.jsonl) · [Astra](outputs/killbill-formal-release/finetuning/astra-test-answers.jsonl) · [LoRA adapter](outputs/killbill-formal-release/finetuning/lora-adapter) · [Astra adapter](outputs/killbill-formal-release/finetuning/astra-converted-adapter)

Original revision, training and evaluation reports retain their execution paths as historical records. Use the module commands below for new runs.

## Pipeline overview

```mermaid
flowchart TD
    repo(["Local repository at a pinned Git commit"]) --> trace["Parse Java, find entry points and trace calls<br/>(discover_flows.py)"]
    trace --> mode{"Which workflow?"}
    mode -->|"--auto-pilot"| select["Select questions and design rules<br/>(automatic_question_generation.py)"]
    select --> extract["Read cited lines from the Git commit<br/>(source_evidence.py)"]
    extract --> compose["Compose trilingual Q&A<br/>(compose_automatic_qa.py)"]
    compose --> validateAuto["Validate and write Q&A JSONL<br/>(dataset_validation.py, run_output.py)"]
    validateAuto -->|"Question target met"| split["Split by source group<br/>(split_dataset.py)"]
    split --> datasets(["Training and test JSONL"])
    mode -->|"--requirement-file"| request(["Supplied requirement JSON"])
    request --> locate["Find relevant source and calls<br/>(design_source_search.py)"]
    locate --> evidence["Read cited lines from the Git commit<br/>(source_evidence.py)"]
    evidence --> design["Draft a design with the local model<br/>(design_plan_content.py)"]
    design --> validateReq["Validate and write design JSONL<br/>(dataset_validation.py, run_output.py)"]
    validateReq --> proposal(["Architecture proposal in JSONL"])
    datasets --> audit["Recheck citations against Git on a separate run<br/>(verify_release.py)"]
    proposal --> audit
```

Rounded nodes mark inputs and outputs. Rectangles show steps, and the diamond marks the workflow choice.

<a name="core-scenarios"></a>
## Two core scenarios

<a name="business-qa-example"></a>
### Business Q&A: payment dispatch

In the formal business JSONL, find `repo.qa.509d700084a978c65b0b.en`. Follow `reasoning_trace` and the referenced `evidence` in `PaymentResource.java`. The `AUTHORIZE`, `PURCHASE` and `CREDIT` cases dispatch to their payment API operations. An unsupported transaction type reaches the existing HTTP 412 branch. The response is built after the dispatch.

[Business JSONL](outputs/killbill-formal-release/business-qa.jsonl) · [Source lines](https://github.com/killbill/killbill/blob/5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9/jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java#L745-L764)

<a name="external-requirement-example"></a>
### Architecture design: invoice-item dry run

A real local Qwen run located the invoice-item custom-field handler and shared write helper. The proposal runs the existing field validation before branching. With valid input and `dryRun=true`, it would return HTTP 204 without writing. Omitting the flag would retain the normal write and response. Invalid input would use the existing error path. These are proposed behaviors and acceptance cases. Git checks verify cited code and locations.

[Original request](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/input.json) · [Design with evidence and trace](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/architecture-design.jsonl) · [Structured plan](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/requirement-plan.json) · [Model run report](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/generation-report.json) · [Git verification](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/delivery-verification.json)

## Run it yourself

<a name="first-run-setup"></a>
<a name="pipeline-environment"></a>
### First-run setup

Open **Windows PowerShell** at the root of this project. Have Git and Python 3.14 with the Windows `py` launcher installed. Replace `C:/repos/killbill` with your checkout path, or choose a new location under a writable parent. Network access is needed for cloning, fetching or installing dependencies. Keep this session open so later commands have `$repo`, `$commit`, and `$flow`.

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

### Verify the delivery and generate a sample

The read-only verifier checks the bundled formal release. The next command creates 2 questions and 6 records, 3 per file. Check `business-qa.jsonl`, `architecture-design.jsonl` and `generation-report.json` in the new timestamped folder printed after `Run directory:`.

The quick run can be verified and split again using the printed run path. The Petclinic run uses the same module entry point.

```powershell
$formal = 'outputs/killbill-formal-release'
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir $formal
if ($LASTEXITCODE -ne 0) { throw 'Formal release verification failed' }
& $flow -B -m data_pipeline.generate_dataset --repo $repo --commit $commit --auto-pilot 1 1
if ($LASTEXITCODE -ne 0) { throw 'Quick generation failed' }
$sampleRun = Read-Host 'Paste the new sample path from Run directory:'
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir $sampleRun
& $flow -B -m data_pipeline.split_dataset --run-dir $sampleRun
```

<a name="regenerate-the-full-kill-bill-dataset"></a>
### Regenerate the full Kill Bill dataset

Complete the setup above in this PowerShell session. The full run yields 160 questions and 480 records. Paste the newly printed run path for verification and compare its four JSONL files to the bundled reference. Expect 627 Git spans, 384 training records, 96 test records and four `Match = True` values. The generation report summarizes the discovered modules, entry types and rules.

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

### Question bank and Alpaca export

Use the variables from setup and verification above. The subscription question should hit the bundled bank (`question_route=corpus_hit`) in the new `generation-report.json`. The export command validates the existing split and rewrites only the three Alpaca files. The export keeps row order and puts the question in `instruction`, serialized source evidence in `input` and the complete structured answer in `output`. Each language contributes 128 training and 32 test records. In LLaMA-Factory, set `dataset_dir` to the formal `dataset/` directory, then select `killbill_train` and `killbill_test` for training and evaluation. See the format references.

[Qwen](https://qwen15.readthedocs.io/en/stable/training/llama_factory.html) · [LLaMA-Factory](https://github.com/hiyouga/LlamaFactory/blob/main/data/README.md)

The export was validated record by record as JSONL and against its registry. LLaMA-Factory was unavailable in the local environment, so framework preprocessing was not exercised.

[Recorded question-bank hit](outputs/killbill-formal-release/examples/uncancel-question/question-answer.jsonl) · [Git verification](outputs/killbill-formal-release/examples/uncancel-question/delivery-verification.json)

```powershell
& $flow -B -m data_pipeline.generate_dataset --repo $repo --commit $commit --question-file docs/questions/uncancel-paraphrase.json
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir (Join-Path $formal 'examples/uncancel-question')
& $flow -B -m data_pipeline.split_dataset --run-dir $formal --export-alpaca-only
```

### Check the other reference batches

Use the same PowerShell setup. Choose a local Petclinic path with the exact `https://github.com/spring-projects/spring-petclinic.git` origin. The verification commands check the static revision and the bundled cross-repository sample. The three Kill Bill releases share one call graph. The verifier reads the cited lines directly from the pinned Git commit. Keep the four release directories together under `outputs/`.

The last command regenerates the Petclinic sample.

```powershell
$revision = 'outputs/killbill-reviewed-dataset'
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir $revision

$petclinic = 'C:/repos/spring-petclinic'
$petclinicCommit = '6b2ad3e46f086bcafdb102314a605e837f582e1e'
if (-not (Test-Path -LiteralPath $petclinic)) {
    git clone --no-checkout https://github.com/spring-projects/spring-petclinic.git $petclinic
    if ($LASTEXITCODE -ne 0) { throw 'Spring Petclinic clone failed' }
}
git -C $petclinic cat-file -e "$petclinicCommit^{commit}" 2>$null
if ($LASTEXITCODE -ne 0) {
    git -C $petclinic fetch origin
    if ($LASTEXITCODE -ne 0) { throw 'Spring Petclinic fetch failed' }
}
& $flow -B -m data_pipeline.verify_release --repo $petclinic --run-dir outputs/spring-petclinic-validation
& $flow -B -m data_pipeline.generate_dataset --repo $petclinic --commit $petclinicCommit --auto-pilot 2 2
```

To reproduce the static revision itself, use the cases file. This writes a new timestamped batch.

```powershell
& $flow -B -m data_pipeline.revise_dataset --repo $repo --run-dir $formal --review-cases docs/data-quality-revision-cases.json
```

<a name="local-model-and-adapter-setup"></a>
### Optional: local model and adapters

If you only want to inspect results or run the rule-based pipeline, you can stop here. For a new external requirement or the adapter demo, also install Python 3.12 and use a compatible PyTorch environment. The commands below reproduce the Windows CUDA 12.8 environment. Inference can use CPU with a compatible PyTorch build. Astra training requires a BF16-capable CUDA GPU. Set `$model` to your existing pinned checkpoint if already downloaded.

```powershell
py -3.12 -m venv .train-venv
$train = '.\.train-venv\Scripts\python.exe'
& $train -m pip install torch==2.9.1+cu128 --index-url https://download.pytorch.org/whl/cu128
& $train -m pip install -r requirements-train.txt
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

Run the `dryRun` example after both environment setups. Open `architecture-design.jsonl` and `generation-report.json` in the new run directory. The second block checks the released Astra weight hash, then generates one sample with explicit local paths and no training. The supplied adapter can be matched after the batch folder rename on the original model path. If the base model path differs from the one recorded during training, use this explicit-path demo. A question-bank miss in the CLI can start training when a matching adapter is unavailable.

Verify the published requirement example using the same Git checkout.

```powershell
$inputFile = Join-Path $formal 'examples/invoice-item-field-dry-run/input.json'
& $flow -B -m data_pipeline.generate_dataset --repo $repo --commit $commit --requirement-file $inputFile
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir (Join-Path $formal 'examples/invoice-item-field-dry-run')
```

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

To reproduce the original LoRA and Astra training later, use the original JSONL and the retained calibration sample list in the smoke report. Write to a new directory so the released weights and evaluation stay intact.

```powershell
$trainingRun = Join-Path 'outputs' ('training-' + (Get-Date -Format 'yyyyMMdd-HHmmss-ffffff'))
& $train -B finetuning/train_and_evaluate.py --model-dir $model --dataset-dir (Join-Path $formal 'dataset') --smoke-report (Join-Path $formal 'finetuning-smoke/smoke-report.json') --output-dir $trainingRun
```

For the optional Tkinter app, follow the desktop instructions. Its question-bank lookup is local. The first model download was simulated, and inference with an existing adapter and retry after training were tested on Windows. The release contains Python source. [Desktop instructions](docs/windows-desktop.md)
