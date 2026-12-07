# Local Repository Q&A Dataset Pipeline

**English** · [简体中文](README.zh-CN.md) · [हिन्दी](README.hi.md)

<a name="start-here"></a>
This project turns a local Java Git repository into source-backed business Q&A and architecture design records. It also drafts a design for a supplied requirement. The **2025 Interview Homework D** delivery uses Kill Bill and contains 160 questions in English, Simplified Chinese and Hindi, with one record per language for each question.

[Supported scenarios](#core-scenarios) · [Quick start](#quick-start) · [Delivery files](#formal-delivery) · [Detailed usage](#detailed-usage) · [Fine-tuning and evaluation](#local-model-and-adapter-setup)

## 1. Target repository

[Kill Bill](https://github.com/killbill/killbill) is an open-source Java billing and payments platform. The analysis covers business entry points and traceable Java calls, including payments, invoices, accounts, subscriptions, bundles and product catalog operations. The source is read from the [pinned commit](https://github.com/killbill/killbill/tree/5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9) `5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9` without modifying the checkout.

<a name="core-scenarios"></a>
<a name="two-core-scenarios"></a>
## 2. Supported scenarios (aligned with the assignment)

### Scenario 1: Generate business Q&A from a code repository

**Generation basis**

- Identify business processes and rules in a local code repository.
- Use them to generate questions and answers about existing behavior.

**What the output includes**

- Original code excerpts from the specified Git commit, with file paths and line numbers.
- A structured trace showing which code and business rules support the answer.

---

### Scenario 2: Design an architecture for a supplied requirement

**Generation basis**

- Start with a new requirement supplied by the user and find relevant source code.
- Design within the repository’s existing architectural layers, business rules and execution flows.

**What the output includes**

- A design proposal with relevant code excerpts.
- A structured design trace explaining how the existing implementation informs decisions, plus verifiable acceptance criteria.

<a name="run-it-yourself"></a>
<a name="8-how-to-run"></a>
<a name="quick-start"></a>
<a name="first-run-setup"></a>
## 3. Quick start

Open **Windows PowerShell** at this project’s root. Install Git and Python 3.14 with the Windows `py` launcher. Replace `C:/repos/killbill` with your local Kill Bill path or a new path under an existing writable directory. Cloning, fetching and installing dependencies need network access. Run [the PowerShell script](scripts/run.ps1) in the order below.

<a name="prepare-the-environment"></a>
### Environment setup and quick checks

**Set up the pipeline.** Check or fetch the pinned Kill Bill commit from the expected `origin`, create or reuse `.flow-venv`, and install `requirements-flow.txt`.

```powershell
.\scripts\run.ps1 setup -Repo 'C:/repos/killbill'
```

<a name="verify-the-delivery-and-generate-a-sample"></a>
<a name="verify-the-formal-delivery"></a>

**Verify the formal release.** The read-only check should find 160 questions, 480 records and 579 Git evidence spans, with no source group shared between train and test.

```powershell
.\scripts\run.ps1 verify -Repo 'C:/repos/killbill'
```

<a name="generate-a-minimal-sample"></a>

**Generate a minimal sample.** Expect one business question and one design question, each in three languages, for six records. In the timestamped folder printed after `Run directory:`, open `business-qa.jsonl`, `architecture-design.jsonl` and `generation-report.json`.

```powershell
.\scripts\run.ps1 sample -Repo 'C:/repos/killbill'
```

By default, the tool creates a new timestamped directory under `outputs/`.

<a name="pipeline-environment"></a>
### Use your own Java Git repository

Install Git and Python 3.14 with the Windows `py` launcher. From the project root in Windows PowerShell, prepare `.flow-venv` and install the dependencies in `requirements-flow.txt`. `setup -Repo` is specific to the pinned Kill Bill repository. For another local Java Git repository, use the Python CLI below. Set `$repo` to its local path. Replace `HEAD` with a Git commit available in that repository to reproduce a specific version.

```powershell
$flow = '.\.flow-venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $flow)) { py -3.14 -m venv .flow-venv }
& $flow -m pip install -r requirements-flow.txt
$env:PYTHONPATH = Join-Path (Get-Location) 'src'
$repo = 'C:/repos/my-java-project'
$commit = 'HEAD'
& $flow -B -m data_pipeline.generate_dataset --repo $repo --commit $commit --auto-pilot 1 1
```

`--auto-pilot 1 1` requests one business question and one design question, each in three languages. Open `business-qa.jsonl`, `architecture-design.jsonl` and `generation-report.json` in the timestamped directory under `outputs/` shown after `Run directory:`. The source checkout is read-only.

The workflow identifies JAX-RS and Spring MVC routes and event handlers in Java. Some calls remain unresolved in static analysis, and a repository may have too few eligible candidates. The split needs at least two source groups. With the pinned Spring Petclinic commit, `1 1` writes six records in one group and reports a split error. `2 2` gives that checkout enough groups to complete the run.

<a name="3-core-design-principles"></a>
## 4. Core design principles

1. **Use the call graph to locate relevant code.** Parse complete Java files with Tree-sitter. Find entry points, follow resolvable calls and retain unresolved boundaries so the evidence has a clear scope.
2. **Check citations against the pinned Git commit.** Read the original lines by repository-relative path and inclusive line range. Validate record structure and references, then compare the cited excerpts against Git in a separate run.
3. **Split by source group.** Use `group_id` to keep questions backed by the same operation and evidence and all their language versions together in either training or test data.

<a name="pipeline-overview"></a>
<a name="4-end-to-end-workflow"></a>
## 5. End-to-end workflow

```
Read local Java at the specified Git commit
↓
Parse Java and index classes, methods and call sites
↓
Resolve call targets and build the call graph
↓
Trace business entry points and cite the pinned source
↓
Use flows and evidence for business and design Q&A
↓
Check 3 languages and citations. Save raw Q&A/report
↓
Split by source group. Export train/test and Alpaca
↓
(Optional) Fine-tune. Generate and score test answers
```

<a name="5-documentation-guide"></a>
## 6. Documentation guide

| Document | What it covers |
| --- | --- |
| [System design and data format](docs/dataset-format.en.md) | Pipeline internals, record fields, business reasoning, design decisions and coverage. |
| [JSON Schema](schemas/record.schema.json) | Machine-readable validation rules for both kinds of record. |
| [Windows desktop guide](docs/windows-desktop.md) | Tkinter launch, workspaces, local question lookup and optional model setup. |

<a name="6-pipeline-steps"></a>
## 7. Pipeline steps

The call graph locates the relevant Java code. The generator uses that evidence to compose business and design Q&A and validate the three language versions. The splitter keeps records with the same `group_id` on one side of the train/test split. The release verifier compares the citations with the pinned Git commit.

[Implementation steps and test mapping](docs/dataset-format.en.md#implementation-and-test-map)

<a name="supporting-tests"></a>
<a name="regression-tests"></a>
The regression suite covers CLI entry points, call resolution, record and evidence validation, three-language content, grouped splitting, Alpaca export and desktop workflows. Run it from the project root in Windows PowerShell after setting up [the pipeline environment](#pipeline-environment).

```powershell
$flow = '.\.flow-venv\Scripts\python.exe'
$env:PYTHONPATH = Join-Path (Get-Location) 'src'
& $flow -B -m unittest discover -s tests -v
```

<a name="formal-delivery"></a>
<a name="7-delivery-artifacts"></a>
## 8. Delivery artifacts

<table>
  <thead>
    <tr>
      <th scope="col">Artifact</th>
      <th scope="col">Path</th>
      <th scope="col">Purpose</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td nowrap><a href="outputs/killbill-formal-release">Formal release</a></td>
      <td nowrap><a href="outputs/killbill-formal-release/business-qa.jsonl">Business JSONL</a><br><a href="outputs/killbill-formal-release/architecture-design.jsonl">Design JSONL</a><br><a href="outputs/killbill-formal-release/generation-report.json">Generation report</a><br><a href="outputs/killbill-formal-release/delivery-verification.json">Git verification</a></td>
      <td>Training and evaluation batch. 110 business questions and 50 design questions produce 480 records. Git verification checked 579 source excerpts.</td>
    </tr>
    <tr>
      <td nowrap>Formal train/test split</td>
      <td nowrap><a href="outputs/killbill-formal-release/dataset/train.jsonl">Original train</a><br><a href="outputs/killbill-formal-release/dataset/test.jsonl">Original test</a><br><a href="outputs/killbill-formal-release/dataset/split-manifest.json">Split manifest</a></td>
      <td>384 train and 96 test records. Source groups are disjoint.</td>
    </tr>
    <tr>
      <td nowrap>Alpaca compatibility export</td>
      <td nowrap><a href="outputs/killbill-formal-release/dataset/train_alpaca.jsonl">Alpaca train</a><br><a href="outputs/killbill-formal-release/dataset/test_alpaca.jsonl">Alpaca test</a><br><a href="outputs/killbill-formal-release/dataset/dataset_info.json">LLaMA-Factory registry</a></td>
      <td>Compatibility files derived from the original split. Formal training used the original JSONL.</td>
    </tr>
    <tr>
      <td nowrap><a href="outputs/killbill-reviewed-dataset">Item-by-item static revision</a></td>
      <td nowrap><a href="outputs/killbill-reviewed-dataset/revision-report.json">Revision report</a><br><a href="outputs/killbill-reviewed-dataset/revision-full-review.jsonl">Full static review</a><br><a href="outputs/killbill-reviewed-dataset/business-qa.jsonl">Business JSONL</a><br><a href="outputs/killbill-reviewed-dataset/architecture-design.jsonl">Design JSONL</a><br><a href="outputs/killbill-reviewed-dataset/generation-report.json">Generation report</a><br><a href="outputs/killbill-reviewed-dataset/delivery-verification.json">Git verification</a></td>
      <td>Issues in 54 targeted questions were resolved, and 612 Git evidence spans were verified. Tests run after implementing the proposed changes: 0.</td>
    </tr>
    <tr>
      <td nowrap><a href="outputs/killbill-regeneration-reference">Full regeneration reference</a></td>
      <td nowrap><a href="outputs/killbill-regeneration-reference/evidence-migration.json">Hash comparison</a><br><a href="outputs/killbill-regeneration-reference/business-qa.jsonl">Business JSONL</a><br><a href="outputs/killbill-regeneration-reference/architecture-design.jsonl">Design JSONL</a><br><a href="outputs/killbill-regeneration-reference/generation-report.json">Generation report</a><br><a href="outputs/killbill-regeneration-reference/delivery-verification.json">Git verification</a></td>
      <td>627 Git evidence spans. Two recorded runs matched all four JSONL SHA-256 hashes.</td>
    </tr>
    <tr>
      <td nowrap><a href="outputs/spring-petclinic-validation">Spring Petclinic cross-repository check</a></td>
      <td nowrap><a href="outputs/spring-petclinic-validation/business-qa.jsonl">Business JSONL</a><br><a href="outputs/spring-petclinic-validation/architecture-design.jsonl">Design JSONL</a><br><a href="outputs/spring-petclinic-validation/generation-report.json">Generation report</a><br><a href="outputs/spring-petclinic-validation/delivery-verification.json">Git verification</a></td>
      <td>At commit <a href="https://github.com/spring-projects/spring-petclinic/commit/6b2ad3e46f086bcafdb102314a605e837f582e1e"><code>6b2ad3e</code></a>, the Spring MVC check produced 2 business and 2 design questions, 12 records and 10 verified Git evidence spans.</td>
    </tr>
  </tbody>
</table>

[Upstream source licenses and provenance](docs/third-party/README.md) for the code excerpts cited in these outputs.

<a name="detailed-usage"></a>
## 9. Detailed usage

Run [the Kill Bill setup](#first-run-setup) first and use Windows PowerShell at the project root. Replace the example repository paths with yours. Each task sets its own interpreter and `PYTHONPATH`. For `petclinic`, you can also give a new path under a writable parent directory.

### Full regeneration, question lookup and export

<a name="regenerate-the-full-kill-bill-dataset"></a>

**Regenerate the full Kill Bill dataset.** Run the regression tests, verify the bundled reference, generate 110 business and 50 design questions, then verify the new folder and compare the four JSONL SHA-256 hashes automatically. Expect 627 evidence spans, 384 train and 96 test records, and four `Match = True` results.

```powershell
.\scripts\run.ps1 regenerate -Repo 'C:/repos/killbill'
```

<a name="question-bank-and-alpaca-export"></a>

**Try a question-bank lookup.** Ask how to undo a subscription cancellation, check `question_route = corpus_hit` in the new `generation-report.json`, and verify the bundled example. [Recorded answer](outputs/killbill-formal-release/examples/uncancel-question/question-answer.jsonl) · [Git verification](outputs/killbill-formal-release/examples/uncancel-question/delivery-verification.json)

```powershell
.\scripts\run.ps1 ask-demo -Repo 'C:/repos/killbill'
```

**Export Alpaca files.** Validate the existing split and refresh the two Alpaca JSONL files and `dataset_info.json` for the formal batch. To export a different batch, add `-RunDir` with its path.

```powershell
.\scripts\run.ps1 export-alpaca
```

The export preserves the original split and row order. The question, serialized source evidence and serialized structured answer become `instruction`, `input` and `output`. In LLaMA-Factory, set `dataset_dir` to the formal `dataset/` directory and select `killbill_train` and `killbill_test`. Each language has 128 train and 32 test records. The JSONL rows and registry were validated locally. LLaMA-Factory preprocessing remains untested. [Qwen format](https://qwen15.readthedocs.io/en/stable/training/llama_factory.html) · [LLaMA-Factory format](https://github.com/hiyouga/LlamaFactory/blob/main/data/README.md)

### Review and cross-repository validation

<a name="check-the-other-reference-batches"></a>

**Verify the reviewed revision.** Independently verify the bundled static revision against its pinned Git commit.

```powershell
.\scripts\run.ps1 verify-reviewed -Repo 'C:/repos/killbill'
```

**Recreate the reviewed revision.** Apply `docs/data-quality-revision-cases.json` to the formal release and write a new timestamped revision.

```powershell
.\scripts\run.ps1 revise -Repo 'C:/repos/killbill'
```

**Verify and run the Petclinic sample.** Check or fetch the pinned Spring Petclinic commit from the expected `origin`, verify the bundled 4 questions, 12 records and 10 evidence spans, then generate two business and two design questions in three languages.

```powershell
.\scripts\run.ps1 petclinic -Repo 'C:/repos/spring-petclinic'
```

In **Windows Git Bash**, use [the forwarding script](scripts/run.sh) from the same project root. Use the same task names and arguments for the other operations.

```bash
bash scripts/run.sh verify -Repo 'C:/repos/killbill'
```

<a name="local-model-and-adapter-setup"></a>
<a name="optional-local-model-and-adapters"></a>
<a name="9-optional-fine-tuning-and-evaluation"></a>
## 10. Optional fine-tuning and evaluation

The formal split was used for local **Qwen2.5-1.5B-Instruct** fine-tuning with LoRA and Astra. The base model and both adapters produced 96 answers each on the full test set. A Codex blind review sampled 12 distinct questions (6 business, 6 design) in all three languages, for 36 answers per model and 108 in total. On this sample, the means for Base, LoRA and Astra were 2.50, 3.14 and 3.50 out of 6. Some truncated Hindi design answers omitted acceptance conditions.

[Training and evaluation report](outputs/killbill-formal-release/finetuning/run-report.json) · [Blind-review method and results](outputs/killbill-formal-release/finetuning/quality-evaluation.md) · [Blind scores](outputs/killbill-formal-release/finetuning/quality-blind-scores.lock.jsonl) · [Base answers](outputs/killbill-formal-release/finetuning/base-test-answers.jsonl) · [LoRA answers](outputs/killbill-formal-release/finetuning/lora-test-answers.jsonl) · [Astra answers](outputs/killbill-formal-release/finetuning/astra-test-answers.jsonl) · [LoRA adapter](outputs/killbill-formal-release/finetuning/lora-adapter) · [Astra adapter](outputs/killbill-formal-release/finetuning/astra-converted-adapter)

<details>
<summary>Model setup, local design and inference demo, and training</summary>

Run [the pipeline setup](#first-run-setup) once. From the project root in Windows PowerShell, follow the blocks below in order. They set their own variables and can run in a different session from setup. Install Python 3.12 with the Windows `py` launcher for the separate model environment. Installing dependencies or downloading weights requires network access. The commands below use the recorded Windows CUDA 12.8 configuration. Inference can use a compatible CPU PyTorch build. Astra training needs a BF16-capable CUDA GPU. Set `$model` to your existing checkpoint if already downloaded.

```powershell
$formal = 'outputs/killbill-formal-release'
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

Set `$repo` to the Kill Bill path used during setup. Run the bundled `dryRun` input on the local model and open the new design and run report. Paste the new run path to verify its Git citations.

```powershell
$flow = '.\.flow-venv\Scripts\python.exe'
$repo = 'C:/repos/killbill'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'
$env:PYTHONPATH = (Join-Path (Get-Location) 'src')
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

<a name="10-windows-desktop-app"></a>
## 11. Windows desktop app

The desktop app provides a graphical interface for importing repositories, generating example questions and answers, and viewing source evidence. Add a local Git repository or import one from a public GitHub URL. The app pins the current Git commit. For a new project without a question bank, it starts a batch of 2 business questions and 2 architecture design questions, each in Simplified Chinese, English and Hindi.

After selecting a project, choose an example from the question bank and view its answer, cited source excerpts and line numbers. An existing question bank can be searched directly. For questions outside the bank, configure a local model and a matching Astra adapter to generate answers.

[Windows desktop guide](docs/windows-desktop.md)
