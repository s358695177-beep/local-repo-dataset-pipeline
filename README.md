# Local Repository Q&A Dataset Pipeline

**English** · [简体中文](README.zh-CN.md) · [हिन्दी](README.hi.md)

<a name="start-here"></a>
This project turns a local Java Git repository into source-backed business Q&A and architecture design records. It also drafts a design for a supplied requirement. The **2025 Interview Homework D** delivery uses Kill Bill and contains 160 questions in English, Simplified Chinese and Hindi, with one record per language for each question.

[Supported scenarios](#core-scenarios) · [Delivery files](#formal-delivery) · [Quick start](#first-run-setup)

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

## 3. Core design principles

1. **Use the call graph to locate relevant code.** Parse complete Java files with Tree-sitter. Find entry points, follow resolvable calls and retain unresolved boundaries so the evidence has a clear scope.
2. **Check citations against the pinned Git commit.** Read the original lines by repository-relative path and inclusive line range. Validate record structure and references, then compare the cited excerpts against Git in a separate run.
3. **Split by source group.** Use `group_id` to keep questions backed by the same operation and evidence and all their language versions together in either training or test data.

<a name="pipeline-overview"></a>
## 4. End-to-end workflow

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

## 5. Documentation guide

| Document | What it covers |
| --- | --- |
| [System design and data format](docs/dataset-format.en.md) | Pipeline internals, record fields, business reasoning, design decisions and coverage. |
| [JSON Schema](schemas/record.schema.json) | Machine-readable validation rules for both kinds of record. |
| [Windows desktop guide](docs/windows-desktop.md) | Tkinter launch, workspaces, local question lookup and optional model setup. |

## 6. Pipeline steps

- **Automatic batches.** Generate using rules (3-1), validate (4-1), and write results (1-2). Split the data (4-2) once the question targets are met.
- **Design from a requirement.** Locate the relevant source (2-4), then generate the design (3-5, 3-6).
- **Question-bank lookup.** Search the current repository and commit (3-7). Return a verified hit immediately, before building the call graph (2-2). On a miss, prepare a matching Astra adapter (5-4), then analyze the source (2) and run local inference (3-8).

<table>
  <thead>
    <tr>
      <th width="245" scope="col">Step ID</th>
      <th scope="col">Python package or file</th>
      <th scope="col">Purpose</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>1 Entry point and task dispatch</strong></td>
      <td><code>src/data_pipeline/</code></td>
      <td>Accept inputs and dispatch the requested workflow. Manage run directories and output files.</td>
    </tr>
    <tr>
      <td>1-1</td>
      <td><code>src/data_pipeline/generate_dataset.py</code></td>
      <td>Read the input and dispatch the selected workflow.</td>
    </tr>
    <tr>
      <td>1-2</td>
      <td><code>src/data_pipeline/run_output.py</code></td>
      <td>Create timestamped run directories, handle output paths, and write records and generation reports.</td>
    </tr>
    <tr>
      <td><strong>2 Repository analysis</strong></td>
      <td><code>src/source_analysis/</code></td>
      <td>Read the pinned commit, build the Java call graph, and locate source evidence.</td>
    </tr>
    <tr>
      <td>2-1</td>
      <td><code>src/source_analysis/git_source.py</code></td>
      <td>Identify the repository and read the bytes of files stored in Git.</td>
    </tr>
    <tr>
      <td>2-2</td>
      <td><code>src/source_analysis/discover_flows.py</code></td>
      <td>Parse Java, index classes and methods, resolve calls, and trace reachable code from business entry points.</td>
    </tr>
    <tr>
      <td>2-3</td>
      <td><code>src/source_analysis/source_evidence.py</code></td>
      <td>Extract source by file and line range from the pinned commit and verify quoted excerpts against Git.</td>
    </tr>
    <tr>
      <td>2-4</td>
      <td><code>src/source_analysis/design_source_search.py</code></td>
      <td>Rank relevant entry points and follow their calls to locate implementation evidence for a requirement or question.</td>
    </tr>
    <tr>
      <td><strong>3 Q&amp;A and design generation</strong></td>
      <td><code>src/qa_generation/</code><br><code>src/model_runtime/</code><br><code>finetuning/</code></td>
      <td>Use rules for batch generation, compose designs from requirements, answer questions from the bank, and use local inference where needed.</td>
    </tr>
    <tr>
      <td>3-1</td>
      <td><code>src/qa_generation/automatic_question_generation.py</code></td>
      <td>Select business flows and design cases from the call graph, deduplicate them, and build records using rules. Automatic batches do not call the local model.</td>
    </tr>
    <tr>
      <td>3-2</td>
      <td><code>src/qa_generation/lookup_response.py</code></td>
      <td>Inspect Java lookup responses for status, media type and body shape to support design rules for optional metadata.</td>
    </tr>
    <tr>
      <td>3-3</td>
      <td><code>src/qa_generation/design_rules.py</code></td>
      <td>Infer design approaches and their scope from the operations and conditions found in source workflows.</td>
    </tr>
    <tr>
      <td>3-4</td>
      <td><code>src/qa_generation/compose_automatic_qa.py</code></td>
      <td>Compose business answers and design proposals in three languages from the same source-backed facts, rules and evidence.</td>
    </tr>
    <tr>
      <td>3-5</td>
      <td><code>src/qa_generation/requirement_design.py</code></td>
      <td>Read the requirement, call 2-4 to locate relevant source, then hand the evidence to 3-6 to build the design. Model calls go through 3-8 to 3-9.</td>
    </tr>
    <tr>
      <td>3-6</td>
      <td><code>src/qa_generation/design_plan_content.py</code></td>
      <td>Generate and validate a shared design plan, then render it in the requested languages with source references.</td>
    </tr>
    <tr>
      <td>3-7</td>
      <td><code>src/qa_generation/question_answer.py</code></td>
      <td>Search the question bank for the current repository and Git commit, and verify the matching answer’s source evidence. On a hit, 1-1 returns the existing answer and skips call-graph construction (2-2). On a miss, 1-1 prepares the adapter via 5-4 and completes source analysis (2) before this step generates an answer via 3-8.</td>
    </tr>
    <tr>
      <td>3-8</td>
      <td><code>src/model_runtime/local_model_client.py</code></td>
      <td>Start 3-9 as a local subprocess and exchange model requests and responses as JSON lines.</td>
    </tr>
    <tr>
      <td>3-9</td>
      <td><code>finetuning/local_model_backend.py</code></td>
      <td>Load the local base model and any supplied Astra adapter, run inference, and return generated text.</td>
    </tr>
    <tr>
      <td><strong>4 Dataset delivery</strong></td>
      <td><code>src/data_pipeline/</code></td>
      <td>Validate, split, export, recheck and revise datasets. Reuse 1-2 to write run artifacts.</td>
    </tr>
    <tr>
      <td>4-1</td>
      <td><code>src/data_pipeline/dataset_validation.py</code></td>
      <td>Check record schemas, source citation references, and consistency across language versions.</td>
    </tr>
    <tr>
      <td>4-2</td>
      <td><code>src/data_pipeline/split_dataset.py</code></td>
      <td>Keep each source group in one partition. Write train and test JSONL, a split manifest and Alpaca exports.</td>
    </tr>
    <tr>
      <td>4-3</td>
      <td><code>src/data_pipeline/release_layout.py</code></td>
      <td>Resolve historical batch IDs and shared artifacts after a release moves folders.</td>
    </tr>
    <tr>
      <td>4-4</td>
      <td><code>src/data_pipeline/verify_release.py</code></td>
      <td>Provide an independent entry point to recheck records and evidence against the pinned source, and validate a split when present.</td>
    </tr>
    <tr>
      <td>4-5</td>
      <td><code>src/data_pipeline/revise_dataset.py</code></td>
      <td>Provide a separate entry point to apply reviewed corrections, recheck the data, and write a new batch.</td>
    </tr>
    <tr>
      <td><strong>5 Optional fine-tuning<br>and evaluation</strong></td>
      <td><code>finetuning/</code><br><code>src/model_runtime/</code></td>
      <td>Train and evaluate model adapters and prepare a matching Astra adapter for local Q&amp;A.</td>
    </tr>
    <tr>
      <td>5-1</td>
      <td><code>finetuning/train_and_evaluate.py</code></td>
      <td>Fine-tune Qwen with LoRA and Astra and coordinate evaluation of the base model and both adapters.</td>
    </tr>
    <tr>
      <td>5-2</td>
      <td><code>finetuning/smoke_test.py</code></td>
      <td>Run a small CUDA training and reload check. Supply shared helpers for data encoding, Astra calibration and adapter export.</td>
    </tr>
    <tr>
      <td>5-3</td>
      <td><code>finetuning/evaluation.py</code></td>
      <td>Generate answers on the test set, run deterministic checks, and export materials for human review.</td>
    </tr>
    <tr>
      <td>5-4</td>
      <td><code>src/model_runtime/astra_adapter_manager.py</code></td>
      <td>Verify the training batch and adapter compatibility. Reuse a matching adapter or call 5-5 if training is needed and the prerequisites are met.</td>
    </tr>
    <tr>
      <td>5-5</td>
      <td><code>finetuning/train_question_astra.py</code></td>
      <td>Train Astra on the matched data for offline Q&amp;A, export the adapter and verify that it reloads.</td>
    </tr>
  </tbody>
</table>

### Supporting tests

| Related&nbsp;step | Python file | Coverage |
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

<table>
  <thead>
    <tr>
      <th width="345" scope="col">Artifact</th>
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
      <td>At commit <code>6b2ad3e46f086bcafdb102314a605e837f582e1e</code>, the Spring MVC check produced 2 business and 2 design questions, 12 records and 10 verified Git evidence spans.</td>
    </tr>
  </tbody>
</table>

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
