# Reviewer Guide and Deliverables

**English** · [简体中文](submission-guide.md) · [हिन्दी](reviewer-guide.hi.md)

<a name="release-batches"></a>
**First-generation XML/JSON verification, `20261203-085409-537854`** · [Response contracts and examples](#xmljson-verification-on-first-generation) · [Architecture design JSONL](../outputs/20261203-085409-537854/architecture-design.jsonl) · [Independent verification report](../outputs/20261203-085409-537854/delivery-verification.json)

**Question-by-question static revision, `20261203-081908-448784`** · [Revision and verification notes](data-quality-revision.en.md) · [Business Q&A JSONL](../outputs/20261203-081908-448784/business-qa.jsonl) · [Architecture design JSONL](../outputs/20261203-081908-448784/architecture-design.jsonl) · [Revision report](../outputs/20261203-081908-448784/revision-report.json)

The existing fine-tuning and evaluation runs used the original batch, `20261202-200009-889082`. The question index, workflow diagrams, and reproduction commands for that batch below refer to the same data.

The formal batch at `outputs/20261202-200009-889082/` uses Kill Bill commit `5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9`. It contains **110 business questions, 50 design questions, and 480 records across three languages**. [Public repository](https://github.com/killbill/killbill) · [Pinned commit](https://github.com/killbill/killbill/commit/5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9) · [Generation report](../outputs/20261202-200009-889082/generation-report.json)

<a name="reproduce-and-verify"></a>
<a name="quick-review"></a>
## Quick review

1. Verify the formal batch with the read-only command below. Then read [Assignment requirements and deliverables](#assignment-requirements-and-deliverables).
2. Read the [business Q&A example](#business-qa-example) and the [design example](#design-example). Use the question IDs to find the original records in all three languages.
3. To rerun the tool, see the [tool overview](#tool-overview). To browse by domain, use the [business workflows in the formal batch](#business-workflows-in-the-formal-batch) and the [complete question index](#complete-question-index).

Open PowerShell at the project root, `dataset-pipeline`. Replace `$repo` with the root of your local Kill Bill Git repository. The verifier identifies the batch using the original `origin` string and commit. The repository must contain the commit above and have `origin` set to `https://github.com/killbill/killbill.git`. [Prepare the pinned source commit and Python environment](../README.md#regenerate-the-full-kill-bill-dataset)

```powershell
$repo = 'C:/repos/killbill'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'
$batch = 'outputs/20261202-200009-889082'
$flow = '.\.flow-venv\Scripts\python.exe'

& $flow -B src/verify_release.py --repo $repo --run-dir $batch
& $flow -B -m unittest discover -s tests -v
```

Verification prints results to the terminal. Expect `triplets=160`, `design_rule_links=50`, `fixed_commit_evidence_spans=579`, and `split_exact_source_lines=true`. The current Python regression suite passes all 65 tests. [Delivered verification report](../outputs/20261202-200009-889082/delivery-verification.json)

To generate new output, reuse the variables above and choose a command below. The first generates two questions and six records. Change `1 1` to `110 50` to generate the full dataset. The second generates a trilingual design for the tag-definition ID response-header requirement and needs a configured local model environment. The third demonstrates a bank hit for a paraphrased uncancel question.

```powershell
& $flow -B src/generate_dataset.py --repo $repo --commit $commit --auto-pilot 1 1
& $flow -B src/generate_dataset.py --repo $repo --commit $commit --requirement-file docs/requirements/tag-definition-name-header.json
& $flow -B src/generate_dataset.py --repo $repo --commit $commit --question-file docs/questions/uncancel-paraphrase.json
```

Open the new `Run directory` printed by the command. For automatic question generation, see both Q&A JSONL files and `generation-report.json`. For a given requirement, start with `requirement-plan.json` and the report's `requirement_match`, then open `architecture-design.jsonl`. For offline Q&A, see `question-answer.jsonl` and the report's `question_route`. Official adapter matching uses absolute paths in the run report, so moving to another machine may trigger training. Reviewers can inspect the included reports and weights for the existing experiments. For large JSONL and binary weights, download the raw files from GitHub and verify by question ID or line number. [Download the base model and prepare the environment](../README.md#local-model-and-adapter-setup) · [Load the released Astra adapter on another machine](../README.md#load-the-released-astra-adapter-on-another-machine)

<a name="xml-and-json-contract-examples"></a>
<a name="xmljson-verification-on-first-generation"></a>
## XML/JSON verification on first generation

Batch `20261203-085409-537854` was generated directly by `--auto-pilot 110 50` at the pinned Kill Bill commit above. It contains 160 questions and 480 records across three languages. Independent verification confirmed 627 Git evidence spans and the source-group split. Use `question_id` to find the following proposals and acceptance checks in the design JSONL. [Design JSONL](../outputs/20261203-085409-537854/architecture-design.jsonl) · [Generated design rules](../outputs/20261203-085409-537854/design-rules.json) · [Generation report](../outputs/20261203-085409-537854/generation-report.json) · [Independent verification report](../outputs/20261203-085409-537854/delivery-verification.json)

| Question and entry point | Source evidence | Expected with `includeLookupMeta=true` |
|---|---|---|
| `repo.qa.3a784ab8c298c94e8491` · `getCatalogXmlOriginal` | `CatalogResource.java` declares `TEXT_XML` on line 145 and returns a streaming body on lines 182–195. | The original XML body and media type stay unchanged. The response header is `X-Lookup-Match: FOUND`. |
| Same question · `getCatalogJson` | In the same file, lines 267–269 declare a JSON array, line 283 constructs the collection, and line 293 returns it. | The original top-level JSON array and media type stay unchanged. The response header is `X-Lookup-Match: FOUND`. |
| `repo.qa.3c072531438af21309df` · `getAccount` | `AccountResource.java` lines 201–205 declare JSON and error responses. Lines 214–215 return `AccountJson`. | The original JSON object fields remain and the body adds `lookupMeta.matchState=FOUND`. The existing 400 and 404 still apply. |

Reuse the PowerShell variables above. The first command prints the new batch directory. The second independently verifies the included first-generation batch. To verify your own run, use the directory printed by the first command in the second command.

```powershell
& $flow -B src/generate_dataset.py --repo $repo --commit $commit --auto-pilot 110 50
& $flow -B src/verify_release.py --repo $repo --run-dir outputs/20261203-085409-537854
```

The first-generation business Q&A and source-group split are also included. Compare English payment dispatch record `repo.qa.509d700084a978c65b0b.en` with the business example below. [First-generation business Q&A JSONL](../outputs/20261203-085409-537854/business-qa.jsonl) · [First-generation split manifest](../outputs/20261203-085409-537854/dataset/split-manifest.json)

<a name="assignment-deliverables"></a>
<a name="assignment-requirements-and-deliverables"></a>
## Assignment requirements and deliverables

| Assignment requirement | Deliverables | What to inspect | How to verify |
|---|---|---|---|
| Task 1. Automatically generate business Q&A, verbatim source, and reasoning | [Business Q&A JSONL](../outputs/20261202-200009-889082/business-qa.jsonl) · [Step-by-step example](#business-qa-example) | `input`, `output.answer`, `facts`, `reasoning_trace`, `evidence` | Use the question ID to find a Chinese record or all three languages, then follow `evidence_ids` from condition to call and conclusion in Git. |
| Task 2. Generate a design and trace from a supplied requirement | [Design JSONL](../outputs/20261202-200009-889082/architecture-design.jsonl) · [Design rules](../outputs/20261202-200009-889082/design-rules.json) · [External requirement JSON](requirements/tag-definition-name-header.json) · [Step-by-step example](#design-example) | `current_facts`, `proposed_changes`, `constraints`, `acceptance_checks`, `design_trace` | Match the rule via `selected[].design_rule_id` in the formal batch report. Run `--requirement-file` above and check the input snapshot, plan JSON, evidence, and trilingual output. |
| System design, schema, and metadata | [System design and data format](dataset-format.en.md) · [JSON Schema](../schemas/record.schema.json) · [Submission checklist](submission-checklist.en.md) | `source.commit_sha`, `group_id`, language-version IDs, relative paths, and line numbers | Run the unit tests and `verify_release.py` to check references and version. |
| Diversity, representativeness, deduplication, and grouping | [Generation report](../outputs/20261202-200009-889082/generation-report.json) · [Split manifest](../outputs/20261202-200009-889082/dataset/split-manifest.json) | `coverage`, `candidate_pool`, `counts.*.rejections`, `splits` | Check selected entry points, candidate rejection reasons, consistent evidence across translations, and nonoverlapping source groups. |
| Public GitHub repository and pinned commit verification | [Pinned Kill Bill commit](https://github.com/killbill/killbill/commit/5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9) · [Delivered verification results](../outputs/20261202-200009-889082/delivery-verification.json) | 579 Git evidence spans, 160 questions, 50 rule mappings, and 105 source groups | Substitute your local repository path, run `src/verify_release.py`, and compare terminal output with the report. |
| Optional support for three languages | [Training set](../outputs/20261202-200009-889082/dataset/train.jsonl) · [Test set](../outputs/20261202-200009-889082/dataset/test.jsonl) | One record per question in each of `zh-CN`, `en`, and `hi`. Training has 128 questions and 384 records. Testing has 32 questions and 96 records. | Group the language versions by `question_id`, check the same evidence and `group_id`, and compare the manifest's language counts. |
| Optional small-model fine-tuning and evaluation | [Run report](../outputs/20261202-200009-889082/finetuning/run-report.json) · [Blind review](reports/quality-evaluation.en.md) · [Sample manifest](../outputs/20261202-200009-889082/finetuning/quality-sample-manifest.json) | Base Qwen2.5-1.5B-Instruct, LoRA, and Astra each generated 96 answers. Quality scores come from a three-language blind review of 12 unique questions, with 36 test records and 108 answers. | Check test ID order in the three answer JSONL files, model and adapter records, locked sample scores, and scores after revealing model identities. |

The formal batch scanned 2,079 files and 4,187 source spans. It found 285 HTTP, 42 event-bus, and 6 notification-queue entry points and tracked 1,174 states. The candidate pool took 31 business branches and 415 call sites and normalized them into 209 workflows. The 160 candidate design rules and the final 50 design questions are counted separately. Business and design cover 20 and 15 components respectively. The final respective counts by entry type are 108/48 HTTP, 2/2 event bus, and 0 notification queue. Candidate selection deduplicates normalized business operations. The release uses `group_id` to keep shared core evidence together across tasks. The training and test sets have 86 and 19 mutually exclusive source groups. [Coverage and deduplication details](../outputs/20261202-200009-889082/generation-report.json) · [Split details](../outputs/20261202-200009-889082/dataset/split-manifest.json)

The cross-repository reproduction used Spring Petclinic at pinned commit `6b2ad3e46f086bcafdb102314a605e837f582e1e`. It identified 17 Spring MVC HTTP entry points and 42 tracked states and generated two call-chain business questions, a lookup projection design, and a retry design. All 12 records across three languages passed verification. [Petclinic report](../outputs/20261203-072710-575956/generation-report.json) · [Business Q&A JSONL](../outputs/20261203-072710-575956/business-qa.jsonl) · [Design JSONL](../outputs/20261203-072710-575956/architecture-design.jsonl) · [Verification report](../outputs/20261203-072710-575956/delivery-verification.json)

All 160 questions in the formal Kill Bill batch received a separate static review. Look up each ID for business conclusions, branches, key meanings across languages, design change points, compatibility, and acceptance gaps. The static review and tests after implementing the proposed designs are tracked separately. [Question-by-question semantic and feasibility review](semantic-review.en.md)

<a name="business-question-example"></a>
<a name="business-qa-example"></a>
## Business Q&A example

**When creating a payment, which operation handles each transaction type?** In the [business Q&A JSONL](../outputs/20261202-200009-889082/business-qa.jsonl), search for `question_id=repo.qa.509d700084a978c65b0b`. The Chinese record ID is `repo.qa.509d700084a978c65b0b.zh-cn`. The [payment dispatch workflow](#f001) shows where evidence ends.

```powershell
$biz = Get-Content -Encoding UTF8 (Join-Path $batch 'business-qa.jsonl') |
    ForEach-Object { $_ | ConvertFrom-Json } |
    Where-Object { $_.question_id -eq 'repo.qa.509d700084a978c65b0b' -and $_.language -eq 'zh-CN' }
$biz | ConvertTo-Json -Depth 16
$biz.evidence[0].code
$repoGit = (Resolve-Path -LiteralPath $repo).Path.Replace('\', '/')
$java = git --no-replace-objects -c "safe.directory=$repoGit" -C $repoGit show "${commit}:$($biz.evidence[0].file_path)"
$java | Select-Object -Skip 744 -First 20
```

| Trigger | Call and observable result | Source location |
|---|---|---|
| `AUTHORIZE` | `paymentApi.createAuthorizationWithPaymentControl` supplies the authorization result to `result`. The response is then assembled. | `PaymentResource.java` lines 746–750 and 764 |
| `PURCHASE` | `paymentApi.createPurchaseWithPaymentControl` supplies the purchase result to `result`. The response is then assembled. | Lines 751–755 and 764 |
| `CREDIT` | `paymentApi.createCreditWithPaymentControl` supplies the credit result to `result`. The response is then assembled. | Lines 756–760 and 764 |
| Reaches `default` | Returns `Status.PRECONDITION_FAILED` early, which is HTTP 412. | Lines 761–762 |

All four items in `facts` and `reasoning_trace` cite `rule`, which points to lines 745–763 in `evidence`. The trace identifies “this branch” in the historical short answer as `default`. Line 764 is the separately verified response assembly boundary. All three languages retain the same `rule`. Payment API runtime binding and plug-in behavior require separate evidence. [Business Q&A JSONL](../outputs/20261202-200009-889082/business-qa.jsonl)

<a name="design-example"></a>
## Design example

**How can an account lookup optionally return match metadata when it finds an account?** Search the [design JSONL](../outputs/20261202-200009-889082/architecture-design.jsonl) for `question_id=repo.qa.3c072531438af21309df`. The Chinese record is `repo.qa.3c072531438af21309df.zh-cn` and maps to `design.3842832ce6a366b93b25`.

```powershell
$design = Get-Content -Encoding UTF8 (Join-Path $batch 'architecture-design.jsonl') |
    ForEach-Object { $_ | ConvertFrom-Json } |
    Where-Object { $_.question_id -eq 'repo.qa.3c072531438af21309df' -and $_.language -eq 'zh-CN' }
$design | ConvertTo-Json -Depth 16
$rules = Get-Content -Raw -Encoding UTF8 (Join-Path $batch 'design-rules.json') | ConvertFrom-Json
$rules.rules | Where-Object { $_.rule_id -eq 'design.3842832ce6a366b93b25' } | ConvertTo-Json -Depth 16
```

| From input to acceptance | What the record says |
|---|---|
| Requirement `input` | For an existing `accountId`, add `lookupMeta.matchState=FOUND` only when `includeLookupMeta=true`. |
| Source behavior `current_facts` | `AccountResource.java` lines 212–215 call `accountUserApi.getAccountById` and build a 200 response from the account and audit logs. Lines 203–205 declare the existing 404 contract. The external-key variant at lines 379–382 uses `getAccountByKey`. |
| Proposed changes and trade-offs `proposed_changes`, `constraints` | Put optional metadata in the response assembly after a match. Keep existing identity, tenant, and authorization constraints, default representation, and error responses. Add extra information only on opt-in to limit exposure and lookup cost. |
| `design_trace` | The successful response assembly, existing 404, and external-key variant establish where to apply the flag and how to preserve error paths. |
| `acceptance_checks` | Compare an enabled request to a default request on an existing ID. Observe `FOUND` and the original structure respectively. Simulate a dependency failure and compare the existing error status and body. Query a missing ID with the flag enabled and assert the existing not-found error. Repeat the match, dependency failure, and missing cases with the external key for the same object. |

This question used the formal batch's automatic generation path. To try the separate external requirement workflow, run the tag-definition response-header command above or review the included trilingual results. `requirement_match` in `generation-report.json` identifies the chosen entry point and unconfirmed bindings. Use `acceptance_checks` in `architecture-design.jsonl` to check the opt-in, default, and failure expectations. [Tag header input snapshot](../outputs/20261203-070957-253149/requirement-input.json) · [Trilingual plan](../outputs/20261203-070957-253149/architecture-design.jsonl) · [Run report](../outputs/20261203-070957-253149/generation-report.json)

For the same catalog branch, compare Accept-driven and query-parameter-driven triggers. To check source localization, compare the original requests and paraphrases for plug-in fingerprints and plan wrapping, or inspect the report listing ambiguous candidates. [Natural-language and trilingual reproduction evidence](requirement-validation.en.md#reproduction-runs-for-natural-language-and-three-language-coverage) · [Source localization reproduction evidence](requirement-validation.en.md#reproduction-runs-for-locating-external-requirements)

The invoice-item `dryRun` case was also reproduced from a fresh Windows extraction using the local model. Its Git evidence supports a proposed validation-only branch. The Java change and its acceptance tests remain proposals. See the published [input, design trace and run report](requirement-validation.en.md#reproduction-runs-for-locating-external-requirements).

<a name="tool-overview"></a>
## Tool overview

```mermaid
flowchart LR
    R["Review Purpose"] --> A["Batch Question Generation -- auto-pilot"]
    R --> B["Enter new requirements -- requirement-file"]
    R --> C["Ask about existing code -- question-file"]
    R --> D["Verify delivery verify_release.py"]
    A --> S["Q&A JSONL and grouped by"]
    B --> E["Solution JSON and Design JSONL"]
    C --> F["Single Q&A JSONL"]
    D --> G["Fixed commit and partitioning verification"]
    S --> T["Optional Training and Same-Set Evaluation"]
```

Three modes are mutually exclusive selections of `main()` in [generate_dataset.py](../src/generate_dataset.py). Generates a new time directory each time. Read-only verification reads the existing directory. The official batches record the generation results at that time; the function names and organizational structure below are subject to the delivered code.

<a name="automatic-question-generation-flow"></a>
### Automatic question generation flow

```mermaid
flowchart TD
    A["main Parsing Git Commit and Questions"] --> B["scan Build source code index"]
    B --> C["discover Build call graph"]
    C --> D["gather Find branch, invocation point, and candidates"]
    D --> E["Generate design rules and read back"]
    D --> F["Business Rule Topic"]
    E --> H["generate_pilot deduplication and evidence collection"]
    F --> H
    H --> I["build_records Assemble three languages based on common evidence"]
    I --> J["validate_release Check Schema and reference"]
    J --> K["publish Write JSONL and report"]
    K --> L["split_dataset Divided by group_id"]
```

| Files and functions | Input and Output |
|---|---|
| [scan_source.py](../src/scan_source.py) `scan()` · [discover_flows.py](../src/discover_flows.py) `discover()` | Fixed Git commit → `source-scan/source-index.jsonl` → `flow-discovery/flow-discovery.json`, the diagram contains entry points, methods, states, and call locations. |
| [automatic_question_generation.py](../src/automatic_question_generation.py) `gather()`、`workflow_calls()`、`design_rules()`、`read_design_rules()` | Call graph and verified source code → branch and call candidates, dynamic `design-rules.json`; check repository, commits, and locations when reading back rules. Classification is described in [design_rules.py](../src/design_rules.py). |
| [automatic_question_generation.py](../src/automatic_question_generation.py) `generate_pilot()`、`verify_candidate()`、`build_records()` · [compose_automatic_qa.py](../src/compose_automatic_qa.py) | Use `SourceEvidence.extract()` and candidate rules to select evidence; `switch_qa()`, `workflow_qa()`, `design_content()`, `workflow_design()` assemble outputs according to facts and acceptance segments. This path is a deterministic local rule. |
| [dataset_validation.py](../src/dataset_validation.py) `validate_release()` · [generate_dataset.py](../src/generate_dataset.py) `publish()` · [split_dataset.py](../src/split_dataset.py) `split_dataset()` | Validation of multilingual, citation, and design rule mapping for the same question → Two copies JSONL and report → Successfully output all batches by group `train.jsonl`, `test.jsonl`, and `split-manifest.json`. |

<a name="external-requirement-flow"></a>
### External requirement flow

```mermaid
flowchart TD
    A["Requirement JSON  read_requirement"] --> B["Fixed commit scanning, call graph and candidates"]
    B --> C["generate_requirement Start local model"]
    C --> D["find_implementation and top_entries location entry"]
    D -->|"Ambiguity or lack of evidence"| Z["Report Candidates and Gaps"]
    D --> E["follow Find downstream and verify Git Evidence"]
    E --> F["generate_plan Generation Scheme and Acceptance Criteria"]
    F --> G["present_plan Presented according to output_languages"]
    G --> H["Validation and output scheme, rules, design JSONL, report"]
```

`read_requirement()` of [requirement_design.py](../src/requirement_design.py) reads `requirement` and optional `output_languages`. `generate_requirement()` Call `find_implementation()`, [design_source_search.py](../src/design_source_search.py)'s `top_entries()`, `ImplementationEvidence.follow()`, and then call [design_plan_content.py](../src/design_plan_content.py)'s `generate_plan()`, `validate_plan()`, `present_plan()`. The model starts a [local_model_backend.py](../finetuning/local_model_backend.py) subprocess via `LocalDesignModel` in [local_model_client.py](../src/local_model_client.py). Published `current_facts` reference has been verified location, `proposed_changes` and acceptance description proposed behavior. Each requirement is written as an independent solution file.

<a name="offline-qa-flow"></a>
### Offline Q&A flow

```mermaid
flowchart TD
    A["question JSON  read_question"] --> B["matching_batches Using the repository and commit topic library"]
    B --> C{"lookup_question Is it a unique hit?"}
    C -->|"Hit"| D["Verify Git evidence and return the record directly"]
    C -->|"Missed or ambiguous"| E{"resolve_adapter The model and local environment are available"}
    E -->|"Missing model or execution environment"| F["Report missing items, paths, and re-run commands"]
    E -->|"Available"| G{"Existing adapter matching training batch"}
    G -->|"Matching"| H["Retained adapter path"]
    G -->|"Training set with missing adapters but validation passes"| I["train_question_astra.py Augmentation, export, verification reloading"]
    G -->|"Missing Match Training Set"| J["The report lacks train.jsonl or the partitioning list, etc."]
    I --> H
    H --> K["scan, discover, gather followed by answer_miss"]
    K --> L["Business Q&A verification derivation or invocation design process"]
    L --> M["Confirm that the selected adapter and weight tensor have been loaded."]
    M --> O["Output question-answer.jsonl and report"]
    D --> O
```

`lookup_question()` of [question_answer.py](../src/question_answer.py) simultaneously compare repository, commit, language, and normalization issues; upon hit, `SourceEvidence.verify_excerpt()` verify the original text. `answer_miss()` assigned to `answer_business()` or with `adapter` on `generate_requirement()`. [astra_adapter_manager.py](../src/astra_adapter_manager.py)'s `resolve_adapter()` call `verify_training_batch()` and `matching_adapter()`, optionally start [train_question_astra.py](../finetuning/train_question_astra.py) sub-process via `train_adapter()`. Retraining requires CUDA BF16. Report `corpus_hit` when hitting the question bank; report `existing_adapter_generation` and `trained_adapter_generation` for weights or retraining, respectively. Adapter loading tensor check is completed in the model subprocess.

<a name="release-verification-formal-training-and-evaluation"></a>
### Release verification, formal training, and evaluation

```mermaid
flowchart TD
    B["Official batch 20261202-200009-889082"] --> V["verify_release Check Git , JSONL and existing partition"]
    G["Kill Bill Fixed Git Commit"] --> V
    B --> S["split-manifest and 384 / 96 division"]
    S --> T["384 item train standard LoRA / Astra"]
    M["Local Qwen2.5-1.5B-Instruct"] --> T
    T --> A["LoRA and Astra converted adapter"]
    S --> Q["Common 96 item test"]
    M --> E["Formal evaluation, original version, LoRA, Astra"]
    A --> E
    Q --> E
    E --> J["Three per-question answers JSONL and run reports"]
    J --> K["Locking Sampling 12 question × 3 language Blind evaluation and deblind"]
```

`verify()` of [verify_release.py](../src/verify_release.py) reads release files and fixed commits, compares source code, splits hashes, and line-by-line original JSONL. `split_dataset.py --run-dir` Can be independently reconstructed partition, for read-only review use `verify_release.py`. Formal training was completed by [train_and_evaluate.py](../finetuning/train_and_evaluate.py)'s `prepare()`, `train_method()`, and `train_epochs()`, with LoRA and Astra each undergoing 96 optimizer updates. `evaluate_method()` Reload the base model and corresponding weights, invoke [evaluation.py](../finetuning/evaluation.py)'s `generate_test_answers()` and `automatic_checks()`. Read 96 test answers per report for review, no training required. The blind evaluation average scores are the original versions 2.50, LoRA 3.14, Astra 3.50, with a full score of 6; the samples are three-language records of 12 independent questions. [Official Run Report](../outputs/20261202-200009-889082/finetuning/run-report.json) · [Original Answer](../outputs/20261202-200009-889082/finetuning/base-test-answers.jsonl) · [LoRA Answer](../outputs/20261202-200009-889082/finetuning/lora-test-answers.jsonl) · [Astra Answer](../outputs/20261202-200009-889082/finetuning/astra-test-answers.jsonl) · [Sampling Blind Evaluation](reports/quality-evaluation.en.md)

<a name="business-workflows-in-the-formal-batch"></a>
## Business workflows in the formal batch

The number of processes is deduplicated according to `selected[].workflow` of `generation-report.json`.**124 a confirmed selection process**Among them, 110 have business questions, 50 have design questions, 36 have both types of questions. The candidate pool has 209 process. The normalization process accommodates variant entry identifiers while retaining the independent process ID in the report. The diagrams for each section are combined with business steps and the source code call chain. The solid lines in the figure represent entry points, the indicated source code steps, or explicit return paths; the dashed lines represent static parsing, rule variants, or the derivation from current state to design.

Each section is compared to the original record using question ID. The evidence line is the relative path to the repository within a fixed commit, referred to in the figure as the file name and line number. The supplementary positions of the graph have also been read from the same Git commit. When confirmation can only be obtained from the invocation statement, the diagram shows the "evidence boundary" and the invocation graph for this reason. Local variables and response statements only describe the visible static effects; runtime binding, plugins, database side effects, and un-tracked exceptions require separate verification. Design acceptance T1, T2, etc. for the array order corresponding to question `acceptance_checks`.

| Business Domain | Number of selected processes |
|---|---:|
| [Payments and gateways](#payments-and-gateways) | 30 |
| [Accounts and permissions](#accounts-and-permissions) | 18 |
| [Subscriptions and bundles](#subscriptions-and-bundles) | 17 |
| [Catalog and billable usage](#catalog-and-billable-usage) | 13 |
| [Invoice payments and credits](#invoice-payments-and-credits) | 32 |
| [Tags and custom fields](#section-6257a67e6) | 11 |
| [Expiration configuration and plugin information](#section-e5b6fc802) | 3 |

<a name="examples-of-limits-in-the-call-evidence"></a>
### Examples of limits in the call evidence

- The tag single query and given requirement examples share `TagDefinitionResource.getTagDefinition`. `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagDefinitionResource.java` The 123 line calls `tagUserApi.getTagDefinition`. Call graph marker `receiver_source_missing`. `util/src/main/java/org/killbill/billing/util/tag/api/DefaultTagUserApi.java` Line 103 is a source code candidate, lacking actual receiver binding. Response headers can be designed based on the resource layer assembly location, and binding shall be marked as a review item.
- Payment event dispatch is performed via `shouldDispatch(event)`. The code source proof is only invoked under the condition `Janitor.processPaymentEvent`. Which specific implementation `BusDispatcherOptimizer` is used is runtime-bound, and this evidence cannot confirm it.

<a name="payments-and-gateways"></a>
### Payments and gateways

#### F001

**`PaymentResource.createComboPayment`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → PaymentResource.createComboPayment · PaymentResource.java 720"]
    n2{"transactionType · PaymentResource.java 745"}
    n1 --> n2
    n3["createPaymentResponse() · PaymentResource.java 764"]
    n4["paymentApi.createAuthorizationWithPaymentControl() · PaymentResource.java 747–749"]
    n2 -->|"AUTHORIZE"| n4
    n5["Evidence ends at the call site · receiver_source_missing"]
    n4 -.-> n5
    n4 -->|"Assign the result to result and exit switch"| n3
    n6["paymentApi.createPurchaseWithPaymentControl() · PaymentResource.java 752–754"]
    n2 -->|"PURCHASE"| n6
    n7["Evidence ends at the call site · receiver_source_missing"]
    n6 -.-> n7
    n6 -->|"Assign the result to result and exit switch"| n3
    n8["paymentApi.createCreditWithPaymentControl() · PaymentResource.java 757–759"]
    n2 -->|"CREDIT"| n8
    n9["Evidence ends at the call site · receiver_source_missing"]
    n8 -.-> n9
    n8 -->|"Assign the result to result and exit switch"| n3
    n10["HTTP 412 PRECONDITION_FAILED · PaymentResource.java 761–762"]
    n2 -->|"default"| n10
    end
```

- `repo.qa.509d700084a978c65b0b` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` ( rule 745 – 763 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` (entry declaration 720, switch 745, response assembly 764, actual calls 747 – 749, actual call 752 – 754, actual call 757 – 759, default 761 – 762).

#### F002

**`PaymentMethodResource.deletePaymentMethod`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["DELETE request → PaymentMethodResource.deletePaymentMethod · PaymentMethodResource.java 274"]
    n2["First execute extractPluginProperties(pluginPropertiesString) and assign the result to pluginProperties. · PaymentMethodResource.java 282"]
    n1 --> n2
    n3["First execute context.createCallContextNoAccountId(createdBy, reason, comment, request) and assign the result to callC… · PaymentMethodResource.java 283"]
    n2 --> n3
    n4["First execute accountUserApi.getAccountById(paymentMethod.getAccountId(), callContext) and assign the result to accoun… · PaymentMethodResource.java 286"]
    n3 --> n4
    n5["paymentApi.deletePaymentMethod() · PaymentMethodResource.java 288"]
    n4 --> n5
    n6["Evidence ends at the call site · receiver_source_missing"]
    n5 -.-> n6
    n7["HTTP 204 NO_CONTENT · PaymentMethodResource.java 290"]
    n5 -->|"If execution reaches this return"| n7
    end
    subgraph d ["Current behavior and proposed design"]
    n8["Current behavior · DELETE request → PaymentMethodResource.deletePaymentMethod · PaymentMethodResource.java 274"]
    n9["Existing call · paymentApi.deletePaymentMethod() · PaymentMethodResource.java 288"]
    n8 --> n9
    n10["Evidence ends at the call site · receiver_source_missing"]
    n9 -.-> n10
    n11["HTTP 204 NO_CONTENT · PaymentMethodResource.java 290"]
    n9 -->|"If execution reaches this return"| n11
    n12["Proposed change · Compare with expected version or state"]
    n9 -.->|"Design rationale"| n12
    n13["Proposed Acceptance T1 · The first successful modification expired the prerequisite condition of another request, and the expired request was not written."]
    n12 --> n13
    end
```

- `repo.qa.af156fec83ccd9499811` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java` ( rule 288 , entry 274 , context-1 282 , context-2 283 , context-3 286 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java` (entry declaration 274, actual call 288, subsequent return from the same method 290).
- `repo.qa.d88c0ed9fdfc5ccd3fea` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java` ( rule 288 , entry 274 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java` (entry declaration 274, actual call 288, subsequent return from the same method 290).
  Proposed change. Access boundary from `PaymentMethodResource.deletePaymentMethod` to deletePaymentMethod. Use the expected state as an explicit precondition, and write after atomically comparing within a service transaction with change permissions. Conflict returns the current version and stable error code.
  - T1。 By covering `PaymentMethodResource.deletePaymentMethod` `account`, `paymentMethodId`, `deleteDefaultPaymentMethodWithAutoPayOff`, `forceDefaultPaymentMethodDeletion`, execute the following test cases. Two clients concurrently modify after reading the same state. Expected result. The first successful modification expired the precondition of another request, and the expired requests were not written.

#### F003

**`PaymentGatewayResource.buildComboFormDescriptor`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → PaymentGatewayResource.buildComboFormDescriptor · PaymentGatewayResource.java 102"]
    n2["First execute getOrCreateAccount(json.getAccount(), callContext) and assign the result to account. · PaymentGatewayResource.java 116"]
    n1 --> n2
    n3["First execute getOrCreatePaymentMethod(account, json.getPaymentMethod(), paymentMethodPluginProperti… · PaymentGatewayResource.java 119"]
    n2 --> n3
    n4["First execute extractPluginProperties(hostedPaymentPageFields != null ? hostedPaymentPageFields.getF… · PaymentGatewayResource.java 122"]
    n3 --> n4
    n5["paymentGatewayApi.buildFormDescriptorWithPaymentControl() · PaymentGatewayResource.java 124"]
    n4 --> n5
    n6["Static target DefaultPaymentGatewayApi.buildFormDescriptorWithPaymentControl · DefaultPaymentGatewayApi.java 79"]
    n5 -.-> n6
    n7["Store the result in descriptor"]
    n5 --> n7
    n8["HTTP 200 OK · PaymentGatewayResource.java 127"]
    n7 -->|"If execution reaches this return"| n8
    end
    subgraph d ["Current behavior and proposed design"]
    n9["Current behavior · POST request → PaymentGatewayResource.buildComboFormDescriptor · PaymentGatewayResource.java 102"]
    n10["Existing call · paymentGatewayApi.buildFormDescriptorWithPaymentControl() · PaymentGatewayResource.java 124"]
    n9 --> n10
    n11["Static target DefaultPaymentGatewayApi.buildFormDescriptorWithPaymentControl · DefaultPaymentGatewayApi.java 79"]
    n10 -.-> n11
    n12["Store the result in descriptor"]
    n10 --> n12
    n13["HTTP 200 OK · PaymentGatewayResource.java 127"]
    n12 -->|"If execution reaches this return"| n13
    n14["Proposed change · Persistent and traceable delivery status"]
    n10 -.->|"Design rationale"| n14
    n15["Proposed acceptance T1 · Only requests that comply with the validity period, session, and operation scope may proceed."]
    n14 --> n15
    end
```

- `repo.qa.1b329cf9d4d65595d4c2` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentGatewayResource.java` ( rule 124 , entry 102 , context-1 116 , context-2 119 , context-3 122 ). `payment/src/main/java/org/killbill/billing/payment/api/DefaultPaymentGatewayApi.java`（call-target 79）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentGatewayResource.java` (entry declaration 102, actual call 124, subsequent return from the same method 127). `payment/src/main/java/org/killbill/billing/payment/api/DefaultPaymentGatewayApi.java` (static target declaration 79).
- `repo.qa.c2f292ffa7a1cab18519` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentGatewayResource.java` ( rule 124 , entry 102 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentGatewayResource.java` (entry declaration 102, actual call 124, subsequent return from the same method 127). `payment/src/main/java/org/killbill/billing/payment/api/DefaultPaymentGatewayApi.java` (static target declaration 79).
  Proposed change. Access boundary from `PaymentGatewayResource.buildComboFormDescriptor` to buildFormDescriptorWithPaymentControl. Short descriptor issued by the session service for binding accounts and operation scopes, which checks expiration, binding relationships, and reuse at the consumption entry point.
  - T1。 By covering `PaymentGatewayResource.buildComboFormDescriptor` `account`, `paymentMethodId`, `customFields`, `paymentOptions`, execute the following test cases. Use descriptors for the original session, error session, and expired session, respectively. Expected result. Requests that only comply with the validity period, session, and operation scope can proceed.

#### F004

**`TransactionResource.notifyStateChanged`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → TransactionResource.notifyStateChanged · TransactionResource.java 156"]
    n2["First execute context.createCallContextNoAccountId(createdBy, reason, comment, request) and assign the result to callC… · TransactionResource.java 169"]
    n1 --> n2
    n3["First execute accountUserApi.getAccountById(payment.getAccountId(), callContext) and assign the result to account. · TransactionResource.java 173"]
    n2 --> n3
    n4["First execute TransactionStatus.SUCCESS.name().equals(json.getStatus()) and assign the result to success. · TransactionResource.java 175"]
    n3 --> n4
    n5["paymentApi.notifyPendingTransactionOfStateChangedWithPaymentControl() · TransactionResource.java 176"]
    n4 --> n5
    n6["Evidence ends at the call site · receiver_source_missing"]
    n5 -.-> n6
    n7["Store the result in result"]
    n5 --> n7
    n8["Return uriBuilder.buildResponse (uriInfo, PaymentResource.class, # 34; getPayment#34;, result … · TransactionResource.java 178"]
    n7 -->|"If execution reaches this return"| n8
    end
    subgraph d ["Current behavior and proposed design"]
    n9["Current behavior · POST request → TransactionResource.notifyStateChanged · TransactionResource.java 156"]
    n10["Existing call · paymentApi.notifyPendingTransactionOfStateChangedWithPaymentControl() · TransactionResource.java 176"]
    n9 --> n10
    n11["Evidence ends at the call site · receiver_source_missing"]
    n10 -.-> n11
    n12["Store the result in result"]
    n10 --> n12
    n13["Return uriBuilder.buildResponse (uriInfo, PaymentResource.class, # 34; getPayment#34;, result … · TransactionResource.java 178"]
    n12 -->|"If execution reaches this return"| n13
    n14["Proposed change · Stable business order and replay rules"]
    n10 -.->|"Design rationale"| n14
    n15["Proposed acceptance T1 · Same objects are merged or deduplicated according to rules, while the other object is processed independently."]
    n14 --> n15
    end
```

- `repo.qa.30752a26c1b168240429` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java` ( rule 176 , entry 156 , context-1 169 , context-2 173 , context-3 175 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java` (entry declaration 156, actual call 176, subsequent return from the same method 178).
- `repo.qa.13666b8e1818b00f1315` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java` ( rule 176 , entry 156 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java` (entry declaration 156, actual call 176, subsequent return from the same method 178).
  Proposed change. Access boundary from `TransactionResource.notifyStateChanged` to notifyPendingTransactionOfStateChangedWithPaymentControl. Between event reception and business calls, the processed sequence number or window record is stored using a business key, and then ignored, merged, or called within the same consistency boundary.
  - T1。 By covering `TransactionResource.notifyStateChanged` `account`, `transactionId`, `success`, `paymentOptions`, execute the following test cases. Interleave old and new events for the same object and replay one instance, while sending events from another object. Expected result. Objects are merged or deduplicated according to rules, while the other object is processed independently.

#### F005

**`PaymentResource.cancelScheduledPaymentTransactionById`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["DELETE request → PaymentResource.cancelScheduledPaymentTransactionById · PaymentResource.java 775"]
    n2["First execute context.createCallContextNoAccountId(createdBy, reason, comment, request) and assign the result to callC… · PaymentResource.java 781"]
    n1 --> n2
    n3["paymentApi.cancelScheduledPaymentTransaction() · PaymentResource.java 782"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["HTTP 204 NO_CONTENT · PaymentResource.java 783"]
    n3 -->|"If execution reaches this return"| n5
    end
```

- `repo.qa.a1cd5369c5888442ef61` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` ( rule 782 , entry 775 , context-1 781 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` (entry declaration 775, actual call 782, subsequent return from the same method 783).

#### F006

**`PaymentGatewayResource.processNotification`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → PaymentGatewayResource.processNotification · PaymentGatewayResource.java 172"]
    n2["First execute extractPluginProperties(pluginPropertiesString) and assign the result to pluginProperties. · PaymentGatewayResource.java 181"]
    n1 --> n2
    n3["First execute createControlPluginApiPaymentOptions(paymentControlPluginNames) and assign the result to paymentOptions. · PaymentGatewayResource.java 182"]
    n2 --> n3
    n4["First execute context.createCallContextNoAccountId(createdBy, reason, comment, request) and assign the result to callC… · PaymentGatewayResource.java 183"]
    n3 --> n4
    n5["paymentGatewayApi.processNotificationWithPaymentControl() · PaymentGatewayResource.java 193"]
    n4 --> n5
    n6["Static target DefaultPaymentGatewayApi.processNotificationWithPaymentControl · DefaultPaymentGatewayApi.java 95"]
    n5 -.-> n6
    n7["Store the result in notification"]
    n5 --> n7
    n8["Return result.toResponse () · PaymentGatewayResource.java 197"]
    n7 -->|"If execution reaches this return"| n8
    end
    subgraph d ["Current behavior and proposed design"]
    n9["Current behavior · POST request → PaymentGatewayResource.processNotification · PaymentGatewayResource.java 172"]
    n10["Existing call · paymentGatewayApi.processNotificationWithPaymentControl() · PaymentGatewayResource.java 193"]
    n9 --> n10
    n11["Static target DefaultPaymentGatewayApi.processNotificationWithPaymentControl · DefaultPaymentGatewayApi.java 95"]
    n10 -.-> n11
    n12["Store the result in notification"]
    n10 --> n12
    n13["Return result.toResponse () · PaymentGatewayResource.java 197"]
    n12 -->|"If execution reaches this return"| n13
    n14["Proposed change · Stable business order and replay rules"]
    n10 -.->|"Design rationale"| n14
    n15["Proposed acceptance T1 · Same objects are merged or deduplicated according to rules, while the other object is processed independently."]
    n14 --> n15
    end
```

- `repo.qa.d6d8f098cb4b57af3270` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentGatewayResource.java` ( rule 193 , entry 172 , context-1 181 , context-2 182 , context-3 183 ). `payment/src/main/java/org/killbill/billing/payment/api/DefaultPaymentGatewayApi.java`（call-target 95）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentGatewayResource.java` (entry declaration 172, actual call 193, subsequent return from the same method 197). `payment/src/main/java/org/killbill/billing/payment/api/DefaultPaymentGatewayApi.java` (static target declaration 95).
- `repo.qa.c3a905bb28185391a9fb` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentGatewayResource.java` ( rule 193 , entry 172 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentGatewayResource.java` (entry declaration 172, actual call 193, subsequent return from the same method 197). `payment/src/main/java/org/killbill/billing/payment/api/DefaultPaymentGatewayApi.java` (static target declaration 95).
  Proposed change. Access boundary from `PaymentGatewayResource.processNotification` to processNotificationWithPaymentControl. Between event reception and business calls, the processed sequence number or window record is stored using a business key, and then ignored, merged, or called within the same consistency boundary.
  - T1。 By covering `PaymentGatewayResource.processNotification` `notificationPayload`, `pluginName`, `paymentOptions`, execute the following test cases. Interleave old and new events for the same object and replay one instance, while sending events from another object. Expected result. Objects are merged or deduplicated according to rules, while the other object is processed independently.

#### F007

**`PaymentMethodResource.getPaymentMethodAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → PaymentMethodResource.getPaymentMethodAuditLogsWithHistory · PaymentMethodResource.java 370"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · PaymentMethodResource.java 372"]
    n1 --> n2
    n3["paymentApi.getPaymentMethodAuditLogsWithHistoryForId() · PaymentMethodResource.java 373"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · PaymentMethodResource.java 374"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.a04e26684ce30f086391` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java` ( rule 373 , entry 370 , context-1 372 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java` (entry declaration 370, actual call 373, subsequent return from the same method 374).

#### F008

**`PaymentResource.getPaymentAttemptAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → PaymentResource.getPaymentAttemptAuditLogsWithHistory · PaymentResource.java 950"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · PaymentResource.java 952"]
    n1 --> n2
    n3["paymentApi.getPaymentAttemptAuditLogsWithHistoryForId() · PaymentResource.java 953"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · PaymentResource.java 954"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.7a818dab6a44fc9673d8` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` ( rule 953 , entry 950 , context-1 952 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` (entry declaration 950, actual call 953, subsequent return from the same method 954).

#### F009

**`TransactionResource.getPaymentByTransactionExternalKey`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → TransactionResource.getPaymentByTransactionExternalKey · TransactionResource.java 133"]
    n2["First execute extractPluginProperties(pluginPropertiesString) and assign the result to pluginProperties. · TransactionResource.java 139"]
    n1 --> n2
    n3["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · TransactionResource.java 140"]
    n2 --> n3
    n4["paymentApi.getPaymentByTransactionExternalKey() · TransactionResource.java 141"]
    n3 --> n4
    n5["Evidence ends at the call site · receiver_source_missing"]
    n4 -.-> n5
    n6["Store the result in payment"]
    n4 --> n6
    n7["HTTP 200 OK · TransactionResource.java 144"]
    n6 -->|"If execution reaches this return"| n7
    end
```

- `repo.qa.06faf76bc3bbcee24fc1` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java` ( rule 141 , entry 133 , context-1 139 , context-2 140 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java` (entry declaration 133, actual call 141, subsequent return from the same method 144).

#### F010

**`PaymentBusEventHandler.processPaymentEvent`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["PaymentInternalEvent Event → PaymentBusEventHandler.processPaymentEvent · PaymentBusEventHandler.java 148"]
    n2{"(busDispatcherOptimizer.shouldDispatch(event)) · PaymentBusEventHandler.java 149"}
    n1 --> n2
    n3["janitor.processPaymentEvent() · PaymentBusEventHandler.java 150"]
    n2 -->|"Condition is true"| n3
    n4["Static target Janitor.processPaymentEvent · Janitor.java 147"]
    n3 -.-> n4
    n5["The processor completes this call · Return type void"]
    n3 --> n5
    end
    subgraph d ["Current behavior and proposed design"]
    n6["Current behavior · PaymentInternalEvent Event → PaymentBusEventHandler.processPaymentEvent · PaymentBusEventHandler.java 148"]
    n7["Existing call · janitor.processPaymentEvent() · PaymentBusEventHandler.java 150"]
    n6 --> n7
    n8["Static target Janitor.processPaymentEvent · Janitor.java 147"]
    n7 -.-> n8
    n9["The processor completes this call · Return type void"]
    n7 --> n9
    n10["Proposed change · Stable business order and replay rules"]
    n7 -.->|"Design rationale"| n10
    n11["Proposed acceptance T1 · Same objects are merged or deduplicated according to rules, while the other object is processed independently."]
    n10 --> n11
    end
```

- `repo.qa.b20d4952d3f663c0d8ec` · **Business Q&A**。 Original record source code location `payment/src/main/java/org/killbill/billing/payment/bus/PaymentBusEventHandler.java` ( rule 149 – 150 , entry 148 ). `payment/src/main/java/org/killbill/billing/payment/core/janitor/Janitor.java`（call-target 147）。
  Checkpoint location in the diagram `payment/src/main/java/org/killbill/billing/payment/bus/PaymentBusEventHandler.java` (entry declaration 148, condition where the call occurs 149, actual call 150). `payment/src/main/java/org/killbill/billing/payment/core/janitor/Janitor.java` (static target declaration 147).
- `repo.qa.64566462432b24ef2697` · **Architecture design**。 Original record source code location `payment/src/main/java/org/killbill/billing/payment/bus/PaymentBusEventHandler.java` ( rule 149 – 150 , entry 148 ).
  Figure verification location `payment/src/main/java/org/killbill/billing/payment/bus/PaymentBusEventHandler.java` (entry declaration 148, actual call 150). `payment/src/main/java/org/killbill/billing/payment/core/janitor/Janitor.java` (static target declaration 147).
  Proposed change. Access boundary from `PaymentBusEventHandler.processPaymentEvent` to processPaymentEvent. Between event reception and business calls, the processed sequence number or window record is stored using a business key, and then ignored, merged, or called within the same consistency boundary.
  - T1。 The following use cases are executed by covering `PaymentBusEventHandler.processPaymentEvent` `event`. Interleave old and new events for the same object and replay one instance, while sending events from another object. Expected result. Objects are merged or deduplicated according to rules, while the other object is processed independently.

#### F011

**`PaymentMethodResource.getPaymentMethods`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → PaymentMethodResource.getPaymentMethods · PaymentMethodResource.java 202"]
    n2{"(Strings.isNullOrEmpty(pluginName)) · PaymentMethodResource.java 213"}
    n1 --> n2
    n3["paymentApi.getPaymentMethods() · PaymentMethodResource.java 214"]
    n2 -->|"Condition is true"| n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Return buildPaymentMethodsStreamingPaginationResponse ( paymentMethods , nextPageUri , a … · PaymentMethodResource.java 227"]
    n3 -->|"If execution reaches this return"| n5
    end
    subgraph d ["Current behavior and proposed design"]
    n6["Current behavior · GET request → PaymentMethodResource.getPaymentMethods · PaymentMethodResource.java 202"]
    n7{"Existing judgment · (Strings.isNullOrEmpty(pluginName)) · PaymentMethodResource.java 213–217"}
    n6 --> n7
    n8["Existing operations · paymentMethods = paymentApi.getPaymentMethods(offset, limit, withPluginInfo, pluginProperties, tenantC… · PaymentMethodResource.java 213–215"]
    n7 -->|"Condition is true"| n8
    n9["Existing operations · paymentMethods = paymentApi.getPaymentMethods(offset, limit, pluginName, withPluginInfo, pluginPropert… · PaymentMethodResource.java 215–217"]
    n7 -->|"Otherwise"| n9
    n10["Proposed change · Exposed optional selection basis"]
    n7 -.->|"Design rationale"| n10
    n11["Proposed acceptance T1 · Response headers correspond to the actual branch, and query results are consistent with the closing marker."]
    n10 --> n11
    n12["Proposed Acceptance T2 · The response lacks source headers, and the pagination results and links remain consistent."]
    n10 --> n12
    end
```

- `repo.qa.f2fa48903003819cd599` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java` ( rule 213 – 214 , entry 202 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java` (entry declaration 202, condition where the call occurs 213, actual call 214, subsequent return from the same method 227).
- `repo.qa.13ddfd99c99e08457fc2` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java` ( rule 213 – 217 , entry-context 202 – 217 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java` (entry declaration 202, original rule branch 213 – 217, original branch 213 – 215, original branch 215 – 217).
  Proposed change. In `PaymentMethodResource.getPaymentMethods`, two query branches record the actual branches; when constructing the response after merging, `default` or `explicit` is sent according to the request options.
  - T1。 Trigger both query branches separately and enable tags. Expected result. Response headers correspond to the actual branch; query results are consistent with the closing marker.
  - T2。 Close the tag and query multi-page results. Expected result. The response lacks source headers; pagination results and links remain consistent.

#### F012

**`PaymentResource.getPaymentAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → PaymentResource.getPaymentAuditLogsWithHistory · PaymentResource.java 936"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · PaymentResource.java 938"]
    n1 --> n2
    n3["paymentApi.getPaymentAuditLogsWithHistoryForId() · PaymentResource.java 939"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · PaymentResource.java 940"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.fab9e5e9f10d3f548399` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` ( rule 939 , entry 936 , context-1 938 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` (entry declaration 936, actual call 939, subsequent return from the same method 940).

#### F013

**`TransactionResource.getTransactionAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → TransactionResource.getTransactionAuditLogsWithHistory · TransactionResource.java 313"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · TransactionResource.java 315"]
    n1 --> n2
    n3["paymentApi.getPaymentTransactionAuditLogsWithHistoryForId() · TransactionResource.java 316"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · TransactionResource.java 317"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.5e1d292b99b83e0f3ee0` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java` ( rule 316 , entry 313 , context-1 315 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java` (entry declaration 313, actual call 316, subsequent return from the same method 317).

#### F014

**`PaymentMethodResource.searchPaymentMethods`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → PaymentMethodResource.searchPaymentMethods · PaymentMethodResource.java 236"]
    n2{"(Strings.isNullOrEmpty(pluginName)) · PaymentMethodResource.java 249"}
    n1 --> n2
    n3["paymentApi.searchPaymentMethods() · PaymentMethodResource.java 250"]
    n2 -->|"Condition is true"| n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Return buildPaymentMethodsStreamingPaginationResponse ( paymentMethods , nextPageUri , a … · PaymentMethodResource.java 263"]
    n3 -->|"If execution reaches this return"| n5
    end
```

- `repo.qa.e2f2531b1e0aca1eebc6` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java` ( rule 249 – 250 , entry 236 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java` (entry declaration 236, condition where the call occurs 249, actual call 250, subsequent return from the same method 263).

#### F015

**`PaymentResource.getCustomFields`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → PaymentResource.getCustomFields · PaymentResource.java 814"]
    n2["super.getCustomFields() · PaymentResource.java 817"]
    n1 --> n2
    n3["Evidence ends at the call site · argument_or_parameter_type_unknown"]
    n2 -.-> n3
    n4["Return the call result directly · PaymentResource.java 817"]
    n2 --> n4
    end
```

- `repo.qa.7b2b5dc513c40f307976` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` ( rule 817 , entry 814 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` (entry declaration 814, actual call 817, direct return 817).

#### F016

**`TransactionResource.getCustomFields`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → TransactionResource.getCustomFields · TransactionResource.java 189"]
    n2["super.getCustomFields() · TransactionResource.java 192"]
    n1 --> n2
    n3["Static target JaxRsResourceBase.getCustomFields · JaxRsResourceBase.java 245"]
    n2 -.-> n3
    n4["Cited downstream statements final List#60 ; CustomField#62 ; fields = customFieldUserApi.getCustomFieldsFo … · JaxRsResourceBase.java 246"]
    n3 -.-> n4
    n5["Return the call result directly · TransactionResource.java 192"]
    n2 --> n5
    end
```

- `repo.qa.eb7f0e98a818c99e75af` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java` ( rule 192 , entry 189 , object-scope-1 320 – 323 ). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 245、downstream 246）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java` (entry declaration 189, actual call 192, direct return 192). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java` (static target declaration 245).

#### F017

**`PaymentMethodResource.getCustomFields`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → PaymentMethodResource.getCustomFields · PaymentMethodResource.java 300"]
    n2["super.getCustomFields() · PaymentMethodResource.java 303"]
    n1 --> n2
    n3["Static target JaxRsResourceBase.getCustomFields · JaxRsResourceBase.java 245"]
    n2 -.-> n3
    n4["Cited downstream statements final List#60 ; CustomField#62 ; fields = customFieldUserApi.getCustomFieldsFo … · JaxRsResourceBase.java 246"]
    n3 -.-> n4
    n5["Return the call result directly · PaymentMethodResource.java 303"]
    n2 --> n5
    end
```

- `repo.qa.1f07195cecd530b0c945` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java` ( rule 303 , entry 300 , object-scope-1 377 – 380 ). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 245、downstream 246）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java` (entry declaration 300, actual call 303, direct return 303). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java` (static target declaration 245).

#### F018

**`PaymentResource.createPaymentCustomFields`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → PaymentResource.createPaymentCustomFields · PaymentResource.java 828"]
    n2["super.createCustomFields() · PaymentResource.java 835–836"]
    n1 --> n2
    n3["Evidence ends at the call site · argument_or_parameter_type_unknown"]
    n2 -.-> n3
    n4["Return the call result directly · PaymentResource.java 835–836"]
    n2 --> n4
    end
```

- `repo.qa.553e3f678eb51450ae54` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` ( rule 835 – 836 , entry 828 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` (entry declaration 828, actual call 835 – 836, direct return 835 – 836).

#### F019

**`PaymentResource.deletePaymentCustomFields`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["DELETE request → PaymentResource.deletePaymentCustomFields · PaymentResource.java 865"]
    n2["super.deleteCustomFields() · PaymentResource.java 871–872"]
    n1 --> n2
    n3["Evidence ends at the call site · argument_or_parameter_type_unknown"]
    n2 -.-> n3
    n4["Return the call result directly · PaymentResource.java 871–872"]
    n2 --> n4
    end
```

- `repo.qa.33a71c57dbc2a6a06777` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` ( rule 871 – 872 , entry 865 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` (entry declaration 865, actual call 871 – 872, direct return 871 – 872).

#### F020

**`PaymentResource.chargebackReversalPayment`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → PaymentResource.chargebackReversalPayment · PaymentResource.java 647"]
    n2["chargebackReversalPaymentInternal() · PaymentResource.java 656"]
    n1 --> n2
    n3["Static target PaymentResource.chargebackReversalPaymentInternal · PaymentResource.java 683"]
    n2 -.-> n3
    n4["Return the call result directly · PaymentResource.java 656"]
    n2 --> n4
    end
    subgraph d ["Current behavior and proposed design"]
    n5["Current behavior · POST request → PaymentResource.chargebackReversalPayment · PaymentResource.java 647"]
    n6["Existing call · chargebackReversalPaymentInternal() · PaymentResource.java 656"]
    n5 --> n6
    n7["Static target PaymentResource.chargebackReversalPaymentInternal · PaymentResource.java 683"]
    n6 -.-> n7
    n8["Return the call result directly · PaymentResource.java 656"]
    n6 --> n8
    n9["Existing variants · PaymentResource.chargebackReversalPaymentByExternalKey → chargebackReversalPaymentInternal() · PaymentResource.java 680"]
    n9 -.->|"Variants of the same rule"| n6
    n10["Proposed change · Record business audit using association identifiers"]
    n6 -.->|"Design rationale"| n10
    n11["Proposed Acceptance T1 · Successful operations can be traced to relevant audit fields via business identifiers, while failed operations have no successful records."]
    n10 --> n11
    n12["Proposed Acceptance T2 · Successful operations can be traced to relevant audit fields via business identifiers, while failed operations have no successful records."]
    n10 --> n12
    end
```

- `repo.qa.a32237904f55e575e54b` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` ( rule 656 , entry 647 , call-target 683 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` (entry declaration 647, actual call 656, static target declaration 683, direct return 656).
- `repo.qa.5840a6888fbe82d3c227` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` ( rule 656 , entry 647 , variant-1 680 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` (entry declaration 647, actual call 656, static target declaration 683, direct return 656).
  Proposed change. Access boundary from `PaymentResource.chargebackReversalPayment` to chargebackReversalPaymentInternal. Generate associated identifiers for changes; at the business change submission point, verified entities write the minimum necessary audit fields. Provide queries with the original entity permissions.
  - T1。 By covering `PaymentResource.chargebackReversalPayment` `json`, `paymentId`, `paymentControlPluginNames`, execute the following test cases. Submit one successful operation and cause the other operation to fail before submission. Expected result. Successful operations can be traced to relevant audit fields via business identifiers, while failed operations have no successful records.
  - T2。 For the same business object, first use `json`, `paymentId`, and `paymentControlPluginNames` of `PaymentResource.chargebackReversalPayment`, then re-run the above test cases using `json` and `paymentControlPluginNames` of `PaymentResource.chargebackReversalPaymentByExternalKey`. Expected result. Successful operations can be traced to relevant audit fields via business identifiers, while failed operations have no successful records.

#### F021

**`TransactionResource.getTags`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → TransactionResource.getTags · TransactionResource.java 260"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · TransactionResource.java 264"]
    n1 --> n2
    n3["First execute paymentApi.getPaymentByTransactionId(id, false, false, Collections.emptyList(), tenant… · TransactionResource.java 265"]
    n2 --> n3
    n4["super.getTags() · TransactionResource.java 266"]
    n3 --> n4
    n5["Static target JaxRsResourceBase.getTags · JaxRsResourceBase.java 201"]
    n4 -.-> n5
    n6["Cited downstream statements final List#60 ; Tag#62 ; tags = tagUserApi.getTagsForObject ( taggedObjectId , ge … · JaxRsResourceBase.java 202"]
    n5 -.-> n6
    n7["Return the call result directly · TransactionResource.java 266"]
    n4 --> n7
    end
```

- `repo.qa.a8cbcc6e8d81e0b3c88b` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java` ( rule 266 , entry 260 , context-1 264 , context-2 265 , object-scope-1 320 – 323 ). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 201、downstream 202）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java` (entry declaration 260, actual call 266, direct return 266). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java` (static target declaration 201).

#### F022

**`PaymentMethodResource.getPaymentMethod`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → PaymentMethodResource.getPaymentMethod · PaymentMethodResource.java 127"]
    n2["First execute extractPluginProperties(pluginPropertiesString) and assign the result to pluginProperties. · PaymentMethodResource.java 133"]
    n1 --> n2
    n3["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · PaymentMethodResource.java 134"]
    n2 --> n3
    n4["paymentApi.getPaymentMethodById() · PaymentMethodResource.java 136"]
    n3 --> n4
    n5["Evidence ends at the call site · receiver_source_missing"]
    n4 -.-> n5
    n6["Store the result in paymentMethod"]
    n4 --> n6
    n7["Return buildPaymentMethodResponse (paymentMethod, auditMode, tenantContext) · PaymentMethodResource.java 137"]
    n6 -->|"If execution reaches this return"| n7
    end
    subgraph d ["Current behavior and proposed design"]
    n8["Current behavior · GET request → PaymentMethodResource.getPaymentMethod · PaymentMethodResource.java 127"]
    n9["Existing call · paymentApi.getPaymentMethodById() · PaymentMethodResource.java 136"]
    n8 --> n9
    n10["Evidence ends at the call site · receiver_source_missing"]
    n9 -.-> n10
    n11["Store the result in paymentMethod"]
    n9 --> n11
    n12["Return buildPaymentMethodResponse (paymentMethod, auditMode, tenantContext) · PaymentMethodResource.java 137"]
    n11 -->|"If execution reaches this return"| n12
    n13["Existing Declarations · HTTP 404 · PaymentMethodResource.java 124–126"]
    n8 -.->|"API Public Error Contract"| n13
    n14["Existing variants · PaymentMethodResource.getPaymentMethodByKey → getPaymentMethodByExternalKey() · PaymentMethodResource.java 155–156"]
    n14 -.->|"Variants of the same rule"| n9
    n15["Proposed change · When a hit occurs, optional query metadata is appended"]
    n9 -.->|"Design rationale"| n15
    n16["Proposed acceptance T1 · Default response retains the original structure. After enabling, when a hit occurs, it returns the original data and FOUND. Dependency failures keep the original status code and error body."]
    n15 --> n16
    n17["Proposed acceptance T2 · Retain the original status code and error body without finding errors."]
    n15 --> n17
    n18["Proposed acceptance T3 · Default response retains the original structure. After enabling, when a hit occurs, it returns the original data and FOUND. Dependency failures keep the original status code and error body."]
    n15 --> n18
    n19["Proposed acceptance T4 · Retain the original status code and error body without finding errors."]
    n15 --> n19
    end
```

- `repo.qa.7ab025bbe1a39b3bc097` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java` ( rule 136 , entry 127 , context-1 133 , context-2 134 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java` (entry declaration 127, actual call 136, subsequent return from the same method 137).
- `repo.qa.96ed31c22108f9151ffc` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java` ( rule 136 , entry 127 , lookup-flow 136 – 137 , lookup-error-contract 124 – 126 , variant-1 155 – 156 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java` (entry declaration 127, actual call 136, subsequent return from the same method 137).
  Proposed change. Access boundary from `PaymentMethodResource.getPaymentMethod` to getPaymentMethodById. The original response data is retained at the successful response assembly point, and metadata is generated based on the hit result of `paymentMethod`. `includeLookupMeta=true` returns the original data and `lookupMeta.matchState=FOUND`. The default response remains unchanged, and existing exceptions and error states are returned as before.
  - T1。 By covering `PaymentMethodResource.getPaymentMethod` `paymentMethodId`, `includedDeleted`, `withPluginInfo`, execute the following test cases. Look up existing data using a default request and a request with `includeLookupMeta=true`, then simulate a dependency failure. Expected result. The default response keeps its original structure. After enabling, when a hit occurs, it returns the original data and `FOUND`. Dependency failures keep the original status code and error body.
  - T2。 Enable `includeLookupMeta=true`, perform a query using an inexistent identifier. Expected result. The original error status codes and error bodies are retained.
  - T3。 For the same business object, first use `paymentMethodId`, `includedDeleted`, and `withPluginInfo` from `PaymentMethodResource.getPaymentMethod`, then re-run the above test cases using `externalKey`, `includedDeleted`, and `withPluginInfo` from `PaymentMethodResource.getPaymentMethodByKey`. Expected result. The default response keeps its original structure. After enabling, when a hit occurs, it returns the original data and `FOUND`. Dependency failures keep the original status code and error body.
  - T4。 `PaymentMethodResource.getPaymentMethodByKey` · Enable `includeLookupMeta=true`, execute a query using an inexistent identifier. Expected result. The original error status codes and error bodies are retained.

#### F023

**`TransactionResource.createTransactionTags`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → TransactionResource.createTransactionTags · TransactionResource.java 277"]
    n2["super.createTags() · TransactionResource.java 284–285"]
    n1 --> n2
    n3["Static target JaxRsResourceBase.createTags · JaxRsResourceBase.java 224"]
    n2 -.-> n3
    n4["Cited downstream statement tagUserApi.addTags () · JaxRsResourceBase.java 229"]
    n3 -.-> n4
    n5["Return the call result directly · TransactionResource.java 284–285"]
    n2 --> n5
    end
```

- `repo.qa.4b2a56ece20fa9271bda` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java` ( rule 284 – 285 , entry 277 , object-scope-1 320 – 323 ). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 224、downstream 229）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java` (entry declaration 277, actual call 284 – 285, direct return 284 – 285). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java` (static target declaration 224).

#### F024

**`PaymentResource.cancelScheduledPaymentTransaction`**

```mermaid
flowchart TD
    subgraph d ["Current behavior and proposed design"]
    n1["Current behavior · DELETE request → PaymentResource.cancelScheduledPaymentTransactionById · PaymentResource.java 775"]
    n2["Existing call · paymentApi.cancelScheduledPaymentTransaction() · PaymentResource.java 782"]
    n1 --> n2
    n3["Evidence ends at the call site · receiver_source_missing"]
    n2 -.-> n3
    n4["HTTP 204 NO_CONTENT · PaymentResource.java 783"]
    n2 -->|"If execution reaches this return"| n4
    n5["Existing variants · PaymentResource.cancelScheduledPaymentTransactionByExternalKey → cancelScheduledPaymentTransaction() · PaymentResource.java 801"]
    n5 -.->|"Variants of the same rule"| n2
    n6["Proposed change · Persistent Unique under Concurrency scheduleState"]
    n2 -.->|"Design rationale"| n6
    n7["Proposed acceptance T1 · Cancel: submit first and return CANCELLED , execute: submit first and return ALREADY_EXECUTED . Duplicate request obtained the committed status; final state transition only sends …"]
    n6 --> n7
    n8["Proposed acceptance T2 · Cancel: submit first and return CANCELLED , execute: submit first and return ALREADY_EXECUTED . Duplicate request obtained the committed status; final state transition only sends …"]
    n6 --> n8
    end
```

- `repo.qa.c1ca16ab2cc6bc3b727c` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` ( rule 782 , entry 775 , variant-1 801 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` (entry declaration 775, actual call 782, subsequent return from the same method 783).
  Proposed change. Access boundary from `PaymentResource.cancelScheduledPaymentTransactionById` to cancelScheduledPaymentTransaction. In the scheduling service, request identifiers are first resolved to the same scheduling record. The execution endpoint and cancellation endpoint perform atomic state transitions for the same record. The resource layer, when at `includeScheduleState=true`, maps the returned `scheduleState` from the mapping service, and defaults to preserving the original response.
  - T1。 The following use cases are executed by covering `PaymentResource.cancelScheduledPaymentTransactionById` `paymentTransactionId`. Arrange three scenarios: cancellation first commit, execution first commit, and duplicate cancellation. Expected result. Cancel: First commit returns `CANCELLED`, Execute: First commit returns `ALREADY_EXECUTED`. Duplicate requests obtain the committed status; state transition occurs only once.
  - T2。 For the same business object, first use `paymentTransactionId` from `PaymentResource.cancelScheduledPaymentTransactionById`, then re-run the above test case using `paymentTransactionExternalKey` from `PaymentResource.cancelScheduledPaymentTransactionByExternalKey`. Expected result. Cancel: First commit returns `CANCELLED`, Execute: First commit returns `ALREADY_EXECUTED`. Duplicate requests obtain the committed status; state transition occurs only once.

#### F025

**`PaymentResource.refundPayment`**

```mermaid
flowchart TD
    subgraph d ["Current behavior and proposed design"]
    n1["Current behavior · POST request → PaymentResource.refundPayment · PaymentResource.java 405"]
    n2["Existing call · refundPaymentInternal() · PaymentResource.java 414"]
    n1 --> n2
    n3["Static target PaymentResource.refundPaymentInternal · PaymentResource.java 442"]
    n2 -.-> n3
    n4["Return the call result directly · PaymentResource.java 414"]
    n2 --> n4
    n5["Existing variants · PaymentResource.refundPaymentByExternalKey → refundPaymentInternal() · PaymentResource.java 438"]
    n5 -.->|"Variants of the same rule"| n2
    n6["Proposed change · Calculate preview and retain commit path"]
    n2 -.->|"Design rationale"| n6
    n7["Proposed acceptance T1 · Results are consistent under the same conditions; the preview itself is not written, and formal operations recalculate using the new state."]
    n6 --> n7
    n8["Proposed acceptance T2 · Results are consistent under the same conditions; the preview itself is not written, and formal operations recalculate using the new state."]
    n6 --> n8
    end
```

- `repo.qa.883c1f2d79757b092347` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` ( rule 414 , entry 405 , variant-1 438 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` (entry declaration 405, actual call 414, static target declaration 442, direct return 414).
  Proposed change. Access boundary from `PaymentResource.refundPayment` to refundPaymentInternal. New read-only preview entry, computing proposals from authorized input snapshots that share the same execution path. Extract pure computational logic, formally write it using the original path, and re-evaluate the status.
  - T1。 By covering `PaymentResource.refundPayment` `json`, `paymentId`, `paymentControlPluginNames`, execute the following test cases. Compare fixed input and reference times with actual operations, then change the state after the preview. Expected result. Results are consistent under the same conditions; the preview itself is not written, and for formal operations, recalculation is performed using the new state.
  - T2。 For the same business object, first use `json`, `paymentId`, and `paymentControlPluginNames` of `PaymentResource.refundPayment`, then re-run the above test cases using `json` and `paymentControlPluginNames` of `PaymentResource.refundPaymentByExternalKey`. Expected result. Results are consistent under the same conditions; the preview itself is not written, and for formal operations, recalculation is performed using the new state.

#### F026

**`PaymentResource.captureAuthorization`**

```mermaid
flowchart TD
    subgraph d ["Current behavior and proposed design"]
    n1["Current behavior · POST request → PaymentResource.captureAuthorization · PaymentResource.java 327"]
    n2["Existing call · captureAuthorizationInternal() · PaymentResource.java 336"]
    n1 --> n2
    n3["Static target PaymentResource.captureAuthorizationInternal · PaymentResource.java 362"]
    n2 -.-> n3
    n4["Return the call result directly · PaymentResource.java 336"]
    n2 --> n4
    n5["Existing variants · PaymentResource.captureAuthorizationByExternalKey → captureAuthorizationInternal() · PaymentResource.java 359"]
    n5 -.->|"Variants of the same rule"| n2
    n6["Proposed change · Pre-distribution validation parameter combination"]
    n2 -.->|"Design rationale"| n6
    n7["Proposed acceptance T1 · Valid input continues the original operation. Invalid input yields the corresponding rule code without partial updates."]
    n6 --> n7
    n8["Proposed acceptance T2 · Valid input continues the original operation. Invalid input yields the corresponding rule code without partial updates."]
    n6 --> n8
    end
```

- `repo.qa.99245affae94687eae4f` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` ( rule 336 , entry 327 , variant-1 359 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` (entry declaration 327, actual call 336, static target declaration 362, direct return 336).
  Proposed change. Access boundary from `PaymentResource.captureAuthorization` to captureAuthorizationInternal. Complete input and cross-field checks using the same authorized business snapshot within the service where the operation belongs, then proceed to the call chain. Return stable rule codes and failure fields.
  - T1。 By covering `PaymentResource.captureAuthorization` `json`, `paymentId`, `paymentControlPluginNames`, execute the following test cases. Construct an input that satisfies the boundary and an input that only violates the target rule. Expected result. Valid input continues the original operation. Invalid input yields the corresponding rule code without partial updates.
  - T2。 For the same business object, first use `json`, `paymentId`, and `paymentControlPluginNames` of `PaymentResource.captureAuthorization`, then re-run the above test cases using `json` and `paymentControlPluginNames` of `PaymentResource.captureAuthorizationByExternalKey`. Expected result. Valid input continues the original operation. Invalid input yields the corresponding rule code without partial updates.

#### F027

**`PaymentResource.completeTransaction`**

```mermaid
flowchart TD
    subgraph d ["Current behavior and proposed design"]
    n1["Current behavior · PUT request → PaymentResource.completeTransaction · PaymentResource.java 268"]
    n2["Existing call · completeTransactionInternalWithoutPayment() · PaymentResource.java 277"]
    n1 --> n2
    n3["Evidence ends at the call site · no_compatible_signature"]
    n2 -.-> n3
    n4["HTTP 204 NO_CONTENT · PaymentResource.java 278"]
    n2 -->|"If execution reaches this return"| n4
    n5["Existing variants · PaymentResource.completeTransactionByExternalKey → completeTransactionInternalWithoutPayment() · PaymentResource.java 303"]
    n5 -.->|"Variants of the same rule"| n2
    n6["Proposed change · Pre-distribution validation parameter combination"]
    n2 -.->|"Design rationale"| n6
    n7["Proposed acceptance T1 · Valid input continues the original operation. Invalid input yields the corresponding rule code without partial updates."]
    n6 --> n7
    n8["Proposed acceptance T2 · Valid input continues the original operation. Invalid input yields the corresponding rule code without partial updates."]
    n6 --> n8
    end
```

- `repo.qa.9cd81f4a8a09843d9974` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` ( rule 277 , entry 268 , variant-1 303 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` (entry declaration 268, actual call 277, subsequent return from the same method 278).
  Proposed change. Access boundary from `PaymentResource.completeTransaction` to completeTransactionInternalWithoutPayment. Complete input and cross-field checks using the same authorized business snapshot within the service where the operation belongs, then proceed to the call chain. Return stable rule codes and failure fields.
  - T1。 By covering `PaymentResource.completeTransaction` `json`, `paymentId`, `paymentControlPluginNames`, execute the following test cases. Construct an input that satisfies the boundary and an input that only violates the target rule. Expected result. Valid input continues the original operation. Invalid input yields the corresponding rule code without partial updates.
  - T2。 For the same business object, first use `json`, `paymentId`, and `paymentControlPluginNames` of `PaymentResource.completeTransaction`, then re-run the above test cases using `json` and `paymentControlPluginNames` of `PaymentResource.completeTransactionByExternalKey`. Expected result. Valid input continues the original operation. Invalid input yields the corresponding rule code without partial updates.

#### F028

**`PaymentResource.chargebackPayment`**

```mermaid
flowchart TD
    subgraph d ["Current behavior and proposed design"]
    n1["Current behavior · POST request → PaymentResource.chargebackPayment · PaymentResource.java 568"]
    n2["Existing call · chargebackPaymentInternal() · PaymentResource.java 577"]
    n1 --> n2
    n3["Static target PaymentResource.chargebackPaymentInternal · PaymentResource.java 604"]
    n2 -.-> n3
    n4["Return the call result directly · PaymentResource.java 577"]
    n2 --> n4
    n5["Existing variants · PaymentResource.chargebackPaymentByExternalKey → chargebackPaymentInternal() · PaymentResource.java 601"]
    n5 -.->|"Variants of the same rule"| n2
    n6["Proposed change · Record business audit using association identifiers"]
    n2 -.->|"Design rationale"| n6
    n7["Proposed Acceptance T1 · Successful operations can be traced to relevant audit fields via business identifiers, while failed operations have no successful records."]
    n6 --> n7
    n8["Proposed Acceptance T2 · Successful operations can be traced to relevant audit fields via business identifiers, while failed operations have no successful records."]
    n6 --> n8
    end
```

- `repo.qa.e6609c2e6d34f73165d8` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` ( rule 577 , entry 568 , variant-1 601 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` (entry declaration 568, actual call 577, static target declaration 604, direct return 577).
  Proposed change. Access boundary from `PaymentResource.chargebackPayment` to chargebackPaymentInternal. Generate associated identifiers for changes; at the business change submission point, verified entities write the minimum necessary audit fields. Provide queries with the original entity permissions.
  - T1。 By covering `PaymentResource.chargebackPayment` `json`, `paymentId`, `paymentControlPluginNames`, execute the following test cases. Submit one successful operation and cause the other operation to fail before submission. Expected result. Successful operations can be traced to relevant audit fields via business identifiers, while failed operations have no successful records.
  - T2。 For the same business object, first use `json`, `paymentId`, and `paymentControlPluginNames` of `PaymentResource.chargebackPayment`, then re-run the above test cases using `json` and `paymentControlPluginNames` of `PaymentResource.chargebackPaymentByExternalKey`. Expected result. Successful operations can be traced to relevant audit fields via business identifiers, while failed operations have no successful records.

#### F029

**`PaymentResource.voidPayment`**

```mermaid
flowchart TD
    subgraph d ["Current behavior and proposed design"]
    n1["Current behavior · DELETE request → PaymentResource.voidPayment · PaymentResource.java 487"]
    n2["Existing call · voidPaymentInternal() · PaymentResource.java 496"]
    n1 --> n2
    n3["Static target PaymentResource.voidPaymentInternal · PaymentResource.java 522"]
    n2 -.-> n3
    n4["Return the call result directly · PaymentResource.java 496"]
    n2 --> n4
    n5["Existing variants · PaymentResource.voidPaymentByExternalKey → voidPaymentInternal() · PaymentResource.java 519"]
    n5 -.->|"Variants of the same rule"| n2
    n6["Proposed change · Compare with expected version or state"]
    n2 -.->|"Design rationale"| n6
    n7["Proposed Acceptance T1 · The first successful modification expired the prerequisite condition of another request, and the expired request was not written."]
    n6 --> n7
    n8["Proposed Acceptance T2 · The first successful modification expired the prerequisite condition of another request, and the expired request was not written."]
    n6 --> n8
    end
```

- `repo.qa.b83eb07f5a637b2e3839` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` ( rule 496 , entry 487 , variant-1 519 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java` (entry declaration 487, actual call 496, static target declaration 522, direct return 496).
  Proposed change. Access boundary from `PaymentResource.voidPayment` to voidPaymentInternal. Use the expected state as an explicit precondition, and write after atomically comparing within a service transaction with change permissions. Conflict returns the current version and stable error code.
  - T1。 By covering `PaymentResource.voidPayment` `json`, `paymentId`, `paymentControlPluginNames`, execute the following test cases. Two clients concurrently modify after reading the same state. Expected result. The first successful modification expired the precondition of another request, and the expired requests were not written.
  - T2。 For the same business object, first use `json`, `paymentId`, and `paymentControlPluginNames` of `PaymentResource.voidPayment`, then re-run the above test cases using `json` and `paymentControlPluginNames` of `PaymentResource.voidPaymentByExternalKey`. Expected result. The first successful modification expired the precondition of another request, and the expired requests were not written.

#### F030

**`TransactionResource.getPayment`**

```mermaid
flowchart TD
    subgraph d ["Current behavior and proposed design"]
    n1["Current behavior · GET request → TransactionResource.getPaymentByTransactionExternalKey · TransactionResource.java 133"]
    n2["Existing call · paymentApi.getPaymentByTransactionExternalKey() · TransactionResource.java 141"]
    n1 --> n2
    n3["Evidence ends at the call site · receiver_source_missing"]
    n2 -.-> n3
    n4["Store the result in payment"]
    n2 --> n4
    n5["HTTP 200 OK · TransactionResource.java 144"]
    n4 -->|"If execution reaches this return"| n5
    n6["Existing Declarations · HTTP 404 · TransactionResource.java 131–132"]
    n1 -.->|"API Public Error Contract"| n6
    n7["Proposed change · When a hit occurs, optional query metadata is appended"]
    n2 -.->|"Design rationale"| n7
    n8["Proposed acceptance T1 · Default response retains the original structure. After enabling, when a hit occurs, it returns the original data and FOUND. Dependency failures keep the original status code and error body."]
    n7 --> n8
    n9["Proposed acceptance T2 · Retain the original status code and error body without finding errors."]
    n7 --> n9
    end
```

- `repo.qa.d9a8725adb69861c8e36` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java` ( rule 141 , entry 133 , lookup-flow 141 – 144 , lookup-error-contract 131 – 132 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java` (entry declaration 133, actual call 141, subsequent return from the same method 144).
  Proposed change. Access boundary from `TransactionResource.getPaymentByTransactionExternalKey` to getPaymentByTransactionExternalKey. The original response data is retained at the successful response assembly point, and metadata is generated based on the hit result of `payment`. `includeLookupMeta=true` returns the original data and `lookupMeta.matchState=FOUND`. The default response remains unchanged, and existing exceptions and error states are returned as before.
  - T1。 By covering `TransactionResource.getPaymentByTransactionExternalKey` `paymentTransactionExternalKey`, `withPluginInfo`, `withAttempts`, execute the following test cases. Look up existing data using a default request and a request with `includeLookupMeta=true`, then simulate a dependency failure. Expected result. The default response keeps its original structure. After enabling, when a hit occurs, it returns the original data and `FOUND`. Dependency failures keep the original status code and error body.
  - T2。 Enable `includeLookupMeta=true`, perform a query using an inexistent identifier. Expected result. The original error status codes and error bodies are retained.

<a name="accounts-and-permissions"></a>
### Accounts and permissions

#### F031

**`AccountResource.createPaymentMethod`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → AccountResource.createPaymentMethod · AccountResource.java 930"]
    n2["First execute accountUserApi.getAccountById(data.getAccountId(), callContext) and assign the result to account. · AccountResource.java 947"]
    n1 --> n2
    n3{"(payAllUnpaidInvoices #38;#38; unpaidInvoices.size() #62; 0 #38;#38; !hasDefaultPaymentMethod) · AccountResource.java 952"}
    n2 --> n3
    n4["HTTP 400 BAD_REQUEST · AccountResource.java 953"]
    n3 -->|"Condition is true"| n4
    n5["First execute createControlPluginApiPaymentOptions(paymentControlPluginNames) and assign the result to paymentOptions. · AccountResource.java 956"]
    n3 -->|"Condition is false"| n5
    n6["paymentApi.addPaymentMethodWithPaymentControl() · AccountResource.java 957"]
    n5 --> n6
    n7["Evidence ends at the call site · receiver_source_missing"]
    n6 -.-> n7
    n8["Store the result in paymentMethodId"]
    n6 --> n8
    n9["Return uriBuilder.buildResponse (uriInfo, PaymentMethodResource.class, # 34; getPaymentMet … · AccountResource.java 963"]
    n8 -->|"If execution reaches this return"| n9
    end
    subgraph d ["Current behavior and proposed design"]
    n10["Current behavior · POST request → AccountResource.createPaymentMethod · AccountResource.java 930"]
    n11["Existing call · paymentApi.addPaymentMethodWithPaymentControl() · AccountResource.java 957"]
    n10 --> n11
    n12["Evidence ends at the call site · receiver_source_missing"]
    n11 -.-> n12
    n13["Store the result in paymentMethodId"]
    n11 --> n13
    n14["Return uriBuilder.buildResponse (uriInfo, PaymentMethodResource.class, # 34; getPaymentMet … · AccountResource.java 963"]
    n13 -->|"If execution reaches this return"| n14
    n15["Proposed change · Record the first result for retry handling"]
    n11 -.->|"Design rationale"| n15
    n16["Proposed Acceptance T1 · Concurrent Retry only produces one side effect; content conflicts are rejected."]
    n15 --> n16
    end
```

- `repo.qa.de12a15433fc51fd267d` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` ( rule 957 , entry 930 , context-1 947 , context-2 952 – 954 , context-3 956 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` (entry statement 930, judgment 952, early termination 953, actual invocation 957, subsequent return from the same method 963).
- `repo.qa.50e25842cd55f74cd86d` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` ( rule 957 , entry 930 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` (entry declaration 930, actual call 957, subsequent return from the same method 963).
  Proposed change. Access boundary from `AccountResource.createPaymentMethod` to addPaymentMethodWithPaymentControl. The specified business deduplication key and tenant scope bind the request summary and result using a unique record at the write layer. Reproduction results for identical keys and identical content; clear errors are returned for content conflicts.
  - T1。 By covering `AccountResource.createPaymentMethod` `account`, `externalKey`, `pluginName`, `isDefault`, execute the following test cases. Concurrently retry the same key, then reuse that key with different content. Expected result. Concurrent retry only produces one side effect, and content conflicts are rejected.

#### F032

**`AccountResource.deleteAccountTags`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["DELETE request → AccountResource.deleteAccountTags · AccountResource.java 1448"]
    n2["First execute context.createCallContextWithAccountId(accountId, createdBy, reason, comment, request)… · AccountResource.java 1454"]
    n1 --> n2
    n3["super.deleteTags() · AccountResource.java 1472"]
    n2 --> n3
    n4["Static target JaxRsResourceBase.deleteTags · JaxRsResourceBase.java 238"]
    n3 -.-> n4
    n5["Cited downstream statement tagUserApi.removeTags () · JaxRsResourceBase.java 241"]
    n4 -.-> n5
    n6["Return the call result directly · AccountResource.java 1472"]
    n3 --> n6
    end
    subgraph d ["Current behavior and proposed design"]
    n7["Current behavior · DELETE request → AccountResource.deleteAccountTags · AccountResource.java 1448"]
    n8["Existing call · super.deleteTags() · AccountResource.java 1472"]
    n7 --> n8
    n9["Static target JaxRsResourceBase.deleteTags · JaxRsResourceBase.java 238"]
    n8 -.-> n9
    n10["Return the call result directly · AccountResource.java 1472"]
    n8 --> n10
    n11["Proposed change · Compare with expected version or state"]
    n8 -.->|"Design rationale"| n11
    n12["Proposed Acceptance T1 · The first successful modification expired the prerequisite condition of another request, and the expired request was not written."]
    n11 --> n12
    end
```

- `repo.qa.46316ede56e99c5a8520` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` ( rule 1472 , entry 1448 , context-1 1454 , context-2 1465 – 1469 , object-scope-1 1571 – 1574 ). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 238、downstream 241）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` (entry declaration 1448, actual call 1472, direct return 1472). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java` (static target declaration 238).
- `repo.qa.9ce27845206afd1c2533` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` ( rule 1472 , entry 1448 , object-scope-1 1571 – 1574 ). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 238、downstream 241）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` (entry declaration 1448, actual call 1472, direct return 1472). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java` (static target declaration 238).
  Proposed change. Access boundary from `AccountResource.deleteAccountTags` to deleteTags. Use the expected state as an explicit precondition, and write after atomically comparing within a service transaction with change permissions. Conflict returns the current version and stable error code.
  - T1。 By covering `AccountResource.deleteAccountTags` `accountId`, `tagList`, execute the following test cases. Two clients concurrently modify after reading the same state. Expected result. The first successful modification expired the precondition of another request, and the expired requests were not written.

#### F033

**`AccountResource.transferChildCreditToParent`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["PUT request → AccountResource.transferChildCreditToParent · AccountResource.java 1614"]
    n2["First execute context.createCallContextWithAccountId(childAccountId, createdBy, reason, comment, req… · AccountResource.java 1621"]
    n1 --> n2
    n3["invoiceApi.transferChildCreditToParent() · AccountResource.java 1623"]
    n2 --> n3
    n4["Static target DefaultInvoiceUserApi.transferChildCreditToParent · DefaultInvoiceUserApi.java 712"]
    n3 -.-> n4
    n5["HTTP 204 NO_CONTENT · AccountResource.java 1624"]
    n3 -->|"If execution reaches this return"| n5
    end
    subgraph d ["Current behavior and proposed design"]
    n6["Current behavior · PUT request → AccountResource.transferChildCreditToParent · AccountResource.java 1614"]
    n7["Existing call · invoiceApi.transferChildCreditToParent() · AccountResource.java 1623"]
    n6 --> n7
    n8["Static target DefaultInvoiceUserApi.transferChildCreditToParent · DefaultInvoiceUserApi.java 712"]
    n7 -.-> n8
    n9["HTTP 204 NO_CONTENT · AccountResource.java 1624"]
    n7 -->|"If execution reaches this return"| n9
    n10["Proposed change · Record business audit using association identifiers"]
    n7 -.->|"Design rationale"| n10
    n11["Proposed Acceptance T1 · Successful operations can be traced to relevant audit fields via business identifiers, while failed operations have no successful records."]
    n10 --> n11
    end
```

- `repo.qa.350f564639a6369d21a3` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` ( rule 1623 , entry 1614 , context-1 1621 ). `invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（call-target 712）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` (entry declaration 1614, actual call 1623, subsequent return from the same method 1624). `invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java` (static target declaration 712).
- `repo.qa.5ac9f1b032f3ef3cf980` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` ( rule 1623 , entry 1614 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` (entry declaration 1614, actual call 1623, subsequent return from the same method 1624). `invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java` (static target declaration 712).
  Proposed change. Access boundary from `AccountResource.transferChildCreditToParent` to transferChildCreditToParent. Generate associated identifiers for changes; at the business change submission point, verified entities write the minimum necessary audit fields. Provide queries with the original entity permissions.
  - T1。 The following use cases are executed by covering `AccountResource.transferChildCreditToParent` `childAccountId`. Submit one successful operation and cause the other operation to fail before submission. Expected result. Successful operations can be traced to relevant audit fields via business identifiers, while failed operations have no successful records.

#### F034

**`AccountResource.setDefaultPaymentMethod`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["PUT request → AccountResource.setDefaultPaymentMethod · AccountResource.java 1031"]
    n2["First execute extractPluginProperties(pluginPropertiesString) and assign the result to pluginProperties. · AccountResource.java 1039"]
    n1 --> n2
    n3["First execute context.createCallContextWithAccountId(accountId, createdBy, reason, comment, request)… · AccountResource.java 1040"]
    n2 --> n3
    n4["First execute accountUserApi.getAccountById(accountId, callContext) and assign the result to account. · AccountResource.java 1042"]
    n3 --> n4
    n5["paymentApi.setDefaultPaymentMethod() · AccountResource.java 1043"]
    n4 --> n5
    n6["Evidence ends at the call site · receiver_source_missing"]
    n5 -.-> n6
    n7["HTTP 204 NO_CONTENT · AccountResource.java 1051"]
    n5 -->|"If execution reaches this return"| n7
    end
```

- `repo.qa.418a7f1393f6451852a7` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` ( rule 1043 , entry 1031 , context-1 1039 , context-2 1040 , context-3 1042 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` (entry declaration 1031, actual call 1043, subsequent return from the same method 1051).

#### F035

**`AccountResource.createAccount`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → AccountResource.createAccount · AccountResource.java 406"]
    n2["First execute json.toAccount(null) and assign the result to data. · AccountResource.java 414"]
    n1 --> n2
    n3["accountUserApi.createAccount() · AccountResource.java 415"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in account"]
    n3 --> n5
    n6["Return uriBuilder.buildResponse (uriInfo, AccountResource.class, # 34; getAccount#34;, accoun … · AccountResource.java 416"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.515db28ed2c45871bc21` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` ( rule 415 , entry 406 , context-1 414 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` (entry declaration 406, actual call 415, subsequent return from the same method 416).

#### F036

**`AccountResource.processPayment`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → AccountResource.processPaymentByExternalKey · AccountResource.java 1095"]
    n2["First execute context.createCallContextNoAccountId(createdBy, reason, comment, request) and assign the result to callC… · AccountResource.java 1105"]
    n1 --> n2
    n3["First execute accountUserApi.getAccountByKey(externalKey, callContext) and assign the result to account. · AccountResource.java 1106"]
    n2 --> n3
    n4["processPayment() · AccountResource.java 1108"]
    n3 --> n4
    n5["Static target AccountResource.processPayment · AccountResource.java 1141"]
    n4 -.-> n5
    n6["Return the call result directly · AccountResource.java 1108"]
    n4 --> n6
    end
    subgraph d ["Current behavior and proposed design"]
    n7["Current behavior · POST request → AccountResource.processPaymentByExternalKey · AccountResource.java 1095"]
    n8["Existing call · processPayment() · AccountResource.java 1108"]
    n7 --> n8
    n9["Static target AccountResource.processPayment · AccountResource.java 1141"]
    n8 -.-> n9
    n10["Return the call result directly · AccountResource.java 1108"]
    n8 --> n10
    n11["Existing variants · AccountResource.processPayment → processPayment() · AccountResource.java 1138"]
    n11 -.->|"Variants of the same rule"| n8
    n12["Proposed change · Record the first result for retry handling"]
    n8 -.->|"Design rationale"| n12
    n13["Proposed Acceptance T1 · Concurrent Retry only produces one side effect; content conflicts are rejected."]
    n12 --> n13
    n14["Proposed Acceptance T2 · Concurrent Retry only produces one side effect; content conflicts are rejected."]
    n12 --> n14
    end
```

- `repo.qa.569f7ed852be5b39de37` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` ( rule 1108 , entry 1095 , call-target 1141 , context-1 1105 , context-2 1106 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` (entry declaration 1095, actual call 1108, static target declaration 1141, direct return 1108).
- `repo.qa.e635b16993db6417eb0a` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` ( rule 1108 , entry 1095 , variant-1 1138 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` (entry declaration 1095, actual call 1108, static target declaration 1141, direct return 1108).
  Proposed change. Access boundary from `AccountResource.processPaymentByExternalKey` to processPayment. The specified business deduplication key and tenant scope bind the request summary and result using a unique record at the write layer. Reproduction results for identical keys and identical content; clear errors are returned for content conflicts.
  - T1。 By covering `AccountResource.processPaymentByExternalKey` `json`, `account`, `paymentMethodId`, `paymentControlPluginNames`, execute the following test cases. Concurrently retry the same key, then reuse that key with different content. Expected result. Concurrent retry only produces one side effect, and content conflicts are rejected.
  - T2。 For the same business object, first use `json`, `account`, `paymentMethodId`, `paymentControlPluginNames` of `AccountResource.processPaymentByExternalKey`, then re-run the above test cases using `json`, `account`, `inputPaymentMethodId`, `paymentControlPluginNames` of `AccountResource.processPayment`. Expected result. Concurrent retry only produces one side effect, and content conflicts are rejected.

#### F037

**`AccountResource.getBlockingStateAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → AccountResource.getBlockingStateAuditLogsWithHistory · AccountResource.java 1262"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · AccountResource.java 1264"]
    n1 --> n2
    n3["subscriptionApi.getBlockingStateAuditLogsWithHistoryForId() · AccountResource.java 1265"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · AccountResource.java 1266"]
    n5 -->|"If execution reaches this return"| n6
    end
    subgraph d ["Current behavior and proposed design"]
    n7["Current behavior · GET request → AccountResource.getBlockingStateAuditLogsWithHistory · AccountResource.java 1262"]
    n8["Existing call · subscriptionApi.getBlockingStateAuditLogsWithHistoryForId() · AccountResource.java 1265"]
    n7 --> n8
    n9["Evidence ends at the call site · receiver_source_missing"]
    n8 -.-> n9
    n10["Store the result in auditLogWithHistory"]
    n8 --> n10
    n11["HTTP 200 OK · AccountResource.java 1266"]
    n10 -->|"If execution reaches this return"| n11
    n12["Proposed change · Add stable historical reading order and continuation query positions"]
    n8 -.->|"Design rationale"| n12
    n13["Proposed acceptance T1 · Simultaneous events can be queried in a stable order; continued querying of established snapshots maintains the original upper bound."]
    n12 --> n13
    end
```

- `repo.qa.faf7e79f921bdbc163e7` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` ( rule 1265 , entry 1262 , context-1 1264 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` (entry declaration 1262, actual call 1265, subsequent return from the same method 1266).
- `repo.qa.553f34a6749ce69dab42` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` ( rule 1265 , entry 1262 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` (entry declaration 1262, actual call 1265, subsequent return from the same method 1266).
  Proposed change. Access boundary from `AccountResource.getBlockingStateAuditLogsWithHistory` to getBlockingStateAuditLogsWithHistoryForId. When querying audit history, fix the snapshot order in the data-access layer using event sequence and record ID, then generate a continuation position for the response.
  - T1。 The following use cases are executed by covering `AccountResource.getBlockingStateAuditLogsWithHistory` `blockingId`. Prepare two events from the same time but different instances; after reading the first page, record one additional event. Expected result. Events at the same time are queryable in a stable order; continued querying of snapshots maintains the original upper bound.

#### F038

**`AccountResource.getAccountEmailAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → AccountResource.getAccountEmailAuditLogsWithHistory · AccountResource.java 1563"]
    n2["First execute context.createTenantContextWithAccountId(accountId, request) and assign the result to tenantContext. · AccountResource.java 1566"]
    n1 --> n2
    n3["accountUserApi.getEmailAuditLogsWithHistoryForId() · AccountResource.java 1567"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · AccountResource.java 1568"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.993c55fe6ef89e6993ab` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` ( rule 1567 , entry 1563 , context-1 1566 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` (entry declaration 1563, actual call 1567, subsequent return from the same method 1568).

#### F039

**`AccountResource.getAccountAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → AccountResource.getAccountAuditLogsWithHistory · AccountResource.java 1652"]
    n2["First execute context.createTenantContextWithAccountId(accountId, request) and assign the result to tenantContext. · AccountResource.java 1654"]
    n1 --> n2
    n3["accountUserApi.getAuditLogsWithHistoryForId() · AccountResource.java 1655"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · AccountResource.java 1656"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.cf4f0bef68fda6f2e72d` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` ( rule 1655 , entry 1652 , context-1 1654 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` (entry declaration 1652, actual call 1655, subsequent return from the same method 1656).

#### F040

**`AccountResource.getPaymentMethodsForAccount`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → AccountResource.getPaymentMethodsForAccount · AccountResource.java 974"]
    n2["First execute extractPluginProperties(pluginPropertiesString) and assign the result to pluginProperties. · AccountResource.java 980"]
    n1 --> n2
    n3["First execute context.createTenantContextWithAccountId(accountId, request) and assign the result to tenantContext. · AccountResource.java 981"]
    n2 --> n3
    n4["First execute accountUserApi.getAccountById(accountId, tenantContext) and assign the result to account. · AccountResource.java 983"]
    n3 --> n4
    n5["paymentApi.getAccountPaymentMethods() · AccountResource.java 984"]
    n4 --> n5
    n6["Evidence ends at the call site · receiver_source_missing"]
    n5 -.-> n6
    n7["Store the result in methods"]
    n5 --> n7
    n8["HTTP 200 OK · AccountResource.java 990"]
    n7 -->|"If execution reaches this return"| n8
    end
    subgraph d ["Current behavior and proposed design"]
    n9["Current behavior · GET request → AccountResource.getPaymentMethodsForAccount · AccountResource.java 974"]
    n10["Existing call · paymentApi.getAccountPaymentMethods() · AccountResource.java 984"]
    n9 --> n10
    n11["Evidence ends at the call site · receiver_source_missing"]
    n10 -.-> n11
    n12["Store the result in methods"]
    n10 --> n12
    n13["HTTP 200 OK · AccountResource.java 990"]
    n12 -->|"If execution reaches this return"| n13
    n14["Existing Declarations · HTTP 404 · AccountResource.java 971–973"]
    n9 -.->|"API Public Error Contract"| n14
    n15["Proposed change · When a hit occurs, optional query metadata is appended"]
    n10 -.->|"Design rationale"| n15
    n16["Proposed acceptance T1 · Default response retains the original structure. After enabling, when a hit occurs, it returns the original data and FOUND. Dependency failures keep the original status code and error body."]
    n15 --> n16
    n17["Proposed acceptance T2 · Retain the original status code and error body without finding errors."]
    n15 --> n17
    end
```

- `repo.qa.99e1d899709910adfc66` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` ( rule 984 , entry 974 , context-1 980 , context-2 981 , context-3 983 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` (entry declaration 974, actual call 984, subsequent return from the same method 990).
- `repo.qa.eaae34227d0abc8cc653` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` ( rule 984 , entry 974 , lookup-flow 984 – 990 , lookup-error-contract 971 – 973 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` (entry declaration 974, actual call 984, subsequent return from the same method 990).
  Proposed change. Access boundary from `AccountResource.getPaymentMethodsForAccount` to getAccountPaymentMethods. The original response data is retained at the successful response assembly point, and metadata is generated based on the hit result of `methods`. `includeLookupMeta=true` returns the original data and `lookupMeta.matchState=FOUND`. The default response remains unchanged, and existing exceptions and error states are returned as before.
  - T1。 By covering `AccountResource.getPaymentMethodsForAccount` `id`, `includedDeleted`, `withPluginInfo`, execute the following test cases. Look up existing data using a default request and a request with `includeLookupMeta=true`, then simulate a dependency failure. Expected result. The default response keeps its original structure. After enabling, when a hit occurs, it returns the original data and `FOUND`. Dependency failures keep the original status code and error body.
  - T2。 Enable `includeLookupMeta=true`, perform a query using an inexistent identifier. Expected result. The original error status codes and error bodies are retained.

#### F041

**`AccountResource.getAccountAuditLogs`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → AccountResource.getAccountAuditLogs · AccountResource.java 1638"]
    n2["First execute context.createTenantContextWithAccountId(accountId, request) and assign the result to tenantContext. · AccountResource.java 1640"]
    n1 --> n2
    n3["auditUserApi.getAccountAuditLogs() · AccountResource.java 1641"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in accountAuditLogs"]
    n3 --> n5
    n6["HTTP 200 OK · AccountResource.java 1642"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.38e40b9a810de37b22e0` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` ( rule 1641 , entry 1638 , context-1 1640 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` (entry declaration 1638, actual call 1641, subsequent return from the same method 1642).

#### F042

**`AccountResource.getPaymentsForAccount`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → AccountResource.getPaymentsForAccount · AccountResource.java 1064"]
    n2["First execute extractPluginProperties(pluginPropertiesString) and assign the result to pluginProperties. · AccountResource.java 1070"]
    n1 --> n2
    n3["First execute context.createTenantContextWithAccountId(accountId, request) and assign the result to tenantContext. · AccountResource.java 1071"]
    n2 --> n3
    n4["paymentApi.getAccountPayments() · AccountResource.java 1072"]
    n3 --> n4
    n5["Evidence ends at the call site · receiver_source_missing"]
    n4 -.-> n5
    n6["Store the result in payments"]
    n4 --> n6
    n7["HTTP 200 OK · AccountResource.java 1078"]
    n6 -->|"If execution reaches this return"| n7
    end
```

- `repo.qa.3ce16974e8525c013b88` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` ( rule 1072 , entry 1064 , context-1 1070 , context-2 1071 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` (entry declaration 1064, actual call 1072, subsequent return from the same method 1078).

#### F043

**`AccountResource.getBlockingStates`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → AccountResource.getBlockingStates · AccountResource.java 1238"]
    n2["First execute this.context.createTenantContextWithAccountId(accountId, request) and assign the result to tenantContext. · AccountResource.java 1244"]
    n1 --> n2
    n3["subscriptionApi.getBlockingStates() · AccountResource.java 1245"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in blockingStates"]
    n3 --> n5
    n6["HTTP 200 OK · AccountResource.java 1252"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.ac0ccc5664ea82c85fb1` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` ( rule 1245 , entry 1238 , context-1 1244 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` (entry declaration 1238, actual call 1245, subsequent return from the same method 1252).

#### F044

**`AccountResource.addAccountBlockingState`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → AccountResource.addAccountBlockingState · AccountResource.java 1278"]
    n2["addBlockingState() · AccountResource.java 1287"]
    n1 --> n2
    n3["Evidence ends at the call site · argument_or_parameter_type_unknown"]
    n2 -.-> n3
    n4["Return the call result directly · AccountResource.java 1287"]
    n2 --> n4
    end
```

- `repo.qa.c8f765accd951d6dfae1` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` ( rule 1287 , entry 1278 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` (entry declaration 1278, actual call 1287, direct return 1287).

#### F045

**`AccountResource.getAccount`**

```mermaid
flowchart TD
    subgraph d ["Current behavior and proposed design"]
    n1["Current behavior · GET request → AccountResource.getAccount · AccountResource.java 206"]
    n2["Existing call · accountUserApi.getAccountById() · AccountResource.java 212"]
    n1 --> n2
    n3["Evidence ends at the call site · receiver_source_missing"]
    n2 -.-> n3
    n4["Store the result in account"]
    n2 --> n4
    n5["HTTP 200 OK · AccountResource.java 215"]
    n4 -->|"If execution reaches this return"| n5
    n6["Existing Declarations · HTTP 404 · AccountResource.java 203–205"]
    n1 -.->|"API Public Error Contract"| n6
    n7["Existing variants · AccountResource.getAccountByKey → getAccountByKey() · AccountResource.java 379–382"]
    n7 -.->|"Variants of the same rule"| n2
    n8["Proposed change · When a hit occurs, optional query metadata is appended"]
    n2 -.->|"Design rationale"| n8
    n9["Proposed acceptance T1 · Default response retains the original structure. After enabling, when a hit occurs, it returns the original data and FOUND. Dependency failures keep the original status code and error body."]
    n8 --> n9
    n10["Proposed acceptance T2 · Retain the original status code and error body without finding errors."]
    n8 --> n10
    n11["Proposed acceptance T3 · Default response retains the original structure. After enabling, when a hit occurs, it returns the original data and FOUND. Dependency failures keep the original status code and error body."]
    n8 --> n11
    n12["Proposed acceptance T4 · Retain the original status code and error body without finding errors."]
    n8 --> n12
    end
```

- `repo.qa.3c072531438af21309df` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` ( rule 212 , entry 206 , lookup-flow 212 – 215 , lookup-error-contract 203 – 205 , variant-1 379 – 382 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` (entry declaration 206, actual call 212, subsequent return from the same method 215).
  Proposed change. Access boundary from `AccountResource.getAccount` to getAccountById. The original response data is retained at the successful response assembly point, and metadata is generated based on the hit result of `account`. `includeLookupMeta=true` returns the original data and `lookupMeta.matchState=FOUND`. The default response remains unchanged, and existing exceptions and error states are returned as before.
  - T1。 The following use cases are executed by covering `AccountResource.getAccount` `accountId`. Look up existing data using a default request and a request with `includeLookupMeta=true`, then simulate a dependency failure. Expected result. The default response keeps its original structure. After enabling, when a hit occurs, it returns the original data and `FOUND`. Dependency failures keep the original status code and error body.
  - T2。 Enable `includeLookupMeta=true`, perform a query using an inexistent identifier. Expected result. The original error status codes and error bodies are retained.
  - T3。 For the same business object, first use `accountId` from `AccountResource.getAccount`, then re-run the above test case using `externalKey` from `AccountResource.getAccountByKey`. Expected result. The default response keeps its original structure. After enabling, when a hit occurs, it returns the original data and `FOUND`. Dependency failures keep the original status code and error body.
  - T4。 `AccountResource.getAccountByKey` · Enable `includeLookupMeta=true`, execute a query using an inexistent identifier. Expected result. The original error status codes and error bodies are retained.

#### F046

**`AccountResource.refreshPaymentMethods`**

```mermaid
flowchart TD
    subgraph d ["Current behavior and proposed design"]
    n1["Current behavior · PUT request → AccountResource.refreshPaymentMethods · AccountResource.java 1001"]
    n2["Existing call · paymentApi.refreshPaymentMethods() · AccountResource.java 1014"]
    n1 --> n2
    n3["Evidence ends at the call site · receiver_source_missing"]
    n2 -.-> n3
    n4["HTTP 204 NO_CONTENT · AccountResource.java 1019"]
    n2 -->|"If execution reaches this return"| n4
    n5["Proposed change · Pre-distribution validation parameter combination"]
    n2 -.->|"Design rationale"| n5
    n6["Proposed acceptance T1 · Valid input continues the original operation. Invalid input yields the corresponding rule code without partial updates."]
    n5 --> n6
    end
```

- `repo.qa.ff958c9a66b8b3138fb2` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` ( rule 1013 – 1014 , entry 1001 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` (entry declaration 1001, actual call 1014, subsequent return from the same method 1019).
  Proposed change. Access boundary from `AccountResource.refreshPaymentMethods` to refreshPaymentMethods. Complete input and cross-field checks using the same authorized business snapshot within the service where the operation belongs, then proceed to the call chain. Return stable rule codes and failure fields.
  - T1。 By covering `AccountResource.refreshPaymentMethods` `account`, `pluginName`, execute the following test cases. Construct an input that satisfies the boundary and an input that only violates the target rule. Expected result. Valid input continues the original operation. Invalid input yields the corresponding rule code without partial updates.

#### F047

**`AccountResource.addEmail`**

```mermaid
flowchart TD
    subgraph d ["Current behavior and proposed design"]
    n1["Current behavior · POST request → AccountResource.addEmail · AccountResource.java 1506"]
    n2{"Existing judgment · (existingEmail == null) · AccountResource.java 1525–1527"}
    n1 --> n2
    n3["Existing operations · accountUserApi.addEmail(accountId, json.toAccountEmail(UUIDs.randomUUID()), callContext); · AccountResource.java 1525–1527"]
    n2 -->|"Condition is true"| n3
    n4["Proposed change · Idempotent Key by Tenant and Target Record"]
    n2 -.->|"Design rationale"| n4
    n5["Proposed acceptance T1 · The business can write at most once; retrying yields the same result."]
    n4 --> n5
    n6["Proposed acceptance T2 · Return under the same tenant and same target 409, while another tenant handles it independently."]
    n4 --> n6
    end
```

- `repo.qa.fbd572e52700f2c0acb0` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` ( rule 1525 – 1527 , entry-context 1506 – 1527 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` (entry declaration 1506, original rule branch 1525 – 1527, original branch 1525 – 1527).
  Proposed change. After the existing check passes, the write service atomically occupies the slot within the same transaction by tenant, target, and idempotent key, and records the request summary and result. Replay results with the same summary, return 409 for summary conflict.
  - T1。 Concurrently submit two requests with the same key and content, and retry after timeout. Expected result. The business writes at most once; retrying yields the same result.
  - T2。 Submit different content with the same key, then use the same key in a different tenant. Expected result. Under the same tenant and target, return 409, while another tenant handles it independently.

#### F048

**`AccountResource.getInvoicesForAccount`**

```mermaid
flowchart TD
    subgraph d ["Current behavior and proposed design"]
    n1["Current behavior · GET request → AccountResource.getInvoicesForAccountPaginated · AccountResource.java 750"]
    n2["Existing call · invoiceApi.getInvoicesByAccount() · AccountResource.java 759"]
    n1 --> n2
    n3["Static target DefaultInvoiceUserApi.getInvoicesByAccount · DefaultInvoiceUserApi.java 168"]
    n2 -.-> n3
    n4["Store the result in invoices"]
    n2 --> n4
    n5["Return buildStreamingPaginationResponse ( invoices , invoice -# 62 ; { final AccountAuditLog … · AccountResource.java 775–783"]
    n4 -->|"If execution reaches this return"| n5
    n6["Proposed change · Add compatible pagination and continue reading mechanisms"]
    n2 -.->|"Design rationale"| n6
    n7["Proposed acceptance T1 · Subsequent pages maintain established boundaries; cursors for scope mismatch are rejected."]
    n6 --> n7
    end
```

- `repo.qa.679868ebc1199cd1d922` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` ( rule 759 , entry 750 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java` (entry declaration 750, actual call 759, subsequent return from the same method 775 – 783). `invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java` (static target declaration 168).
  Proposed change. Access boundary from `AccountResource.getInvoicesForAccountPaginated` to getInvoicesByAccount. Query tag scopes, query fingerprints, and snapshot boundaries; in the data access layer, complete sorting with unique keys. Continue with the existing query after verifying the cursor.
  - T1。 By covering `AccountResource.getInvoicesForAccountPaginated` `accountId`, `offset`, `limit`, execute the following test cases. Insert a new record within the same range after the first page, then use the cursor for the modified range. Expected result. The subsequent pages maintain the established boundaries; cursors that do not match the range are rejected.

<a name="subscriptions-and-bundles"></a>
### Subscriptions and bundles

#### F049

**`SubscriptionResource.createSubscriptionWithAddOns`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → SubscriptionResource.createSubscriptionWithAddOns · SubscriptionResource.java 255"]
    n2["First execute List.of(new BulkSubscriptionsBundleJson(entitlements)) and assign the result to entitlementsWithAddOns. · SubscriptionResource.java 269"]
    n1 --> n2
    n3["createSubscriptionsWithAddOnsInternal() · SubscriptionResource.java 270"]
    n2 --> n3
    n4["Evidence ends at the call site · argument_or_parameter_type_unknown"]
    n3 -.-> n4
    n5["Return the call result directly · SubscriptionResource.java 270"]
    n3 --> n5
    end
    subgraph d ["Current behavior and proposed design"]
    n6["Current behavior · POST request → SubscriptionResource.createSubscriptionWithAddOns · SubscriptionResource.java 255"]
    n7["Existing call · createSubscriptionsWithAddOnsInternal() · SubscriptionResource.java 270"]
    n6 --> n7
    n8["Evidence ends at the call site · argument_or_parameter_type_unknown"]
    n7 -.-> n8
    n9["Return the call result directly · SubscriptionResource.java 270"]
    n7 --> n9
    n10["Proposed change · Record the first result for retry handling"]
    n7 -.->|"Design rationale"| n10
    n11["Proposed Acceptance T1 · Concurrent Retry only produces one side effect; content conflicts are rejected."]
    n10 --> n11
    end
```

- `repo.qa.eace141f46a534d6cfbf` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java` ( rule 270 , entry 255 , context-1 269 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java` (entry declaration 255, actual call 270, direct return 270).
- `repo.qa.356938b8cce294bc82a8` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java` ( rule 270 , entry 255 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java` (entry declaration 255, actual call 270, direct return 270).
  Proposed change. Access boundary from `SubscriptionResource.createSubscriptionWithAddOns` to createSubscriptionsWithAddOnsInternal. The specified business deduplication key and tenant scope bind the request summary and result using a unique record at the write layer. Reproduction results for identical keys and identical content; clear errors are returned for content conflicts.
  - T1。 By covering `SubscriptionResource.createSubscriptionWithAddOns` `entitlementsWithAddOns`, `entitlementDate`, `billingDate`, `isMigrated`, execute the following test cases. Concurrently retry the same key, then reuse that key with different content. Expected result. Concurrent retry only produces one side effect, and content conflicts are rejected.

#### F050

**`BundleResource.addBundleBlockingState`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → BundleResource.addBundleBlockingState · BundleResource.java 313"]
    n2["First execute subscriptionApi.getSubscriptionBundle(id, tenantContext) and assign the result to bundle. · BundleResource.java 323"]
    n1 --> n2
    n3["addBlockingState() · BundleResource.java 324"]
    n2 --> n3
    n4["Evidence ends at the call site · argument_or_parameter_type_unknown"]
    n3 -.-> n4
    n5["Return the call result directly · BundleResource.java 324"]
    n3 --> n5
    end
    subgraph d ["Current behavior and proposed design"]
    n6["Current behavior · POST request → BundleResource.addBundleBlockingState · BundleResource.java 313"]
    n7["Existing call · addBlockingState() · BundleResource.java 324"]
    n6 --> n7
    n8["Evidence ends at the call site · argument_or_parameter_type_unknown"]
    n7 -.-> n8
    n9["Return the call result directly · BundleResource.java 324"]
    n7 --> n9
    n10["Proposed change · Record the first result for retry handling"]
    n7 -.->|"Design rationale"| n10
    n11["Proposed Acceptance T1 · Concurrent Retry only produces one side effect; content conflicts are rejected."]
    n10 --> n11
    end
```

- `repo.qa.de71401386eb2a4401c8` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` ( rule 324 , entry 313 , context-1 323 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` (entry declaration 313, actual call 324, direct return 324).
- `repo.qa.2f86c80ce232d9f3eca1` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` ( rule 324 , entry 313 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` (entry declaration 313, actual call 324, direct return 324).
  Proposed change. Access boundary from `BundleResource.addBundleBlockingState` to addBlockingState. The specified business deduplication key and tenant scope bind the request summary and result using a unique record at the write layer. Reproduction results for identical keys and identical content; clear errors are returned for content conflicts.
  - T1。 By covering `BundleResource.addBundleBlockingState` `json`, `accountId`, `id`, `requestedDate`, execute the following test cases. Concurrently retry the same key, then reuse that key with different content. Expected result. Concurrent retry only produces one side effect, and content conflicts are rejected.

#### F051

**`SubscriptionResource.undoChangeSubscriptionPlan`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["PUT request → SubscriptionResource.undoChangeSubscriptionPlan · SubscriptionResource.java 481"]
    n2["First execute extractPluginProperties(pluginPropertiesString) and assign the result to pluginProperties. · SubscriptionResource.java 487"]
    n1 --> n2
    n3["First execute entitlementApi.getEntitlementForId(subscriptionId, false, context.createCallContextNoA… · SubscriptionResource.java 488"]
    n2 --> n3
    n4["current.undoChangePlan() · SubscriptionResource.java 489"]
    n3 --> n4
    n5["Evidence ends at the call site · receiver_source_missing"]
    n4 -.-> n5
    n6["HTTP 204 NO_CONTENT · SubscriptionResource.java 490"]
    n4 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.5ff613bda99bd1b926e8` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java` ( rule 489 , entry 481 , context-1 487 , context-2 488 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java` (entry declaration 481, actual call 489, subsequent return from the same method 490).

#### F052

**`BundleResource.pauseBundle`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["PUT request → BundleResource.pauseBundle · BundleResource.java 268"]
    n2["First execute extractPluginProperties(pluginPropertiesString) and assign the result to pluginProperties. · BundleResource.java 275"]
    n1 --> n2
    n3["First execute context.createCallContextNoAccountId(createdBy, reason, comment, request) and assign the result to callC… · BundleResource.java 276"]
    n2 --> n3
    n4["First execute toLocalDate(requestedDate) and assign the result to inputLocalDate. · BundleResource.java 277"]
    n3 --> n4
    n5["entitlementApi.pause() · BundleResource.java 278"]
    n4 --> n5
    n6["Static target DefaultEntitlementApi.pause · DefaultEntitlementApi.java 251"]
    n5 -.-> n6
    n7["HTTP 204 NO_CONTENT · BundleResource.java 279"]
    n5 -->|"If execution reaches this return"| n7
    end
```

- `repo.qa.88083210814819ebb88b` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` ( rule 278 , entry 268 , context-1 275 , context-2 276 , context-3 277 ). `entitlement/src/main/java/org/killbill/billing/entitlement/api/DefaultEntitlementApi.java`（call-target 251）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` (entry declaration 268, actual call 278, subsequent return from the same method 279). `entitlement/src/main/java/org/killbill/billing/entitlement/api/DefaultEntitlementApi.java` (static target declaration 251).

#### F053

**`SubscriptionResource.addSubscriptionBlockingState`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → SubscriptionResource.addSubscriptionBlockingState · SubscriptionResource.java 578"]
    n2["First execute entitlementApi.getEntitlementForId(id, false, tenantContext) and assign the result to entitlement. · SubscriptionResource.java 588"]
    n1 --> n2
    n3["addBlockingState() · SubscriptionResource.java 589"]
    n2 --> n3
    n4["Evidence ends at the call site · argument_or_parameter_type_unknown"]
    n3 -.-> n4
    n5["Return the call result directly · SubscriptionResource.java 589"]
    n3 --> n5
    end
```

- `repo.qa.515e6f0aff5737ad312a` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java` ( rule 589 , entry 578 , context-1 588 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java` (entry declaration 578, actual call 589, direct return 589).

#### F054

**`BundleResource.resumeBundle`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["PUT request → BundleResource.resumeBundle · BundleResource.java 291"]
    n2["First execute extractPluginProperties(pluginPropertiesString) and assign the result to pluginProperties. · BundleResource.java 298"]
    n1 --> n2
    n3["First execute context.createCallContextNoAccountId(createdBy, reason, comment, request) and assign the result to callC… · BundleResource.java 299"]
    n2 --> n3
    n4["First execute toLocalDate(requestedDate) and assign the result to inputLocalDate. · BundleResource.java 300"]
    n3 --> n4
    n5["entitlementApi.resume() · BundleResource.java 301"]
    n4 --> n5
    n6["Static target DefaultEntitlementApi.resume · DefaultEntitlementApi.java 260"]
    n5 -.-> n6
    n7["HTTP 204 NO_CONTENT · BundleResource.java 302"]
    n5 -->|"If execution reaches this return"| n7
    end
    subgraph d ["Current behavior and proposed design"]
    n8["Current behavior · PUT request → BundleResource.resumeBundle · BundleResource.java 291"]
    n9["Existing call · entitlementApi.resume() · BundleResource.java 301"]
    n8 --> n9
    n10["Static target DefaultEntitlementApi.resume · DefaultEntitlementApi.java 260"]
    n9 -.-> n10
    n11["HTTP 204 NO_CONTENT · BundleResource.java 302"]
    n9 -->|"If execution reaches this return"| n11
    n12["Proposed change · Introduce explicit execution time and scheduling status"]
    n9 -.->|"Design rationale"| n12
    n13["Proposed Acceptance T1 · Only one valid state transition occurs, and the returned status is consistent with the actual execution or cancellation."]
    n12 --> n13
    end
```

- `repo.qa.db8e986130d707680bae` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` ( rule 301 , entry 291 , context-1 298 , context-2 299 , context-3 300 ). `entitlement/src/main/java/org/killbill/billing/entitlement/api/DefaultEntitlementApi.java`（call-target 260）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` (entry declaration 291, actual call 301, subsequent return from the same method 302). `entitlement/src/main/java/org/killbill/billing/entitlement/api/DefaultEntitlementApi.java` (static target declaration 260).
- `repo.qa.94d30d6c7c5af361c92a` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` ( rule 301 , entry 291 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` (entry declaration 291, actual call 301, subsequent return from the same method 302). `entitlement/src/main/java/org/killbill/billing/entitlement/api/DefaultEntitlementApi.java` (static target declaration 260).
  Proposed change. Access boundary from `BundleResource.resumeBundle` to resume. Record business identifiers, target times, and states in the persistent scheduling layer. Execution and cancellation preempt the same record based on status comparison, results are queryable.
  - T1。 By covering `BundleResource.resumeBundle` `bundleId`, `inputLocalDate`, execute the following test cases. Concurrency requests are executed twice at the scheduling execution boundary, and cancellation is tested. Expected result. Only one valid state transition occurs, and the returned status is consistent with the actual execution or cancellation.

#### F055

**`SubscriptionResource.uncancelSubscriptionPlan`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["PUT request → SubscriptionResource.uncancelSubscriptionPlan · SubscriptionResource.java 461"]
    n2["First execute extractPluginProperties(pluginPropertiesString) and assign the result to pluginProperties. · SubscriptionResource.java 467"]
    n1 --> n2
    n3["First execute entitlementApi.getEntitlementForId(subscriptionId, false, context.createCallContextNoA… · SubscriptionResource.java 468"]
    n2 --> n3
    n4["current.uncancelEntitlement() · SubscriptionResource.java 469"]
    n3 --> n4
    n5["Evidence ends at the call site · receiver_source_missing"]
    n4 -.-> n5
    n6["HTTP 204 NO_CONTENT · SubscriptionResource.java 470"]
    n4 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.4a0ee34c98b5a6b84b29` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java` ( rule 469 , entry 461 , context-1 467 , context-2 468 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java` (entry declaration 461, actual call 469, subsequent return from the same method 470).

#### F056

**`BundleResource.transferBundle`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → BundleResource.transferBundle · BundleResource.java 426"]
    n2["First execute context.createCallContextNoAccountId(createdBy, reason, comment, request) and assign the result to callC… · BundleResource.java 455"]
    n1 --> n2
    n3["First execute subscriptionApi.getSubscriptionBundle(bundleId, callContext) and assign the result to bundle. · BundleResource.java 456"]
    n2 --> n3
    n4["First execute toLocalDate(requestedDate) and assign the result to inputLocalDate. · BundleResource.java 457"]
    n3 --> n4
    n5["entitlementApi.transferEntitlementsOverrideBillingPolicy() · BundleResource.java 459"]
    n4 --> n5
    n6["Evidence ends at the call site · receiver_source_missing"]
    n5 -.-> n6
    n7["Store the result in newBundleId"]
    n5 --> n7
    n8["Return uriBuilder.buildResponse (uriInfo, BundleResource.class, # 34; getBundle#34;, newBundl … · BundleResource.java 460"]
    n7 -->|"If execution reaches this return"| n8
    end
    subgraph d ["Current behavior and proposed design"]
    n9["Current behavior · POST request → BundleResource.transferBundle · BundleResource.java 426"]
    n10["Existing call · entitlementApi.transferEntitlementsOverrideBillingPolicy() · BundleResource.java 459"]
    n9 --> n10
    n11["Evidence ends at the call site · receiver_source_missing"]
    n10 -.-> n11
    n12["Store the result in newBundleId"]
    n10 --> n12
    n13["Return uriBuilder.buildResponse (uriInfo, BundleResource.class, # 34; getBundle#34;, newBundl … · BundleResource.java 460"]
    n12 -->|"If execution reaches this return"| n13
    n14["Proposed change · Record business audit using association identifiers"]
    n10 -.->|"Design rationale"| n14
    n15["Proposed Acceptance T1 · Successful operations can be traced to relevant audit fields via business identifiers, while failed operations have no successful records."]
    n14 --> n15
    end
```

- `repo.qa.fd45a34917bb09785fed` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` ( rule 459 , entry 426 , context-1 455 , context-2 456 , context-3 457 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` (entry declaration 426, actual call 459, subsequent return from the same method 460).
- `repo.qa.f73fbd2f647accf76131` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` ( rule 459 , entry 426 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` (entry declaration 426, actual call 459, subsequent return from the same method 460).
  Proposed change. Access boundary from `BundleResource.transferBundle` to transferEntitlementsOverrideBillingPolicy. Generate associated identifiers for changes; at the business change submission point, verified entities write the minimum necessary audit fields. Provide queries with the original entity permissions.
  - T1。 By covering `BundleResource.transferBundle` `accountId`, `externalKey`, `inputLocalDate`, `subExtKeys`, execute the following test cases. Submit one successful operation and cause the other operation to fail before submission. Expected result. Successful operations can be traced to relevant audit fields via business identifiers, while failed operations have no successful records.

#### F057

**`SubscriptionResource.getSubscriptionEventAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → SubscriptionResource.getSubscriptionEventAuditLogsWithHistory · SubscriptionResource.java 217"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · SubscriptionResource.java 219"]
    n1 --> n2
    n3["subscriptionApi.getSubscriptionEventAuditLogsWithHistoryForId() · SubscriptionResource.java 220"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · SubscriptionResource.java 221"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.5a4b4738eed414d2e41d` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java` ( rule 220 , entry 217 , context-1 219 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java` (entry declaration 217, actual call 220, subsequent return from the same method 221).

#### F058

**`BundleResource.getBundleAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → BundleResource.getBundleAuditLogsWithHistory · BundleResource.java 186"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · BundleResource.java 188"]
    n1 --> n2
    n3["subscriptionApi.getSubscriptionBundleAuditLogsWithHistoryForId() · BundleResource.java 189"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · BundleResource.java 190"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.5308efe761fc7049ddb9` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` ( rule 189 , entry 186 , context-1 188 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` (entry declaration 186, actual call 189, subsequent return from the same method 190).

#### F059

**`SubscriptionResource.getSubscriptionAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → SubscriptionResource.getSubscriptionAuditLogsWithHistory · SubscriptionResource.java 203"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · SubscriptionResource.java 205"]
    n1 --> n2
    n3["subscriptionApi.getSubscriptionAuditLogsWithHistoryForId() · SubscriptionResource.java 206"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · SubscriptionResource.java 207"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.f77631dd7e7df261798c` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java` ( rule 206 , entry 203 , context-1 205 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java` (entry declaration 203, actual call 206, subsequent return from the same method 207).

#### F060

**`BundleResource.getCustomFields`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → BundleResource.getCustomFields · BundleResource.java 336"]
    n2["super.getCustomFields() · BundleResource.java 339"]
    n1 --> n2
    n3["Static target JaxRsResourceBase.getCustomFields · JaxRsResourceBase.java 245"]
    n2 -.-> n3
    n4["Cited downstream statements final List#60 ; CustomField#62 ; fields = customFieldUserApi.getCustomFieldsFo … · JaxRsResourceBase.java 246"]
    n3 -.-> n4
    n5["Return the call result directly · BundleResource.java 339"]
    n2 --> n5
    end
    subgraph d ["Current behavior and proposed design"]
    n6["Current behavior · GET request → BundleResource.getCustomFields · BundleResource.java 336"]
    n7["Existing call · super.getCustomFields() · BundleResource.java 339"]
    n6 --> n7
    n8["Static target JaxRsResourceBase.getCustomFields · JaxRsResourceBase.java 245"]
    n7 -.-> n8
    n9["Return the call result directly · BundleResource.java 339"]
    n7 --> n9
    n10["Proposed change · When a hit occurs, optional query metadata is appended"]
    n7 -.->|"Design rationale"| n10
    n11["Proposed acceptance T1 · Default response retains the original structure. After enabling, when a hit occurs, it returns the original data and FOUND. Dependency failures keep the original status code and error body."]
    n10 --> n11
    end
```

- `repo.qa.97e344898484e3ea4cde` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` ( rule 339 , entry 336 , object-scope-1 528 – 531 ). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 245、downstream 246）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` (entry declaration 336, actual call 339, direct return 339). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java` (static target declaration 245).
- `repo.qa.6a134b5baaa0e508604f` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` ( rule 339 , entry 336 , object-scope-1 528 – 531 , lookup-flow 339 ). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 245、downstream 246）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` (entry declaration 336, actual call 339, direct return 339). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java` (static target declaration 245).
  Proposed change. Access boundary from `BundleResource.getCustomFields` to getCustomFields. The original response data is retained at the successful response assembly point, and metadata is generated based on the hit result of `super.getCustomFields(bundleId, auditMode, context.createTenantContextNoAccountId(request))`. `includeLookupMeta=true` returns the original data and `lookupMeta.matchState=FOUND`. The default response remains unchanged, and existing exceptions and error states are returned as before.
  - T1。 By covering `BundleResource.getCustomFields` `bundleId`, `auditMode`, execute the following test cases. Look up existing data using a default request and a request with `includeLookupMeta=true`, then simulate a dependency failure. Expected result. The default response keeps its original structure. After enabling, when a hit occurs, it returns the original data and `FOUND`. Dependency failures keep the original status code and error body.

#### F061

**`SubscriptionResource.getCustomFields`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → SubscriptionResource.getCustomFields · SubscriptionResource.java 931"]
    n2["super.getCustomFields() · SubscriptionResource.java 934"]
    n1 --> n2
    n3["Static target JaxRsResourceBase.getCustomFields · JaxRsResourceBase.java 245"]
    n2 -.-> n3
    n4["Cited downstream statements final List#60 ; CustomField#62 ; fields = customFieldUserApi.getCustomFieldsFo … · JaxRsResourceBase.java 246"]
    n3 -.-> n4
    n5["Return the call result directly · SubscriptionResource.java 934"]
    n2 --> n5
    end
```

- `repo.qa.ea131f35eea12f92b313` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java` ( rule 934 , entry 931 , object-scope-1 1040 – 1043 ). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 245、downstream 246）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java` (entry declaration 931, actual call 934, direct return 934). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java` (static target declaration 245).

#### F062

**`BundleResource.getTags`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → BundleResource.getTags · BundleResource.java 408"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · BundleResource.java 412"]
    n1 --> n2
    n3["First execute subscriptionApi.getSubscriptionBundle(bundleId, tenantContext) and assign the result to bundle. · BundleResource.java 413"]
    n2 --> n3
    n4["super.getTags() · BundleResource.java 414"]
    n3 --> n4
    n5["Static target JaxRsResourceBase.getTags · JaxRsResourceBase.java 201"]
    n4 -.-> n5
    n6["Cited downstream statements final List#60 ; Tag#62 ; tags = tagUserApi.getTagsForObject ( taggedObjectId , ge … · JaxRsResourceBase.java 202"]
    n5 -.-> n6
    n7["Return the call result directly · BundleResource.java 414"]
    n4 --> n7
    end
```

- `repo.qa.7bfe14c4a1190c60ff05` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` ( rule 414 , entry 408 , context-1 412 , context-2 413 , object-scope-1 528 – 531 ). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 201、downstream 202）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` (entry declaration 408, actual call 414, direct return 414). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java` (static target declaration 201).

#### F063

**`BundleResource.createBundleTags`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → BundleResource.createBundleTags · BundleResource.java 499"]
    n2["super.createTags() · BundleResource.java 506–507"]
    n1 --> n2
    n3["Static target JaxRsResourceBase.createTags · JaxRsResourceBase.java 224"]
    n2 -.-> n3
    n4["Cited downstream statement tagUserApi.addTags () · JaxRsResourceBase.java 229"]
    n3 -.-> n4
    n5["Return the call result directly · BundleResource.java 506–507"]
    n2 --> n5
    end
```

- `repo.qa.6d0d1e389572c87ec880` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` ( rule 506 – 507 , entry 499 , object-scope-1 528 – 531 ). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 224、downstream 229）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` (entry declaration 499, actual call 506 – 507, direct return 506 – 507). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java` (static target declaration 224).

#### F064

**`SubscriptionResource.getTags`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → SubscriptionResource.getTags · SubscriptionResource.java 997"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · SubscriptionResource.java 1001"]
    n1 --> n2
    n3["First execute subscriptionApi.getSubscriptionForEntitlementId(subscriptionId, false, tenantContext)，… · SubscriptionResource.java 1002"]
    n2 --> n3
    n4["super.getTags() · SubscriptionResource.java 1003"]
    n3 --> n4
    n5["Static target JaxRsResourceBase.getTags · JaxRsResourceBase.java 201"]
    n4 -.-> n5
    n6["Cited downstream statements final List#60 ; Tag#62 ; tags = tagUserApi.getTagsForObject ( taggedObjectId , ge … · JaxRsResourceBase.java 202"]
    n5 -.-> n6
    n7["Return the call result directly · SubscriptionResource.java 1003"]
    n4 --> n7
    end
```

- `repo.qa.10490e2885ac0c44a32c` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java` ( rule 1003 , entry 997 , context-1 1001 , context-2 1002 , object-scope-1 1040 – 1043 ). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 201、downstream 202）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java` (entry declaration 997, actual call 1003, direct return 1003). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java` (static target declaration 201).

#### F065

**`BundleResource.deleteBundleTags`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["DELETE request → BundleResource.deleteBundleTags · BundleResource.java 518"]
    n2["super.deleteTags() · BundleResource.java 524–525"]
    n1 --> n2
    n3["Static target JaxRsResourceBase.deleteTags · JaxRsResourceBase.java 238"]
    n2 -.-> n3
    n4["Cited downstream statement tagUserApi.removeTags () · JaxRsResourceBase.java 241"]
    n3 -.-> n4
    n5["Return the call result directly · BundleResource.java 524–525"]
    n2 --> n5
    end
```

- `repo.qa.67cb65ec2624c0d03513` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` ( rule 524 – 525 , entry 518 , object-scope-1 528 – 531 ). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 238、downstream 241）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java` (entry declaration 518, actual call 524 – 525, direct return 524 – 525). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java` (static target declaration 238).

<a name="catalog-and-billable-usage"></a>
### Catalog and billable usage

#### F066

**`UsageResource.recordUsage`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → UsageResource.recordUsage · UsageResource.java 111"]
    n2["First execute json.toSubscriptionUsageRecord() and assign the result to record. · UsageResource.java 143"]
    n1 --> n2
    n3["First execute context.createCallContextWithAccountId(entitlement.getAccountId(), createdBy, reason,… · UsageResource.java 145"]
    n2 --> n3
    n4["usageUserApi.recordRolledUpUsage() · UsageResource.java 146"]
    n3 --> n4
    n5["Static target DefaultUsageUserApi.recordRolledUpUsage · DefaultUsageUserApi.java 71"]
    n4 -.-> n5
    n6["HTTP 201 CREATED · UsageResource.java 147"]
    n4 -->|"If execution reaches this return"| n6
    end
    subgraph d ["Current behavior and proposed design"]
    n7["Current behavior · POST request → UsageResource.recordUsage · UsageResource.java 111"]
    n8["Existing call · usageUserApi.recordRolledUpUsage() · UsageResource.java 146"]
    n7 --> n8
    n9["Static target DefaultUsageUserApi.recordRolledUpUsage · DefaultUsageUserApi.java 71"]
    n8 -.-> n9
    n10["HTTP 201 CREATED · UsageResource.java 147"]
    n8 -->|"If execution reaches this return"| n10
    n11["Proposed change · Stable business order and replay rules"]
    n8 -.->|"Design rationale"| n11
    n12["Proposed acceptance T1 · Same objects are merged or deduplicated according to rules, while the other object is processed independently."]
    n11 --> n12
    end
```

- `repo.qa.940f4c1eeec42394b63b` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/UsageResource.java` ( rule 146 , entry 111 , context-1 136 – 140 , context-2 143 , context-3 145 ). `usage/src/main/java/org/killbill/billing/usage/api/user/DefaultUsageUserApi.java`（call-target 71）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/UsageResource.java` (entry declaration 111, actual call 146, subsequent return from the same method 147). `usage/src/main/java/org/killbill/billing/usage/api/user/DefaultUsageUserApi.java` (static target declaration 71).
- `repo.qa.393273b7e06e5949cd54` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/UsageResource.java` ( rule 146 , entry 111 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/UsageResource.java` (entry declaration 111, actual call 146, subsequent return from the same method 147). `usage/src/main/java/org/killbill/billing/usage/api/user/DefaultUsageUserApi.java` (static target declaration 71).
  Proposed change. Access boundary from `UsageResource.recordUsage` to recordRolledUpUsage. Between event reception and business calls, the processed sequence number or window record is stored using a business key, and then ignored, merged, or called within the same consistency boundary.
  - T1。 The following use cases are executed by covering `UsageResource.recordUsage` `record`. Interleave old and new events for the same object and replay one instance, while sending events from another object. Expected result. Objects are merged or deduplicated according to rules, while the other object is processed independently.

#### F067

**`CatalogResource.addSimplePlan`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → CatalogResource.addSimplePlan · CatalogResource.java 515"]
    n2["First execute context.createCallContextNoAccountId(createdBy, reason, comment, request) and assign the result to callC… · CatalogResource.java 521"]
    n1 --> n2
    n3["catalogUserApi.addSimplePlan() · CatalogResource.java 575"]
    n2 --> n3
    n4["Static target DefaultCatalogUserApi.addSimplePlan · DefaultCatalogUserApi.java 157"]
    n3 -.-> n4
    n5["Return uriBuilder.buildResponse (uriInfo, CatalogResource.class, null, null, request) · CatalogResource.java 576"]
    n3 -->|"If execution reaches this return"| n5
    end
    subgraph d ["Current behavior and proposed design"]
    n6["Current behavior · POST request → CatalogResource.addSimplePlan · CatalogResource.java 515"]
    n7["Existing call · catalogUserApi.addSimplePlan() · CatalogResource.java 575"]
    n6 --> n7
    n8["Static target DefaultCatalogUserApi.addSimplePlan · DefaultCatalogUserApi.java 157"]
    n7 -.-> n8
    n9["Return uriBuilder.buildResponse (uriInfo, CatalogResource.class, null, null, request) · CatalogResource.java 576"]
    n7 -->|"If execution reaches this return"| n9
    n10["Proposed change · Record the first result for retry handling"]
    n7 -.->|"Design rationale"| n10
    n11["Proposed Acceptance T1 · Concurrent Retry only produces one side effect; content conflicts are rejected."]
    n10 --> n11
    end
```

- `repo.qa.7779f822319d8679c179` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` ( rule 575 , entry 515 , context-1 521 ). `catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java`（call-target 157）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` (entry declaration 515, actual call 575, subsequent return from the same method 576). `catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java` (static target declaration 157).
- `repo.qa.a7650db798deb7dec579` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` ( rule 575 , entry 515 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` (entry declaration 515, actual call 575, subsequent return from the same method 576). `catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java` (static target declaration 157).
  Proposed change. Access boundary from `CatalogResource.addSimplePlan` to addSimplePlan. The specified business deduplication key and tenant scope bind the request summary and result using a unique record at the write layer. Reproduction results for identical keys and identical content; clear errors are returned for content conflicts.
  - T1。 The following use cases are executed by covering `CatalogResource.addSimplePlan` `desc`. Concurrently retry the same key, then reuse that key with different content. Expected result. Concurrent retry only produces one side effect, and content conflicts are rejected.

#### F068

**`CatalogResource.uploadCatalog`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → CatalogResource.uploadCatalogXmlOriginal · CatalogResource.java 215"]
    n2["First execute context.createCallContextNoAccountId(createdBy, reason, comment, request) and assign the result to callC… · CatalogResource.java 221"]
    n1 --> n2
    n3["catalogUserApi.uploadCatalog() · CatalogResource.java 222"]
    n2 --> n3
    n4["Static target DefaultCatalogUserApi.uploadCatalog · DefaultCatalogUserApi.java 108"]
    n3 -.-> n4
    n5["Return uriBuilder.buildResponse (uriInfo, CatalogResource.class, null, null, request) · CatalogResource.java 223"]
    n3 -->|"If execution reaches this return"| n5
    end
    subgraph d ["Current behavior and proposed design"]
    n6["Current behavior · POST request → CatalogResource.uploadCatalogXmlOriginal · CatalogResource.java 215"]
    n7["Existing call · catalogUserApi.uploadCatalog() · CatalogResource.java 222"]
    n6 --> n7
    n8["Static target DefaultCatalogUserApi.uploadCatalog · DefaultCatalogUserApi.java 108"]
    n7 -.-> n8
    n9["Return uriBuilder.buildResponse (uriInfo, CatalogResource.class, null, null, request) · CatalogResource.java 223"]
    n7 -->|"If execution reaches this return"| n9
    n10["Proposed change · Compare with expected version or state"]
    n7 -.->|"Design rationale"| n10
    n11["Proposed Acceptance T1 · The first successful modification expired the prerequisite condition of another request, and the expired request was not written."]
    n10 --> n11
    end
```

- `repo.qa.af560c964e852514a36e` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` ( rule 222 , entry 215 , context-1 221 ). `catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java`（call-target 108）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` (entry declaration 215, actual call 222, subsequent return from the same method 223). `catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java` (static target declaration 108).
- `repo.qa.89e02d2533f2e9e3df11` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` ( rule 222 , entry 215 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` (entry declaration 215, actual call 222, subsequent return from the same method 223). `catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java` (static target declaration 108).
  Proposed change. Access boundary from `CatalogResource.uploadCatalogXmlOriginal` to uploadCatalog. Use the expected state as an explicit precondition, and write after atomically comparing within a service transaction with change permissions. Conflict returns the current version and stable error code.
  - T1。 The following use cases are executed by covering `CatalogResource.uploadCatalogXmlOriginal` `catalogXML`. Two clients concurrently modify after reading the same state. Expected result. The first successful modification expired the precondition of another request, and the expired requests were not written.

#### F069

**`CatalogResource.validateCatalog`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → CatalogResource.validateCatalogXml · CatalogResource.java 253"]
    n2["First execute context.createCallContextNoAccountId(createdBy, reason, comment, request) and assign the result to callC… · CatalogResource.java 259"]
    n1 --> n2
    n3["catalogUserApi.validateCatalog() · CatalogResource.java 260"]
    n2 --> n3
    n4["Static target DefaultCatalogUserApi.validateCatalog · DefaultCatalogUserApi.java 130"]
    n3 -.-> n4
    n5["Referenced downstream statement final ValidationErrors errors = validateCatalogInternal ( catalogXML , i … · DefaultCatalogUserApi.java 132"]
    n4 -.-> n5
    n6["Store the result in catalogValidation"]
    n3 --> n6
    n7["HTTP 200 OK · CatalogResource.java 262"]
    n6 -->|"If execution reaches this return"| n7
    end
    subgraph d ["Current behavior and proposed design"]
    n8["Current behavior · POST request → CatalogResource.validateCatalogXml · CatalogResource.java 253"]
    n9["Existing call · catalogUserApi.validateCatalog() · CatalogResource.java 260"]
    n8 --> n9
    n10["Static target DefaultCatalogUserApi.validateCatalog · DefaultCatalogUserApi.java 130"]
    n9 -.-> n10
    n11["Store the result in catalogValidation"]
    n9 --> n11
    n12["HTTP 200 OK · CatalogResource.java 262"]
    n11 -->|"If execution reaches this return"| n12
    n13["Proposed change · Add optional diagnostics for rejection paths"]
    n9 -.->|"Design rationale"| n13
    n14["Proposed Acceptance T1 · Diagnose distinguishable root causes; the default client still receives the status code and format under the current contract."]
    n13 --> n14
    end
```

- `repo.qa.7e388f74b0c7a20a58ca` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` ( rule 260 , entry 253 , context-1 259 ). `catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java`（call-target 130、downstream 132）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` (entry declaration 253, actual call 260, subsequent return from the same method 262). `catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java` (static target declaration 130).
- `repo.qa.0309744014a0ba281f55` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` ( rule 260 , entry 253 ). `catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java`（call-target 130、downstream 132）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` (entry declaration 253, actual call 260, subsequent return from the same method 262). `catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java` (static target declaration 130).
  Proposed change. Access boundary from `CatalogResource.validateCatalogXml` to validateCatalog. Retain structured failure types at existing checksum dependency invocation boundaries, and negotiate output stable fields and rule codes at the response mapping.
  - T1。 The following use cases are executed by covering `CatalogResource.validateCatalogXml` `catalogXML`. Trigger the two failures separately and request the default and diagnostic representations. Expected result. Diagnostics can distinguish root causes; by default, the client still receives the status code and format under the current contract.

#### F070

**`CatalogResource.deleteCatalog`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["DELETE request → CatalogResource.deleteCatalog · CatalogResource.java 582"]
    n2["First execute context.createCallContextNoAccountId(createdBy, reason, comment, request) and assign the result to callC… · CatalogResource.java 587"]
    n1 --> n2
    n3["catalogUserApi.deleteCatalog() · CatalogResource.java 588"]
    n2 --> n3
    n4["Static target DefaultCatalogUserApi.deleteCatalog · DefaultCatalogUserApi.java 175"]
    n3 -.-> n4
    n5["HTTP 204 NO_CONTENT · CatalogResource.java 589"]
    n3 -->|"If execution reaches this return"| n5
    end
```

- `repo.qa.fc9ef734d65cfe0af795` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` ( rule 588 , entry 582 , context-1 587 ). `catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java`（call-target 175）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` (entry declaration 582, actual call 588, subsequent return from the same method 589). `catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java` (static target declaration 175).

#### F071

**`CatalogResource.getPriceListForSubscriptionAndDate`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → CatalogResource.getPriceListForSubscriptionAndDate · CatalogResource.java 463"]
    n2["First execute getLastEventBeforeDate(subscriptionId, requestedDateString, request) and assign the result to lastEventB… · CatalogResource.java 468"]
    n1 --> n2
    n3{"(lastEventBeforeRequestedDate == null) · CatalogResource.java 469"}
    n2 --> n3
    n4["HTTP 400 BAD_REQUEST · CatalogResource.java 470"]
    n3 -->|"Condition is true"| n4
    n5["lastEventBeforeRequestedDate.getNextPriceList() · CatalogResource.java 473"]
    n3 -->|"Condition is false"| n5
    n6["Evidence ends at the call site · receiver_source_missing"]
    n5 -.-> n6
    n7["Store the result in priceList"]
    n5 --> n7
    n8["HTTP 200 OK · CatalogResource.java 480"]
    n7 -->|"If execution reaches this return"| n8
    end
```

- `repo.qa.a179cfe41dda6978aa87` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` ( rule 473 , entry 463 , context-1 468 , context-2 469 – 471 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` (entry statement 463, judgment 469, early termination 470, actual invocation 473, subsequent return from the same method 480).

#### F072

**`UsageResource.getAllUsage`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → UsageResource.getAllUsage · UsageResource.java 194"]
    n2{"(startDate == null #124;#124; endDate == null) · UsageResource.java 200"}
    n1 --> n2
    n3["HTTP 400 BAD_REQUEST · UsageResource.java 201"]
    n2 -->|"Condition is true"| n3
    n4["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · UsageResource.java 203"]
    n2 -->|"Condition is false"| n4
    n5["First execute extractPluginProperties(pluginPropertiesString) and assign the result to pluginProperties. · UsageResource.java 204"]
    n4 --> n5
    n6["First execute List.of(usageStartDate, usageEndDate) and assign the result to startEndDate. · UsageResource.java 210"]
    n5 --> n6
    n7["usageUserApi.getAllUsageForSubscription() · UsageResource.java 211"]
    n6 --> n7
    n8["Static target DefaultUsageUserApi.getAllUsageForSubscription · DefaultUsageUserApi.java 111"]
    n7 -.-> n8
    n9["Store the result in usage"]
    n7 --> n9
    n10["HTTP 200 OK · UsageResource.java 213"]
    n9 -->|"If execution reaches this return"| n10
    end
    subgraph d ["Current behavior and proposed design"]
    n11["Current behavior · GET request → UsageResource.getAllUsage · UsageResource.java 194"]
    n12["Existing call · usageUserApi.getAllUsageForSubscription() · UsageResource.java 211"]
    n11 --> n12
    n13["Static target DefaultUsageUserApi.getAllUsageForSubscription · DefaultUsageUserApi.java 111"]
    n12 -.-> n13
    n14["Store the result in usage"]
    n12 --> n14
    n15["HTTP 200 OK · UsageResource.java 213"]
    n14 -->|"If execution reaches this return"| n15
    n16["Proposed change · Generate a comparable reconciliation result"]
    n12 -.->|"Design rationale"| n16
    n17["Proposed Acceptance T1 · Result distinction: normal total, allowable differences and missing details, retaining input values."]
    n16 --> n17
    end
```

- `repo.qa.6a5b3a28f091dc477e0d` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/UsageResource.java` ( rule 211 , entry 194 , context-1 203 , context-2 204 , context-3 210 ). `usage/src/main/java/org/killbill/billing/usage/api/user/DefaultUsageUserApi.java`（call-target 111）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/UsageResource.java` (entry statement 194, judgment 200, early termination 201, actual invocation 211, subsequent return from the same method 213). `usage/src/main/java/org/killbill/billing/usage/api/user/DefaultUsageUserApi.java` (static target declaration 111).
- `repo.qa.57a18fef6a2e48bea45e` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/UsageResource.java` ( rule 211 , entry 194 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/UsageResource.java` (entry declaration 194, actual call 211, subsequent return from the same method 213). `usage/src/main/java/org/killbill/billing/usage/api/user/DefaultUsageUserApi.java` (static target declaration 111).
  Proposed change. Access boundary from `UsageResource.getAllUsage` to getAllUsageForSubscription. Aggregate details by stable business dimension, calculate total and difference from the same version. Report inconsistencies, missing details, and zero values separately before writing or responding.
  - T1。 By covering `UsageResource.getAllUsage` `subscriptionId`, `startEndDate`, execute the following test cases. Construct examples for Match Details, Rounding Bounds, and Missing Details, respectively. Expected result. Results distinction: normal, total; allowable differences and missing details, with input values retained.

#### F073

**`CatalogResource.getAvailableBasePlans`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → CatalogResource.getAvailableBasePlans · CatalogResource.java 361"]
    n2["First execute catalogUserApi.getCurrentCatalog(catalogName, tenantContext) and assign the result to catalog. · CatalogResource.java 367"]
    n1 --> n2
    n3{"(catalog == null #124;#124; catalog.getAvailableBasePlanListings() == null) · CatalogResource.java 368"}
    n2 --> n3
    n4["HTTP 200 , empty list · CatalogResource.java 369"]
    n3 -->|"Condition is true"| n4
    n5["catalog.getAvailableBasePlanListings() · CatalogResource.java 371"]
    n3 -->|"Condition is false"| n5
    n6["Evidence ends at the call site · receiver_source_missing"]
    n5 -.-> n6
    n7["Store the result in listings"]
    n5 --> n7
    n8["HTTP 200 OK · CatalogResource.java 376"]
    n7 -->|"If execution reaches this return"| n8
    end
    subgraph d ["Current behavior and proposed design"]
    n9["Current behavior · GET request → CatalogResource.getAvailableBasePlans · CatalogResource.java 361"]
    n10{"Existing judgment · (catalog == null #124;#124; catalog.getAvailableBasePlanListings() == null) · CatalogResource.java 368–370"}
    n9 --> n10
    n11["Existing result · HTTP 200 , empty list · CatalogResource.java 369"]
    n10 -->|"Condition is true"| n11
    n12["Existing follow-up · final List#60;Listing#62; listings = catalog.getAvailableBasePlanListings(); · CatalogResource.java 371"]
    n10 -->|"Condition is false"| n12
    n13["Proposed change · Optional return items and result count"]
    n10 -.->|"Design rationale"| n13
    n14["Proposed acceptance T1 · both return 200 , response bodies are [] and {# 34 ; items#34 ;:[],# 34 ; returnedCount#34 ;: 0 }."]
    n13 --> n14
    n15["Proposed acceptance T2 · When encapsulation is enabled, the count equals the length of items and the entry order is consistent. Exceptions continue to propagate along the original error path."]
    n13 --> n15
    end
```

- `repo.qa.ec0264a61a85a959b184` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` ( rule 371 , entry 361 , context-1 367 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` (entry statement 361, judgment 368, early termination 369, actual invocation 371, subsequent return from the same method 376).
- `repo.qa.0a9c4b8fe5df66559d14` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` ( rule 368 – 370 , entry-context 361 – 376 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` (entry declaration 361, original rule branch 368 – 370, original branch result 369, statement after the original branch 371).
  Proposed change. After `CatalogResource.getAvailableBasePlans` completes query and list transformation, unify the construction into a successful response, so that the empty results returned prematurely also undergo this response construction. `includeCount=true` Fill with the length of the final list `returnedCount` . Directly serialize the list by default or when it is `false`.
  - T1。 Request an empty result using the default parameters and `includeCount=true`. Expected result. Both return 200, with response bodies being `[]` and `{"items":[],"returnedCount":0}`.
  - T2。 Query at least one result, then simulate a query dependency that throws an exception. Expected result. When encapsulation is enabled, the quantity equals the length of `items` and the entries are in consistent order. Exceptions continue to propagate along the original error path.

#### F074

**`UsageResource.getUsage`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → UsageResource.getUsage · UsageResource.java 167"]
    n2{"(startDate == null #124;#124; endDate == null) · UsageResource.java 173"}
    n1 --> n2
    n3["HTTP 400 BAD_REQUEST · UsageResource.java 174"]
    n2 -->|"Condition is true"| n3
    n4["First execute extractPluginProperties(pluginPropertiesString) and assign the result to pluginProperties. · UsageResource.java 177"]
    n2 -->|"Condition is false"| n4
    n5["First execute DATE_TIME_FORMATTER.parseDateTime(startDate) and assign the result to usageStartDate. · UsageResource.java 179"]
    n4 --> n5
    n6["First execute DATE_TIME_FORMATTER.parseDateTime(endDate) and assign the result to usageEndDate. · UsageResource.java 180"]
    n5 --> n6
    n7["usageUserApi.getUsageForSubscription() · UsageResource.java 182"]
    n6 --> n7
    n8["Static target DefaultUsageUserApi.getUsageForSubscription · DefaultUsageUserApi.java 95"]
    n7 -.-> n8
    n9["Store the result in usage"]
    n7 --> n9
    n10["HTTP 200 OK · UsageResource.java 184"]
    n9 -->|"If execution reaches this return"| n10
    end
```

- `repo.qa.d2614aba39af913c8d8a` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/UsageResource.java` ( rule 182 , entry 167 , context-1 177 , context-2 179 , context-3 180 ). `usage/src/main/java/org/killbill/billing/usage/api/user/DefaultUsageUserApi.java`（call-target 95）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/UsageResource.java` (entry statement 167, judgment 173, early termination 174, actual invocation 182, subsequent return from the same method 184). `usage/src/main/java/org/killbill/billing/usage/api/user/DefaultUsageUserApi.java` (static target declaration 95).

#### F075

**`CatalogResource.getCatalog`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → CatalogResource.getCatalogXmlOriginal · CatalogResource.java 148"]
    n2["catalogUserApi.getCatalog() · CatalogResource.java 159"]
    n1 --> n2
    n3["Static target DefaultCatalogUserApi.getCatalog · DefaultCatalogUserApi.java 90"]
    n2 -.-> n3
    n4["Store the result in versionedcatalog"]
    n2 --> n4
    n5["HTTP 200 OK · CatalogResource.java 193–195"]
    n4 -->|"If execution reaches this return"| n5
    end
    subgraph d ["Current behavior and proposed design"]
    n6["Current behavior · GET request → CatalogResource.getCatalogXmlOriginal · CatalogResource.java 148"]
    n7["Existing call · catalogUserApi.getCatalog() · CatalogResource.java 159"]
    n6 --> n7
    n8["Static target DefaultCatalogUserApi.getCatalog · DefaultCatalogUserApi.java 90"]
    n7 -.-> n8
    n9["Store the result in versionedcatalog"]
    n7 --> n9
    n10["HTTP 200 OK · CatalogResource.java 193–195"]
    n9 -->|"If execution reaches this return"| n10
    n11["Existing variants · CatalogResource.getCatalogJson → getCatalog() · CatalogResource.java 281–293"]
    n11 -.->|"Variants of the same rule"| n7
    n12["Proposed change · When a hit occurs, optional query metadata is appended"]
    n7 -.->|"Design rationale"| n12
    n13["Proposed acceptance T1 · Default response retains the original structure. After enabling, when a hit occurs, it returns the original data and FOUND. Dependency failures keep the original status code and error body."]
    n12 --> n13
    n14["Proposed acceptance T2 · Default response retains the original structure. After enabling, when a hit occurs, it returns the original data and FOUND. Dependency failures keep the original status code and error body."]
    n12 --> n14
    end
```

- `repo.qa.44b7c0171fdfbfa1de93` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` ( rule 159 , entry 148 ). `catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java`（call-target 90）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` (entry declaration 148, actual call 159, subsequent return from the same method 193 – 195). `catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java` (static target declaration 90).
- `repo.qa.3a784ab8c298c94e8491` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` ( rule 159 , entry 148 , variant-1 281 – 293 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` (entry declaration 148, actual call 159, subsequent return from the same method 193 – 195). `catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java` (static target declaration 90).
  Proposed change. Access boundary from `CatalogResource.getCatalogXmlOriginal` to getCatalog. The original response data is retained at the successful response assembly point, and metadata is generated based on the hit result of `versionedcatalog`. `includeLookupMeta=true` returns the original data and `lookupMeta.matchState=FOUND`. The default response remains unchanged, and existing exceptions and error states are returned as before.
  - T1。 The following use cases are executed by covering `CatalogResource.getCatalogXmlOriginal` `catalogName`. Look up existing data using a default request and a request with `includeLookupMeta=true`, then simulate a dependency failure. Expected result. The default response keeps its original structure. After enabling, when a hit occurs, it returns the original data and `FOUND`. Dependency failures keep the original status code and error body.
  - T2。 For the same business object, first use `catalogName` from `CatalogResource.getCatalogXmlOriginal`, then re-run the above test case using `catalogName` from `CatalogResource.getCatalogJson`. Expected result. The default response keeps its original structure. After enabling, when a hit occurs, it returns the original data and `FOUND`. Dependency failures keep the original status code and error body.

#### F076

**`CatalogResource.getPlanForSubscriptionAndDate`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → CatalogResource.getPlanForSubscriptionAndDate · CatalogResource.java 385"]
    n2["First execute getLastEventBeforeDate(subscriptionId, requestedDateString, request) and assign the result to lastEventB… · CatalogResource.java 390"]
    n1 --> n2
    n3{"(lastEventBeforeRequestedDate == null) · CatalogResource.java 391"}
    n2 --> n3
    n4["HTTP 400 BAD_REQUEST · CatalogResource.java 392"]
    n3 -->|"Condition is true"| n4
    n5["lastEventBeforeRequestedDate.getNextPlan() · CatalogResource.java 395"]
    n3 -->|"Condition is false"| n5
    n6["Evidence ends at the call site · receiver_source_missing"]
    n5 -.-> n6
    n7["Store the result in plan"]
    n5 --> n7
    n8["HTTP 200 OK · CatalogResource.java 402"]
    n7 -->|"If execution reaches this return"| n8
    end
    subgraph d ["Current behavior and proposed design"]
    n9["Current behavior · GET request → CatalogResource.getPlanForSubscriptionAndDate · CatalogResource.java 385"]
    n10{"Existing judgment · (lastEventBeforeRequestedDate == null) · CatalogResource.java 391–393"}
    n9 --> n10
    n11["Existing results · HTTP 400 BAD_REQUEST · CatalogResource.java 392"]
    n10 -->|"Condition is true"| n11
    n12["Existing follow-up · final Plan plan = lastEventBeforeRequestedDate.getNextPlan(); · CatalogResource.java 395"]
    n10 -->|"Condition is false"| n12
    n13["Proposed change · Original 400 branch follows Accept selection diagnostic representation"]
    n10 -.->|"Design rationale"| n13
    n14["Proposed acceptance T1 · both returns 400. The default request uses the original response; negotiation requests receive error codes and field names."]
    n13 --> n14
    n15["Proposed acceptance T2 · Request to continue on the original business path."]
    n13 --> n15
    end
```

- `repo.qa.c4048c062df572bae099` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` ( rule 395 , entry 385 , context-1 390 , context-2 391 – 393 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` (entry statement 385, judgment 391, early termination 392, actual invocation 395, subsequent return from the same method 402).
- `repo.qa.a733a0e0bba432581097` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` ( rule 391 – 393 , entry-context 385 – 393 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` (entry declaration 385, original rule branch 391 – 393, original branch result 392, statement after the original branch 395).
  Proposed change. Check in `CatalogResource.getPlanForSubscriptionAndDate`'s original 400 branch `Accept`. When the client explicitly accepts `application/problem+json`, a diagnosis with a stable error code is constructed; otherwise, the original response is returned.
  - T1。 Use the default representation and `Accept: application/problem+json` to trigger rejection. Expected result. Both return 400. The default request uses the original response; negotiation requests receive error codes and field names.
  - T2。 Send valid requests that do not meet hit rejection conditions. Expected result. Continue the request along the original business path.

#### F077

**`CatalogResource.getPhaseForSubscriptionAndDate`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → CatalogResource.getPhaseForSubscriptionAndDate · CatalogResource.java 411"]
    n2["First execute getLastEventBeforeDate(subscriptionId, requestedDateString, request) and assign the result to lastEventB… · CatalogResource.java 416"]
    n1 --> n2
    n3{"(lastEventBeforeRequestedDate == null) · CatalogResource.java 417"}
    n2 --> n3
    n4["HTTP 400 BAD_REQUEST · CatalogResource.java 418"]
    n3 -->|"Condition is true"| n4
    n5["lastEventBeforeRequestedDate.getNextPhase() · CatalogResource.java 421"]
    n3 -->|"Condition is false"| n5
    n6["Evidence ends at the call site · receiver_source_missing"]
    n5 -.-> n6
    n7["Store the result in phase"]
    n5 --> n7
    n8["HTTP 200 OK · CatalogResource.java 428"]
    n7 -->|"If execution reaches this return"| n8
    end
```

- `repo.qa.4930a6542d8998c807e8` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` ( rule 421 , entry 411 , context-1 416 , context-2 417 – 419 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` (entry statement 411, judgment 417, early termination 418, actual invocation 421, subsequent return from the same method 428).

#### F078

**`CatalogResource.getProductForSubscriptionAndDate`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → CatalogResource.getProductForSubscriptionAndDate · CatalogResource.java 437"]
    n2["First execute getLastEventBeforeDate(subscriptionId, requestedDateString, request) and assign the result to lastEventB… · CatalogResource.java 442"]
    n1 --> n2
    n3{"(lastEventBeforeRequestedDate == null) · CatalogResource.java 443"}
    n2 --> n3
    n4["HTTP 400 BAD_REQUEST · CatalogResource.java 444"]
    n3 -->|"Condition is true"| n4
    n5["lastEventBeforeRequestedDate.getNextProduct() · CatalogResource.java 447"]
    n3 -->|"Condition is false"| n5
    n6["Evidence ends at the call site · receiver_source_missing"]
    n5 -.-> n6
    n7["Store the result in product"]
    n5 --> n7
    n8["HTTP 200 OK · CatalogResource.java 454"]
    n7 -->|"If execution reaches this return"| n8
    end
```

- `repo.qa.2377c36293e37c32ebf8` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` ( rule 447 , entry 437 , context-1 442 , context-2 443 – 445 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java` (entry statement 437, judgment 443, early termination 444, actual invocation 447, subsequent return from the same method 454).

<a name="invoice-payments-and-credits"></a>
### Invoice payments and credits

#### F079

**`InvoiceResource.createMigrationInvoice`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → InvoiceResource.createMigrationInvoice · InvoiceResource.java 425"]
    n2["First execute context.createCallContextWithAccountId(accountId, createdBy, reason, comment, request)… · InvoiceResource.java 433"]
    n1 --> n2
    n3["First execute validateSanitizeAndTranformInputItems(account.getCurrency(), items) and assign the result to sanitizedIn… · InvoiceResource.java 436"]
    n2 --> n3
    n4["First execute toLocalDateDefaultToday(account, targetDate, callContext) and assign the result to resolvedTargetDate. · InvoiceResource.java 437"]
    n3 --> n4
    n5["invoiceApi.createMigrationInvoice() · InvoiceResource.java 438"]
    n4 --> n5
    n6["Static target DefaultInvoiceUserApi.createMigrationInvoice · DefaultInvoiceUserApi.java 503"]
    n5 -.-> n6
    n7["Store the result in invoiceId"]
    n5 --> n7
    n8["Return uriBuilder.buildResponse (uriInfo, InvoiceResource.class, # 34; getInvoice#34;, invoic … · InvoiceResource.java 439"]
    n7 -->|"If execution reaches this return"| n8
    end
    subgraph d ["Current behavior and proposed design"]
    n9["Current behavior · POST request → InvoiceResource.createMigrationInvoice · InvoiceResource.java 425"]
    n10["Existing call · invoiceApi.createMigrationInvoice() · InvoiceResource.java 438"]
    n9 --> n10
    n11["Static target DefaultInvoiceUserApi.createMigrationInvoice · DefaultInvoiceUserApi.java 503"]
    n10 -.-> n11
    n12["Store the result in invoiceId"]
    n10 --> n12
    n13["Return uriBuilder.buildResponse (uriInfo, InvoiceResource.class, # 34; getInvoice#34;, invoic … · InvoiceResource.java 439"]
    n12 -->|"If execution reaches this return"| n13
    n14["Proposed change · Record the first result for retry handling"]
    n10 -.->|"Design rationale"| n14
    n15["Proposed Acceptance T1 · Concurrent Retry only produces one side effect; content conflicts are rejected."]
    n14 --> n15
    end
```

- `repo.qa.9faa7d57cc7b8f14811e` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` ( rule 438 , entry 425 , context-1 433 , context-2 436 , context-3 437 ). `invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（call-target 503）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` (entry declaration 425, actual call 438, subsequent return from the same method 439). `invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java` (static target declaration 503).
- `repo.qa.d24cd7ffd7bac3e4078c` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` ( rule 438 , entry 425 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` (entry declaration 425, actual call 438, subsequent return from the same method 439). `invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java` (static target declaration 503).
  Proposed change. Access boundary from `InvoiceResource.createMigrationInvoice` to createMigrationInvoice. The specified business deduplication key and tenant scope bind the request summary and result using a unique record at the write layer. Reproduction results for identical keys and identical content; clear errors are returned for content conflicts.
  - T1。 By covering `InvoiceResource.createMigrationInvoice` `accountId`, `resolvedTargetDate`, `sanitizedInvoiceItems`, execute the following test cases. Concurrently retry the same key, then reuse that key with different content. Expected result. Concurrent retry only produces one side effect, and content conflicts are rejected.

#### F080

**`InvoicePaymentResource.createChargebackReversal`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → InvoicePaymentResource.createChargebackReversal · InvoicePaymentResource.java 299"]
    n2["First execute paymentApi.getPayment(paymentId, false, false, Collections.emptyList(), callContextNoA… · InvoicePaymentResource.java 311"]
    n1 --> n2
    n3["First execute accountUserApi.getAccountById(payment.getAccountId(), callContextNoAccountId) and assign the result to a… · InvoicePaymentResource.java 312"]
    n2 --> n3
    n4["First execute context.createCallContextWithAccountId(account.getId(), createdBy, reason, comment, re… · InvoicePaymentResource.java 313"]
    n3 --> n4
    n5["invoicePaymentApi.createChargebackReversalForInvoicePayment() · InvoicePaymentResource.java 315–321"]
    n4 --> n5
    n6["Evidence ends at the call site · receiver_source_missing"]
    n5 -.-> n6
    n7["Return uriBuilder.buildResponse (uriInfo, InvoicePaymentResource.class, # 34; getInvoicePa … · InvoicePaymentResource.java 322"]
    n5 -->|"If execution reaches this return"| n7
    end
```

- `repo.qa.888121d85adcc792e3cd` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java` ( rule 315 – 321 , entry 299 , context-1 311 , context-2 312 , context-3 313 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java` (entry declaration 299, actual call 315 – 321, subsequent return at the same method 322).

#### F081

**`CreditResource.createCredits`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → CreditResource.createCredits · CreditResource.java 120"]
    n2["First execute accountUserApi.getAccountById(json.get(0).getAccountId(), callContext) and assign the result to account. · CreditResource.java 136"]
    n1 --> n2
    n3["First execute Objects.requireNonNullElse(toLocalDate(requestedDateTimeString), new LocalDate(callCon… · CreditResource.java 137"]
    n2 --> n3
    n4["First execute validateSanitizeAndTranformInputItems(account.getCurrency(), json) and assign the result to inputItems. · CreditResource.java 139"]
    n3 --> n4
    n5["invoiceUserApi.insertCredits() · CreditResource.java 141"]
    n4 --> n5
    n6["Evidence ends at the call site · receiver_source_missing"]
    n5 -.-> n6
    n7["Store the result in createdCredits"]
    n5 --> n7
    n8["HTTP 200 OK · CreditResource.java 146"]
    n7 -->|"If execution reaches this return"| n8
    end
```

- `repo.qa.1323b2d5349828052e51` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CreditResource.java` ( rule 141 , entry 120 , context-1 136 , context-2 137 , context-3 139 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CreditResource.java` (entry declaration 120, actual call 141, subsequent return from the same method 146).

#### F082

**`InvoiceResource.createExternalCharges`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → InvoiceResource.createExternalCharges · InvoiceResource.java 595"]
    n2["First execute accountUserApi.getAccountById(accountId, callContext) and assign the result to account. · InvoiceResource.java 608"]
    n1 --> n2
    n3["First execute validateSanitizeAndTranformInputItems (account.getCurrency(), externalChargesJson), bind the result to …. · InvoiceResource.java 609"]
    n2 --> n3
    n4["First execute toLocalDateDefaultToday(account, requestedDateTimeString, callContext) and assign the result to requeste… · InvoiceResource.java 612"]
    n3 --> n4
    n5["invoiceApi.insertExternalCharges() · InvoiceResource.java 613"]
    n4 --> n5
    n6["Evidence ends at the call site · receiver_source_missing"]
    n5 -.-> n6
    n7["Store the result in createdExternalCharges"]
    n5 --> n7
    n8["HTTP 200 OK · InvoiceResource.java 619"]
    n7 -->|"If execution reaches this return"| n8
    end
```

- `repo.qa.ee7f94d8c9e4f09e5e11` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` ( rule 613 , entry 595 , context-1 608 , context-2 609 , context-3 612 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` (entry declaration 595, actual call 613, subsequent return from the same method 619).

#### F083

**`InvoicePaymentResource.createChargeback`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → InvoicePaymentResource.createChargeback · InvoicePaymentResource.java 261"]
    n2["First execute paymentApi.getPayment(paymentId, false, false, Collections.emptyList(), callContextNoA… · InvoicePaymentResource.java 273"]
    n1 --> n2
    n3["First execute accountUserApi.getAccountById(payment.getAccountId(), callContextNoAccountId) and assign the result to a… · InvoicePaymentResource.java 274"]
    n2 --> n3
    n4["First execute context.createCallContextWithAccountId(account.getId(), createdBy, reason, comment, re… · InvoicePaymentResource.java 275"]
    n3 --> n4
    n5["invoicePaymentApi.createChargebackForInvoicePayment() · InvoicePaymentResource.java 278–286"]
    n4 --> n5
    n6["Evidence ends at the call site · receiver_source_missing"]
    n5 -.-> n6
    n7["Return uriBuilder.buildResponse (uriInfo, InvoicePaymentResource.class, # 34; getInvoicePa … · InvoicePaymentResource.java 287"]
    n5 -->|"If execution reaches this return"| n7
    end
```

- `repo.qa.00380e59616928ff2b3e` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java` ( rule 278 – 286 , entry 261 , context-1 273 , context-2 274 , context-3 275 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java` (entry declaration 261, actual call 278 – 286, subsequent return at the same method 287).

#### F084

**`InvoiceResource.createTaxItems`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → InvoiceResource.createTaxItems · InvoiceResource.java 630"]
    n2["First execute accountUserApi.getAccountById(accountId, callContext) and assign the result to account. · InvoiceResource.java 646"]
    n1 --> n2
    n3["First execute validateSanitizeAndTranformInputItems(account.getCurrency(), taxItemJson) and assign the result to sanit… · InvoiceResource.java 647"]
    n2 --> n3
    n4["First execute toLocalDateDefaultToday(account, requestedDateTimeString, callContext) and assign the result to requeste… · InvoiceResource.java 649"]
    n3 --> n4
    n5["invoiceApi.insertTaxItems() · InvoiceResource.java 650"]
    n4 --> n5
    n6["Evidence ends at the call site · receiver_source_missing"]
    n5 -.-> n6
    n7["Store the result in createdTaxItems"]
    n5 --> n7
    n8["HTTP 200 OK · InvoiceResource.java 656"]
    n7 -->|"If execution reaches this return"| n8
    end
    subgraph d ["Current behavior and proposed design"]
    n9["Current behavior · POST request → InvoiceResource.createTaxItems · InvoiceResource.java 630"]
    n10["Existing call · invoiceApi.insertTaxItems() · InvoiceResource.java 650"]
    n9 --> n10
    n11["Evidence ends at the call site · receiver_source_missing"]
    n10 -.-> n11
    n12["Store the result in createdTaxItems"]
    n10 --> n12
    n13["HTTP 200 OK · InvoiceResource.java 656"]
    n12 -->|"If execution reaches this return"| n13
    n14["Proposed change · Generate a comparable reconciliation result"]
    n10 -.->|"Design rationale"| n14
    n15["Proposed Acceptance T1 · Result distinction: normal total, allowable differences and missing details, retaining input values."]
    n14 --> n15
    end
```

- `repo.qa.f3e716df687b4fbabcbd` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` ( rule 650 , entry 630 , context-1 646 , context-2 647 , context-3 649 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` (entry declaration 630, actual call 650, subsequent return from the same method 656).
- `repo.qa.54d3b8de26215b2008b0` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` ( rule 650 , entry 630 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` (entry declaration 630, actual call 650, subsequent return from the same method 656).
  Proposed change. Access boundary from `InvoiceResource.createTaxItems` to insertTaxItems. Aggregate details by stable business dimension, calculate total and difference from the same version. Report inconsistencies, missing details, and zero values separately before writing or responding.
  - T1。 By covering `InvoiceResource.createTaxItems` `id`, `requestedDate`, `sanitizedTaxItemsJson`, `autoCommit`, execute the following test cases. Construct examples for Match Details, Rounding Bounds, and Missing Details, respectively. Expected result. Results distinction: normal, total; allowable differences and missing details, with input values retained.

#### F085

**`InvoiceResource.deleteCBA`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["DELETE request → InvoiceResource.deleteCBA · InvoiceResource.java 513"]
    n2["First execute context.createCallContextWithAccountId(accountId, createdBy, reason, comment, request)… · InvoiceResource.java 520"]
    n1 --> n2
    n3["First execute accountUserApi.getAccountById(accountId, callContext) and assign the result to account. · InvoiceResource.java 522"]
    n2 --> n3
    n4["invoiceApi.deleteCBA() · InvoiceResource.java 524"]
    n3 --> n4
    n5["Evidence ends at the call site · receiver_source_missing"]
    n4 -.-> n5
    n6["HTTP 204 NO_CONTENT · InvoiceResource.java 526"]
    n4 -->|"If execution reaches this return"| n6
    end
    subgraph d ["Current behavior and proposed design"]
    n7["Current behavior · DELETE request → InvoiceResource.deleteCBA · InvoiceResource.java 513"]
    n8["Existing call · invoiceApi.deleteCBA() · InvoiceResource.java 524"]
    n7 --> n8
    n9["Evidence ends at the call site · receiver_source_missing"]
    n8 -.-> n9
    n10["HTTP 204 NO_CONTENT · InvoiceResource.java 526"]
    n8 -->|"If execution reaches this return"| n10
    n11["Proposed change · Compare with expected version or state"]
    n8 -.->|"Design rationale"| n11
    n12["Proposed Acceptance T1 · The first successful modification expired the prerequisite condition of another request, and the expired request was not written."]
    n11 --> n12
    end
```

- `repo.qa.478ca0b6c8417d5ea3b5` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` ( rule 524 , entry 513 , context-1 520 , context-2 522 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` (entry declaration 513, actual call 524, subsequent return from the same method 526).
- `repo.qa.65befe6568f28cc8f90a` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` ( rule 524 , entry 513 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` (entry declaration 513, actual call 524, subsequent return from the same method 526).
  Proposed change. Access boundary from `InvoiceResource.deleteCBA` to deleteCBA. Use the expected state as an explicit precondition, and write after atomically comparing within a service transaction with change permissions. Conflict returns the current version and stable error code.
  - T1。 By covering `InvoiceResource.deleteCBA` `id`, `invoiceId`, `invoiceItemId`, execute the following test cases. Two clients concurrently modify after reading the same state. Expected result. The first successful modification expired the precondition of another request, and the expired requests were not written.

#### F086

**`InvoiceResource.commitInvoice`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["PUT request → InvoiceResource.commitInvoice · InvoiceResource.java 1079"]
    n2["First execute context.createCallContextNoAccountId(createdBy, reason, comment, request) and assign the result to callC… · InvoiceResource.java 1086"]
    n1 --> n2
    n3["invoiceApi.commitInvoice() · InvoiceResource.java 1087"]
    n2 --> n3
    n4["Static target DefaultInvoiceUserApi.commitInvoice · DefaultInvoiceUserApi.java 691"]
    n3 -.-> n4
    n5["HTTP 204 NO_CONTENT · InvoiceResource.java 1088"]
    n3 -->|"If execution reaches this return"| n5
    end
    subgraph d ["Current behavior and proposed design"]
    n6["Current behavior · PUT request → InvoiceResource.commitInvoice · InvoiceResource.java 1079"]
    n7["Existing call · invoiceApi.commitInvoice() · InvoiceResource.java 1087"]
    n6 --> n7
    n8["Static target DefaultInvoiceUserApi.commitInvoice · DefaultInvoiceUserApi.java 691"]
    n7 -.-> n8
    n9["HTTP 204 NO_CONTENT · InvoiceResource.java 1088"]
    n7 -->|"If execution reaches this return"| n9
    n10["Proposed change · Record business audit using association identifiers"]
    n7 -.->|"Design rationale"| n10
    n11["Proposed Acceptance T1 · Successful operations can be traced to relevant audit fields via business identifiers, while failed operations have no successful records."]
    n10 --> n11
    end
```

- `repo.qa.92642fcb4415305997d9` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` ( rule 1087 , entry 1079 , context-1 1086 ). `invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（call-target 691）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` (entry declaration 1079, actual call 1087, subsequent return from the same method 1088). `invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java` (static target declaration 691).
- `repo.qa.b66c19938b3e1907ee51` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` ( rule 1087 , entry 1079 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` (entry declaration 1079, actual call 1087, subsequent return from the same method 1088). `invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java` (static target declaration 691).
  Proposed change. Access boundary from `InvoiceResource.commitInvoice` to commitInvoice. Generate associated identifiers for changes; at the business change submission point, verified entities write the minimum necessary audit fields. Provide queries with the original entity permissions.
  - T1。 The following use cases are executed by covering `InvoiceResource.commitInvoice` `invoiceId`. Submit one successful operation and cause the other operation to fail before submission. Expected result. Successful operations can be traced to relevant audit fields via business identifiers, while failed operations have no successful records.

#### F087

**`InvoiceResource.voidInvoice`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["PUT request → InvoiceResource.voidInvoice · InvoiceResource.java 1100"]
    n2["First execute context.createCallContextNoAccountId(createdBy, reason, comment, request) and assign the result to callC… · InvoiceResource.java 1107"]
    n1 --> n2
    n3["invoiceApi.voidInvoice() · InvoiceResource.java 1108"]
    n2 --> n3
    n4["Static target DefaultInvoiceUserApi.voidInvoice · DefaultInvoiceUserApi.java 774"]
    n3 -.-> n4
    n5["HTTP 204 NO_CONTENT · InvoiceResource.java 1109"]
    n3 -->|"If execution reaches this return"| n5
    end
```

- `repo.qa.a6baacb4fb283e37caec` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` ( rule 1108 , entry 1100 , context-1 1107 ). `invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（call-target 774）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` (entry declaration 1100, actual call 1108, subsequent return from the same method 1109). `invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java` (static target declaration 774).

#### F088

**`InvoiceResource.createInstantPayment`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → InvoiceResource.createInstantPayment · InvoiceResource.java 716"]
    n2["First execute context.createCallContextNoAccountId(createdBy, reason, comment, request) and assign the result to callC… · InvoiceResource.java 731"]
    n1 --> n2
    n3["First execute accountUserApi.getAccountById(payment.getAccountId(), callContext) and assign the result to account. · InvoiceResource.java 733"]
    n2 --> n3
    n4["First execute createControlPluginApiPaymentOptions (externalPayment, paymentControlPluginNames), bind the result to … · InvoiceResource.java 737"]
    n3 --> n4
    n5["createPurchaseForInvoice() · InvoiceResource.java 738–739"]
    n4 --> n5
    n6["Static target JaxRsResourceBase.createPurchaseForInvoice · JaxRsResourceBase.java 562"]
    n5 -.-> n6
    n7["Cited downstream statement invoicePaymentApi.createPurchaseForInvoicePayment () · JaxRsResourceBase.java 572"]
    n6 -.-> n7
    n8["Store the result in result"]
    n5 --> n8
    n9["HTTP 204 NO_CONTENT · InvoiceResource.java 740–742"]
    n8 -->|"If execution reaches this return"| n9
    end
```

- `repo.qa.2fe517730646721589c6` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` ( rule 738 – 739 , entry 716 , context-1 731 , context-2 733 , context-3 737 ). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 562、downstream 572）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` (entry declaration 716, actual call 738 – 739, subsequent return at the same method 740 – 742). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java` (static target declaration 562).

#### F089

**`InvoiceItemResource.getInvoiceItemAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → InvoiceItemResource.getInvoiceItemAuditLogsWithHistory · InvoiceItemResource.java 101"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · InvoiceItemResource.java 103"]
    n1 --> n2
    n3["invoiceApi.getInvoiceItemAuditLogsWithHistoryForId() · InvoiceItemResource.java 104"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · InvoiceItemResource.java 105"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.8982b85031a952dbcd61` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java` ( rule 104 , entry 101 , context-1 103 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java` (entry declaration 101, actual call 104, subsequent return from the same method 105).

#### F090

**`InvoicePaymentResource.getInvoicePaymentAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → InvoicePaymentResource.getInvoicePaymentAuditLogsWithHistory · InvoicePaymentResource.java 161"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · InvoicePaymentResource.java 163"]
    n1 --> n2
    n3["invoiceApi.getInvoicePaymentAuditLogsWithHistoryForId() · InvoicePaymentResource.java 164"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · InvoicePaymentResource.java 165"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.f63793b3e9b6bc52fb1e` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java` ( rule 164 , entry 161 , context-1 163 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java` (entry declaration 161, actual call 164, subsequent return from the same method 165).

#### F091

**`InvoiceResource.getInvoiceAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → InvoiceResource.getInvoiceAuditLogsWithHistory · InvoiceResource.java 239"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · InvoiceResource.java 241"]
    n1 --> n2
    n3["invoiceApi.getInvoiceAuditLogsWithHistoryForId() · InvoiceResource.java 242"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · InvoiceResource.java 243"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.6508a9a4656b781abc24` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` ( rule 242 , entry 239 , context-1 241 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` (entry declaration 239, actual call 242, subsequent return from the same method 243).

#### F092

**`InvoiceListener.handleChildrenInvoiceCreationEvent`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["InvoiceCreationInternalEvent Event → InvoiceListener.handleChildrenInvoiceCreationEvent · InvoiceListener.java 311"]
    n2["handleEvent() · InvoiceListener.java 312"]
    n1 --> n2
    n3["Static target InvoiceListener.handleEvent · InvoiceListener.java 260"]
    n2 -.-> n3
    n4["The processor completes this call · Return type void"]
    n2 --> n4
    end
    subgraph d ["Current behavior and proposed design"]
    n5["Current behavior · InvoiceCreationInternalEvent Event → InvoiceListener.handleChildrenInvoiceCreationEvent · InvoiceListener.java 311"]
    n6["Existing call · handleEvent() · InvoiceListener.java 312"]
    n5 --> n6
    n7["Static target InvoiceListener.handleEvent · InvoiceListener.java 260"]
    n6 -.-> n7
    n8["The processor completes this call · Return type void"]
    n6 --> n8
    n9["Proposed change · Stable business order and replay rules"]
    n6 -.->|"Design rationale"| n9
    n10["Proposed acceptance T1 · Same objects are merged or deduplicated according to rules, while the other object is processed independently."]
    n9 --> n10
    end
```

- `repo.qa.8be797803d62364d8a12` · **Business Q&A**。 Original record source code location `invoice/src/main/java/org/killbill/billing/invoice/InvoiceListener.java` ( rule 312 , entry 311 , call-target 260 ).
  Checkpoint location in the diagram `invoice/src/main/java/org/killbill/billing/invoice/InvoiceListener.java` (entry declaration 311, actual call 312, static target declaration 260).
- `repo.qa.946e33f1ba346e3f004e` · **Architecture design**。 Original record source code location `invoice/src/main/java/org/killbill/billing/invoice/InvoiceListener.java` ( rule 312 , entry 311 ).
  Checkpoint location in the diagram `invoice/src/main/java/org/killbill/billing/invoice/InvoiceListener.java` (entry declaration 311, actual call 312, static target declaration 260).
  Proposed change. Access boundary from `InvoiceListener.handleChildrenInvoiceCreationEvent` to handleEvent. Between event reception and business calls, the processed sequence number or window record is stored using a business key, and then ignored, merged, or called within the same consistency boundary.
  - T1。 The following use cases are executed by covering `InvoiceListener.handleChildrenInvoiceCreationEvent` `event`. Interleave old and new events for the same object and replay one instance, while sending events from another object. Expected result. Objects are merged or deduplicated according to rules, while the other object is processed independently.

#### F093

**`CreditResource.getCredit`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → CreditResource.getCredit · CreditResource.java 105"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · CreditResource.java 107"]
    n1 --> n2
    n3["invoiceUserApi.getCreditById() · CreditResource.java 108"]
    n2 --> n3
    n4["Static target DefaultInvoiceUserApi.getCreditById · DefaultInvoiceUserApi.java 379"]
    n3 -.-> n4
    n5["Store the result in credit"]
    n3 --> n5
    n6["HTTP 200 OK · CreditResource.java 110"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.1d5e311b25a33add3a67` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CreditResource.java` ( rule 108 , entry 105 , context-1 107 ). `invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（call-target 379）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CreditResource.java` (entry declaration 105, actual call 108, subsequent return from the same method 110). `invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java` (static target declaration 379).

#### F094

**`InvoiceItemResource.getCustomFields`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → InvoiceItemResource.getCustomFields · InvoiceItemResource.java 116"]
    n2["super.getCustomFields() · InvoiceItemResource.java 119"]
    n1 --> n2
    n3["Static target JaxRsResourceBase.getCustomFields · JaxRsResourceBase.java 245"]
    n2 -.-> n3
    n4["Cited downstream statements final List#60 ; CustomField#62 ; fields = customFieldUserApi.getCustomFieldsFo … · JaxRsResourceBase.java 246"]
    n3 -.-> n4
    n5["Return the call result directly · InvoiceItemResource.java 119"]
    n2 --> n5
    end
```

- `repo.qa.93c5e1a7f57fe937685b` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java` ( rule 119 , entry 116 , object-scope-1 235 – 238 ). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 245、downstream 246）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java` (entry declaration 116, actual call 119, direct return 119). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java` (static target declaration 245).

#### F095

**`InvoicePaymentResource.getCustomFields`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → InvoicePaymentResource.getCustomFields · InvoicePaymentResource.java 393"]
    n2["super.getCustomFields() · InvoicePaymentResource.java 396"]
    n1 --> n2
    n3["Static target JaxRsResourceBase.getCustomFields · JaxRsResourceBase.java 245"]
    n2 -.-> n3
    n4["Cited downstream statements final List#60 ; CustomField#62 ; fields = customFieldUserApi.getCustomFieldsFo … · JaxRsResourceBase.java 246"]
    n3 -.-> n4
    n5["Return the call result directly · InvoicePaymentResource.java 396"]
    n2 --> n5
    end
```

- `repo.qa.4ae3bd4bcab9bf47d869` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java` ( rule 396 , entry 393 , object-scope-1 510 – 513 ). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 245、downstream 246）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java` (entry declaration 393, actual call 396, direct return 396). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java` (static target declaration 245).

#### F096

**`InvoiceResource.getInvoiceByNumber`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → InvoiceResource.getInvoiceByNumber · InvoiceResource.java 254"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · InvoiceResource.java 258"]
    n1 --> n2
    n3["invoiceApi.getInvoiceByNumber() · InvoiceResource.java 259"]
    n2 --> n3
    n4["Static target DefaultInvoiceUserApi.getInvoiceByNumber · DefaultInvoiceUserApi.java 252"]
    n3 -.-> n4
    n5["Store the result in invoice"]
    n3 --> n5
    n6["Return buildGetInvoiceWithItemResponse (invoice, withChildrenItems, auditMode, tenant … · InvoiceResource.java 261"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.5b7e3b355e3910ec5339` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` ( rule 259 , entry 254 , context-1 258 ). `invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（call-target 252）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` (entry declaration 254, actual call 259, subsequent return from the same method 261). `invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java` (static target declaration 252).

#### F097

**`InvoiceItemResource.createInvoiceItemCustomFields`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → InvoiceItemResource.createInvoiceItemCustomFields · InvoiceItemResource.java 130"]
    n2["super.createCustomFields() · InvoiceItemResource.java 137–138"]
    n1 --> n2
    n3["Static target JaxRsResourceBase.createCustomFields · JaxRsResourceBase.java 261"]
    n2 -.-> n3
    n4["Cited downstream statement customFieldUserApi.addCustomFields () · JaxRsResourceBase.java 273"]
    n3 -.-> n4
    n5["Return the call result directly · InvoiceItemResource.java 137–138"]
    n2 --> n5
    end
```

- `repo.qa.def648ef1ce9b326dd19` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java` ( rule 137 – 138 , entry 130 ). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 261、downstream 273）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java` (entry declaration 130, actual call 137 – 138, direct return 137 – 138). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java` (static target declaration 261).

#### F098

**`InvoiceResource.getInvoiceByItemId`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → InvoiceResource.getInvoiceByItemId · InvoiceResource.java 272"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · InvoiceResource.java 276"]
    n1 --> n2
    n3["invoiceApi.getInvoiceByInvoiceItem() · InvoiceResource.java 277"]
    n2 --> n3
    n4["Static target DefaultInvoiceUserApi.getInvoiceByInvoiceItem · DefaultInvoiceUserApi.java 262"]
    n3 -.-> n4
    n5["Store the result in invoice"]
    n3 --> n5
    n6["Return buildGetInvoiceWithItemResponse (invoice, withChildrenItems, auditMode, tenant … · InvoiceResource.java 279"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.2cb12d91f01626852e3f` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` ( rule 277 , entry 272 , context-1 276 ). `invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（call-target 262）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` (entry declaration 272, actual call 277, subsequent return from the same method 279). `invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java` (static target declaration 262).

#### F099

**`InvoiceItemResource.deleteInvoiceItemCustomFields`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["DELETE request → InvoiceItemResource.deleteInvoiceItemCustomFields · InvoiceItemResource.java 169"]
    n2["super.deleteCustomFields() · InvoiceItemResource.java 175–176"]
    n1 --> n2
    n3["Static target JaxRsResourceBase.deleteCustomFields · JaxRsResourceBase.java 298"]
    n2 -.-> n3
    n4["Cited downstream statement customFieldUserApi.removeCustomFields () · JaxRsResourceBase.java 317"]
    n3 -.-> n4
    n5["Return the call result directly · InvoiceItemResource.java 175–176"]
    n2 --> n5
    end
```

- `repo.qa.3df649b7dad561d3330e` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java` ( rule 175 – 176 , entry 169 ). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 298、downstream 317）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java` (entry declaration 169, actual call 175 – 176, direct return 175 – 176). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java` (static target declaration 298).

#### F100

**`InvoiceResource.getInvoiceAsHTML`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → InvoiceResource.getInvoiceAsHTML · InvoiceResource.java 290"]
    n2["invoiceApi.getInvoiceAsHTML() · InvoiceResource.java 292"]
    n1 --> n2
    n3["Evidence ends at the call site · receiver_source_missing"]
    n2 -.-> n3
    n4["Return the call result directly · InvoiceResource.java 292"]
    n2 --> n4
    end
```

- `repo.qa.dc03f4beaaf7d5787976` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` ( rule 292 , entry 290 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` (entry declaration 290, actual call 292, direct return 292).

#### F101

**`InvoiceItemResource.getTags`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → InvoiceItemResource.getTags · InvoiceItemResource.java 187"]
    n2["First execute context.createTenantContextWithAccountId(accountId, request) and assign the result to tenantContext. · InvoiceItemResource.java 192"]
    n1 --> n2
    n3["First execute accountUserApi.getAccountById(accountId, tenantContext) and assign the result to account. · InvoiceItemResource.java 193"]
    n2 --> n3
    n4["super.getTags() · InvoiceItemResource.java 195"]
    n3 --> n4
    n5["Static target JaxRsResourceBase.getTags · JaxRsResourceBase.java 201"]
    n4 -.-> n5
    n6["Cited downstream statements final List#60 ; Tag#62 ; tags = tagUserApi.getTagsForObject ( taggedObjectId , ge … · JaxRsResourceBase.java 202"]
    n5 -.-> n6
    n7["Return the call result directly · InvoiceItemResource.java 195"]
    n4 --> n7
    end
```

- `repo.qa.abd0279bf397f1f02f36` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java` ( rule 195 , entry 187 , context-1 192 , context-2 193 , object-scope-1 235 – 238 ). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 201、downstream 202）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java` (entry declaration 187, actual call 195, direct return 195). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java` (static target declaration 201).

#### F102

**`InvoicePaymentResource.getInvoicePayment`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → InvoicePaymentResource.getInvoicePayment · InvoicePaymentResource.java 132"]
    n2["First execute extractPluginProperties(pluginPropertiesString) and assign the result to pluginProperties. · InvoicePaymentResource.java 139"]
    n1 --> n2
    n3["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · InvoicePaymentResource.java 140"]
    n2 --> n3
    n4["paymentApi.getPayment() · InvoicePaymentResource.java 141"]
    n3 --> n4
    n5["Evidence ends at the call site · receiver_source_missing"]
    n4 -.-> n5
    n6["Store the result in payment"]
    n4 --> n6
    n7["HTTP 200 OK · InvoicePaymentResource.java 151"]
    n6 -->|"If execution reaches this return"| n7
    end
```

- `repo.qa.5e03fee6b26df65846e8` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java` ( rule 141 , entry 132 , context-1 139 , context-2 140 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java` (entry declaration 132, actual call 141, subsequent return from the same method 151).

#### F103

**`InvoiceResource.getCustomFields`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → InvoiceResource.getCustomFields · InvoiceResource.java 954"]
    n2["super.getCustomFields() · InvoiceResource.java 957"]
    n1 --> n2
    n3["Static target JaxRsResourceBase.getCustomFields · JaxRsResourceBase.java 245"]
    n2 -.-> n3
    n4["Cited downstream statements final List#60 ; CustomField#62 ; fields = customFieldUserApi.getCustomFieldsFo … · JaxRsResourceBase.java 246"]
    n3 -.-> n4
    n5["Return the call result directly · InvoiceResource.java 957"]
    n2 --> n5
    end
```

- `repo.qa.35c356ee5906ed87125b` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` ( rule 957 , entry 954 , object-scope-1 1112 – 1115 ). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 245、downstream 246）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` (entry declaration 954, actual call 957, direct return 957). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java` (static target declaration 245).

#### F104

**`InvoiceItemResource.createInvoiceItemTags`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → InvoiceItemResource.createInvoiceItemTags · InvoiceItemResource.java 206"]
    n2["super.createTags() · InvoiceItemResource.java 213–214"]
    n1 --> n2
    n3["Static target JaxRsResourceBase.createTags · JaxRsResourceBase.java 224"]
    n2 -.-> n3
    n4["Cited downstream statement tagUserApi.addTags () · JaxRsResourceBase.java 229"]
    n3 -.-> n4
    n5["Return the call result directly · InvoiceItemResource.java 213–214"]
    n2 --> n5
    end
```

- `repo.qa.ed0572051d832cb94557` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java` ( rule 213 – 214 , entry 206 , object-scope-1 235 – 238 ). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 224、downstream 229）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java` (entry declaration 206, actual call 213 – 214, direct return 213 – 214). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java` (static target declaration 224).

#### F105

**`InvoicePaymentResource.getTags`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → InvoicePaymentResource.getTags · InvoicePaymentResource.java 462"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · InvoicePaymentResource.java 468"]
    n1 --> n2
    n3["First execute paymentApi.getPayment (paymentId, false, false, pluginProperties, tenantContext), bind the result to … · InvoicePaymentResource.java 469"]
    n2 --> n3
    n4["super.getTags() · InvoicePaymentResource.java 470"]
    n3 --> n4
    n5["Static target JaxRsResourceBase.getTags · JaxRsResourceBase.java 201"]
    n4 -.-> n5
    n6["Cited downstream statements final List#60 ; Tag#62 ; tags = tagUserApi.getTagsForObject ( taggedObjectId , ge … · JaxRsResourceBase.java 202"]
    n5 -.-> n6
    n7["Return the call result directly · InvoicePaymentResource.java 470"]
    n4 --> n7
    end
```

- `repo.qa.1cc59106a3cd3f94f4c6` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java` ( rule 470 , entry 462 , context-1 468 , context-2 469 , object-scope-1 510 – 513 ). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 201、downstream 202）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java` (entry declaration 462, actual call 470, direct return 470). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java` (static target declaration 201).

#### F106

**`InvoiceItemResource.deleteInvoiceItemTags`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["DELETE request → InvoiceItemResource.deleteInvoiceItemTags · InvoiceItemResource.java 225"]
    n2["super.deleteTags() · InvoiceItemResource.java 231–232"]
    n1 --> n2
    n3["Static target JaxRsResourceBase.deleteTags · JaxRsResourceBase.java 238"]
    n2 -.-> n3
    n4["Cited downstream statement tagUserApi.removeTags () · JaxRsResourceBase.java 241"]
    n3 -.-> n4
    n5["Return the call result directly · InvoiceItemResource.java 231–232"]
    n2 --> n5
    end
```

- `repo.qa.67b3a246c5765b989c89` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java` ( rule 231 – 232 , entry 225 , object-scope-1 235 – 238 ). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 238、downstream 241）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java` (entry declaration 225, actual call 231 – 232, direct return 231 – 232). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java` (static target declaration 238).

#### F107

**`InvoicePaymentResource.createInvoicePaymentTags`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → InvoicePaymentResource.createInvoicePaymentTags · InvoicePaymentResource.java 481"]
    n2["super.createTags() · InvoicePaymentResource.java 488–489"]
    n1 --> n2
    n3["Static target JaxRsResourceBase.createTags · JaxRsResourceBase.java 224"]
    n2 -.-> n3
    n4["Cited downstream statement tagUserApi.addTags () · JaxRsResourceBase.java 229"]
    n3 -.-> n4
    n5["Return the call result directly · InvoicePaymentResource.java 488–489"]
    n2 --> n5
    end
```

- `repo.qa.b270faf2836efbfae78f` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java` ( rule 488 – 489 , entry 481 , object-scope-1 510 – 513 ). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 224、downstream 229）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java` (entry declaration 481, actual call 488 – 489, direct return 488 – 489). `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java` (static target declaration 224).

#### F108

**`InvoiceResource.getInvoice`**

```mermaid
flowchart TD
    subgraph d ["Current behavior and proposed design"]
    n1["Current behavior · GET request → InvoiceResource.getInvoiceByNumber · InvoiceResource.java 254"]
    n2["Existing call · invoiceApi.getInvoiceByNumber() · InvoiceResource.java 259"]
    n1 --> n2
    n3["Static target DefaultInvoiceUserApi.getInvoiceByNumber · DefaultInvoiceUserApi.java 252"]
    n2 -.-> n3
    n4["Store the result in invoice"]
    n2 --> n4
    n5["Return buildGetInvoiceWithItemResponse (invoice, withChildrenItems, auditMode, tenant … · InvoiceResource.java 261"]
    n4 -->|"If execution reaches this return"| n5
    n6["Existing Declarations · HTTP 404 · InvoiceResource.java 252–253"]
    n1 -.->|"API Public Error Contract"| n6
    n7["Existing variants · InvoiceResource.getInvoice → getInvoice() · InvoiceResource.java 194–199"]
    n7 -.->|"Variants of the same rule"| n2
    n8["Proposed change · When a hit occurs, optional query metadata is appended"]
    n2 -.->|"Design rationale"| n8
    n9["Proposed acceptance T1 · Default response retains the original structure. After enabling, when a hit occurs, it returns the original data and FOUND. Dependency failures keep the original status code and error body."]
    n8 --> n9
    n10["Proposed acceptance T2 · Retain the original status code and error body without finding errors."]
    n8 --> n10
    n11["Proposed acceptance T3 · Default response retains the original structure. After enabling, when a hit occurs, it returns the original data and FOUND. Dependency failures keep the original status code and error body."]
    n8 --> n11
    n12["Proposed acceptance T4 · Retain the original status code and error body without finding errors."]
    n8 --> n12
    end
```

- `repo.qa.ec6f77158e525dd1e494` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` ( rule 259 , entry 254 , lookup-flow 259 – 261 , lookup-error-contract 252 – 253 , variant-1 194 – 199 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` (entry declaration 254, actual call 259, subsequent return from the same method 261). `invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java` (static target declaration 252).
  Proposed change. Access boundary from `InvoiceResource.getInvoiceByNumber` to getInvoiceByNumber. The original response data is retained at the successful response assembly point, and metadata is generated based on the hit result of `invoice`. `includeLookupMeta=true` returns the original data and `lookupMeta.matchState=FOUND`. The default response remains unchanged, and existing exceptions and error states are returned as before.
  - T1。 The following use cases are executed by covering `InvoiceResource.getInvoiceByNumber` `invoiceNumber`. Look up existing data using a default request and a request with `includeLookupMeta=true`, then simulate a dependency failure. Expected result. The default response keeps its original structure. After enabling, when a hit occurs, it returns the original data and `FOUND`. Dependency failures keep the original status code and error body.
  - T2。 Enable `includeLookupMeta=true`, perform a query using an inexistent identifier. Expected result. The original error status codes and error bodies are retained.
  - T3。 For the same business object, first use `invoiceNumber` from `InvoiceResource.getInvoiceByNumber`, then re-run the above test case using `invoiceId` from `InvoiceResource.getInvoice`. Expected result. The default response keeps its original structure. After enabling, when a hit occurs, it returns the original data and `FOUND`. Dependency failures keep the original status code and error body.
  - T4。 `InvoiceResource.getInvoice` · Enable `includeLookupMeta=true`, execute a query using an inexistent identifier. Expected result. The original error status codes and error bodies are retained.

#### F109

**`InvoiceResource.getPaymentsForInvoice`**

```mermaid
flowchart TD
    subgraph d ["Current behavior and proposed design"]
    n1["Current behavior · GET request → InvoiceResource.getPaymentsForInvoice · InvoiceResource.java 670"]
    n2{"Existing judgment · (invoicePaymentIds.isEmpty()) · InvoiceResource.java 686–688"}
    n1 --> n2
    n3["Existing result · HTTP 200 , empty list · InvoiceResource.java 687"]
    n2 -->|"Condition is true"| n3
    n4["Existing follow-up · final List#60;Payment#62; payments = new ArrayList#60;#62;(); · InvoiceResource.java 690"]
    n2 -->|"Condition is false"| n4
    n5["Proposed change · Optional return items and result count"]
    n2 -.->|"Design rationale"| n5
    n6["Proposed acceptance T1 · both return 200 , response bodies are [] and {# 34 ; items#34 ;:[],# 34 ; returnedCount#34 ;: 0 }."]
    n5 --> n6
    n7["Proposed acceptance T2 · When encapsulation is enabled, the count equals the length of items and the entry order is consistent. Exceptions continue to propagate along the original error path."]
    n5 --> n7
    end
```

- `repo.qa.d010baec8edb432b05e7` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` ( rule 686 – 688 , entry-context 670 – 694 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` (entry declaration 670, original rule branch 686 – 688, original branch result 687, statement after the original branch 690).
  Proposed change. After `InvoiceResource.getPaymentsForInvoice` completes query and list transformation, unify the construction into a successful response, so that the empty results returned prematurely also undergo this response construction. `includeCount=true` Fill with the length of the final list `returnedCount` . Directly serialize the list by default or when it is `false`.
  - T1。 Request an empty result using the default parameters and `includeCount=true`. Expected result. Both return 200, with response bodies being `[]` and `{"items":[],"returnedCount":0}`.
  - T2。 Query at least one result, then simulate a query dependency that throws an exception. Expected result. When encapsulation is enabled, the quantity equals the length of `items` and the entries are in consistent order. Exceptions continue to propagate along the original error path.

#### F110

**`InvoiceResource.getInvoices`**

```mermaid
flowchart TD
    subgraph d ["Current behavior and proposed design"]
    n1["Current behavior · GET request → InvoiceResource.getInvoices · InvoiceResource.java 323"]
    n2["Existing call · invoiceApi.getInvoices() · InvoiceResource.java 328"]
    n1 --> n2
    n3["Static target DefaultInvoiceUserApi.getInvoices · DefaultInvoiceUserApi.java 202"]
    n2 -.-> n3
    n4["Store the result in invoices"]
    n2 --> n4
    n5["Return buildInvoicesStreamingPaginationResponse (invoices, nextPageUri, auditMode, te … · InvoiceResource.java 331"]
    n4 -->|"If execution reaches this return"| n5
    n6["Proposed change · Add compatible pagination and continue reading mechanisms"]
    n2 -.->|"Design rationale"| n6
    n7["Proposed acceptance T1 · Subsequent pages maintain established boundaries; cursors for scope mismatch are rejected."]
    n6 --> n7
    end
```

- `repo.qa.ffc1d6673d27e9a71117` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` ( rule 328 , entry 323 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java` (entry declaration 323, actual call 328, subsequent return from the same method 331). `invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java` (static target declaration 202).
  Proposed change. Access boundary from `InvoiceResource.getInvoices` to getInvoices. Query tag scopes, query fingerprints, and snapshot boundaries; in the data access layer, complete sorting with unique keys. Continue with the existing query after verifying the cursor.
  - T1。 By covering `InvoiceResource.getInvoices` `offset`, `limit`, execute the following test cases. Insert a new record within the same range after the first page, then use the cursor for the modified range. Expected result. The subsequent pages maintain the established boundaries; cursors that do not match the range are rejected.

<a name="section-6257a67e6"></a>
### Tags and custom fields

#### F111

**`CustomFieldResource.getCustomFieldAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → CustomFieldResource.getCustomFieldAuditLogsWithHistory · CustomFieldResource.java 200"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · CustomFieldResource.java 202"]
    n1 --> n2
    n3["customFieldUserApi.getCustomFieldAuditLogsWithHistoryForId() · CustomFieldResource.java 203"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · CustomFieldResource.java 204"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.77b35d463a8548b62f8c` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CustomFieldResource.java` ( rule 203 , entry 200 , context-1 202 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CustomFieldResource.java` (entry declaration 200, actual call 203, subsequent return from the same method 204).

#### F112

**`TagDefinitionResource.getTagDefinitionAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → TagDefinitionResource.getTagDefinitionAuditLogsWithHistory · TagDefinitionResource.java 177"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · TagDefinitionResource.java 179"]
    n1 --> n2
    n3["tagUserApi.getTagDefinitionAuditLogsWithHistoryForId() · TagDefinitionResource.java 180"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · TagDefinitionResource.java 181"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.3248bbf1b969316260be` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagDefinitionResource.java` ( rule 180 , entry 177 , context-1 179 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagDefinitionResource.java` (entry declaration 177, actual call 180, subsequent return from the same method 181).

#### F113

**`TagResource.getTagAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → TagResource.getTagAuditLogsWithHistory · TagResource.java 156"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · TagResource.java 158"]
    n1 --> n2
    n3["tagUserApi.getTagAuditLogsWithHistoryForId() · TagResource.java 159"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · TagResource.java 160"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.da4b156f3fbba20b664b` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagResource.java` ( rule 159 , entry 156 , context-1 158 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagResource.java` (entry declaration 156, actual call 159, subsequent return from the same method 160).

#### F114

**`CustomFieldResource.getCustomFields`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → CustomFieldResource.getCustomFields · CustomFieldResource.java 98"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · CustomFieldResource.java 102"]
    n1 --> n2
    n3["customFieldUserApi.getCustomFields() · CustomFieldResource.java 103"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in customFields"]
    n3 --> n5
    n6["Return buildStreamingPaginationResponse ( customFields , customField -# 62 ; { // TODO Reall … · CustomFieldResource.java 111–117"]
    n5 -->|"If execution reaches this return"| n6
    end
    subgraph d ["Current behavior and proposed design"]
    n7["Current behavior · GET request → CustomFieldResource.getCustomFields · CustomFieldResource.java 98"]
    n8["Existing call · customFieldUserApi.getCustomFields() · CustomFieldResource.java 103"]
    n7 --> n8
    n9["Evidence ends at the call site · receiver_source_missing"]
    n8 -.-> n9
    n10["Store the result in customFields"]
    n8 --> n10
    n11["Return buildStreamingPaginationResponse ( customFields , customField -# 62 ; { // TODO Reall … · CustomFieldResource.java 111–117"]
    n10 -->|"If execution reaches this return"| n11
    n12["Proposed change · Add compatible pagination and continue reading mechanisms"]
    n8 -.->|"Design rationale"| n12
    n13["Proposed acceptance T1 · Subsequent pages maintain established boundaries; cursors for scope mismatch are rejected."]
    n12 --> n13
    end
```

- `repo.qa.d8e95a334b836d297fbb` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CustomFieldResource.java` ( rule 103 , entry 98 , context-1 102 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CustomFieldResource.java` (entry declaration 98, actual call 103, subsequent return from the same method 111 – 117).
- `repo.qa.85b0754f79559b4e472c` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CustomFieldResource.java` ( rule 103 , entry 98 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CustomFieldResource.java` (entry declaration 98, actual call 103, subsequent return from the same method 111 – 117).
  Proposed change. Access boundary from `CustomFieldResource.getCustomFields` to getCustomFields. Query tag scopes, query fingerprints, and snapshot boundaries; in the data access layer, complete sorting with unique keys. Continue with the existing query after verifying the cursor.
  - T1。 By covering `CustomFieldResource.getCustomFields` `offset`, `limit`, execute the following test cases. Insert a new record within the same range after the first page, then use the cursor for the modified range. Expected result. The subsequent pages maintain the established boundaries; cursors that do not match the range are rejected.

#### F115

**`TagDefinitionResource.getTagDefinitions`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → TagDefinitionResource.getTagDefinitions · TagDefinitionResource.java 98"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · TagDefinitionResource.java 100"]
    n1 --> n2
    n3["tagUserApi.getTagDefinitions() · TagDefinitionResource.java 101"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in tagDefinitions"]
    n3 --> n5
    n6["HTTP 200 OK · TagDefinitionResource.java 109"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.1370621d9ced35b9f4d6` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagDefinitionResource.java` ( rule 101 , entry 98 , context-1 100 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagDefinitionResource.java` (entry declaration 98, actual call 101, subsequent return from the same method 109).

#### F116

**`TagResource.getTags`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → TagResource.getTags · TagResource.java 96"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · TagResource.java 100"]
    n1 --> n2
    n3["tagUserApi.getTags() · TagResource.java 101"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in tags"]
    n3 --> n5
    n6["Return buildTagsStreamingPaginationResponse (tags, nextPageUri, auditMode, tenantCont … · TagResource.java 108"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.49eacab8f2dc1b0cb4bf` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagResource.java` ( rule 101 , entry 96 , context-1 100 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagResource.java` (entry declaration 96, actual call 101, subsequent return from the same method 108).

#### F117

**`CustomFieldResource.searchCustomFields`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → CustomFieldResource.searchCustomFields · CustomFieldResource.java 169"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · CustomFieldResource.java 174"]
    n1 --> n2
    n3["customFieldUserApi.searchCustomFields() · CustomFieldResource.java 175"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in customFields"]
    n3 --> n5
    n6["Return buildStreamingPaginationResponse ( customFields , customField -# 62 ; { // TODO Reall … · CustomFieldResource.java 182–188"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.88fce8b16725263d92dd` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CustomFieldResource.java` ( rule 175 , entry 169 , context-1 174 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CustomFieldResource.java` (entry declaration 169, actual call 175, subsequent return from the same method 182 – 188).

#### F118

**`TagDefinitionResource.getTagDefinition`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → TagDefinitionResource.getTagDefinition · TagDefinitionResource.java 119"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · TagDefinitionResource.java 122"]
    n1 --> n2
    n3["tagUserApi.getTagDefinition() · TagDefinitionResource.java 123"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in tagDefinition"]
    n3 --> n5
    n6["HTTP 200 OK · TagDefinitionResource.java 126"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.4026e796acd309961d46` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagDefinitionResource.java` ( rule 123 , entry 119 , context-1 122 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagDefinitionResource.java` (entry declaration 119, actual call 123, subsequent return from the same method 126).

#### F119

**`TagResource.searchTags`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → TagResource.searchTags · TagResource.java 117"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · TagResource.java 122"]
    n1 --> n2
    n3["tagUserApi.searchTags() · TagResource.java 123"]
    n2 --> n3
    n4["Evidence ends at the call site · receiver_source_missing"]
    n3 -.-> n4
    n5["Store the result in tags"]
    n3 --> n5
    n6["Return buildTagsStreamingPaginationResponse (tags, nextPageUri, auditMode, tenantCont … · TagResource.java 130"]
    n5 -->|"If execution reaches this return"| n6
    end
```

- `repo.qa.4e46599ee64388108815` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagResource.java` ( rule 123 , entry 117 , context-1 122 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagResource.java` (entry declaration 117, actual call 123, subsequent return from the same method 130).

#### F120

**`TagDefinitionResource.createTagDefinition`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → TagDefinitionResource.createTagDefinition · TagDefinitionResource.java 136"]
    n2["tagUserApi.createTagDefinition() · TagDefinitionResource.java 150"]
    n1 --> n2
    n3["Evidence ends at the call site · receiver_source_missing"]
    n2 -.-> n3
    n4["Store the result in createdTagDef"]
    n2 --> n4
    n5["Return uriBuilder.buildResponse (uriInfo, TagDefinitionResource.class, # 34; getTagDefinit … · TagDefinitionResource.java 151"]
    n4 -->|"If execution reaches this return"| n5
    end
```

- `repo.qa.f31e5d45877ecfb0c116` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagDefinitionResource.java` ( rule 150 , entry 136 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagDefinitionResource.java` (entry declaration 136, actual call 150, subsequent return from the same method 151).

#### F121

**`TagDefinitionResource.deleteTagDefinition`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["DELETE request → TagDefinitionResource.deleteTagDefinition · TagDefinitionResource.java 161"]
    n2["tagUserApi.deleteTagDefinition() · TagDefinitionResource.java 166"]
    n1 --> n2
    n3["Evidence ends at the call site · receiver_source_missing"]
    n2 -.-> n3
    n4["HTTP 204 NO_CONTENT · TagDefinitionResource.java 167"]
    n2 -->|"If execution reaches this return"| n4
    end
```

- `repo.qa.65f8e635d3bb0fd283cf` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagDefinitionResource.java` ( rule 166 , entry 161 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagDefinitionResource.java` (entry declaration 161, actual call 166, subsequent return from the same method 167).

<a name="section-e5b6fc802"></a>
### Expiration configuration and plugin information

#### F122

**`OverdueResource.uploadOverdueConfig`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["POST request → OverdueResource.uploadOverdueConfigXmlOriginal · OverdueResource.java 139"]
    n2["First execute context.createCallContextNoAccountId(createdBy, reason, comment, request) and assign the result to callC… · OverdueResource.java 149"]
    n1 --> n2
    n3["overdueApi.uploadOverdueConfig() · OverdueResource.java 150"]
    n2 --> n3
    n4["Static target DefaultOverdueApi.uploadOverdueConfig · DefaultOverdueApi.java 67"]
    n3 -.-> n4
    n5["Return uriBuilder.buildResponse (uriInfo, OverdueResource.class, null, null, request) · OverdueResource.java 151"]
    n3 -->|"If execution reaches this return"| n5
    end
    subgraph d ["Current behavior and proposed design"]
    n6["Current behavior · POST request → OverdueResource.uploadOverdueConfigXmlOriginal · OverdueResource.java 139"]
    n7["Existing call · overdueApi.uploadOverdueConfig() · OverdueResource.java 150"]
    n6 --> n7
    n8["Static target DefaultOverdueApi.uploadOverdueConfig · DefaultOverdueApi.java 67"]
    n7 -.-> n8
    n9["Return uriBuilder.buildResponse (uriInfo, OverdueResource.class, null, null, request) · OverdueResource.java 151"]
    n7 -->|"If execution reaches this return"| n9
    n10["Existing variants · OverdueResource.uploadOverdueConfigJson → uploadOverdueConfig() · OverdueResource.java 192"]
    n10 -.->|"Variants of the same rule"| n7
    n11["Proposed change · Compare with expected version or state"]
    n7 -.->|"Design rationale"| n11
    n12["Proposed Acceptance T1 · The first successful modification expired the prerequisite condition of another request, and the expired request was not written."]
    n11 --> n12
    n13["Proposed Acceptance T2 · The first successful modification expired the prerequisite condition of another request, and the expired request was not written."]
    n11 --> n13
    end
```

- `repo.qa.288a3f00de97ba47d60c` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/OverdueResource.java` ( rule 150 , entry 139 , context-1 149 ). `overdue/src/main/java/org/killbill/billing/overdue/api/DefaultOverdueApi.java`（call-target 67）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/OverdueResource.java` (entry declaration 139, actual call 150, subsequent return from the same method 151). `overdue/src/main/java/org/killbill/billing/overdue/api/DefaultOverdueApi.java` (static target declaration 67).
- `repo.qa.5e6e4b8a66cf3cb5de42` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/OverdueResource.java` ( rule 150 , entry 139 , variant-1 192 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/OverdueResource.java` (entry declaration 139, actual call 150, subsequent return from the same method 151). `overdue/src/main/java/org/killbill/billing/overdue/api/DefaultOverdueApi.java` (static target declaration 67).
  Proposed change. Access boundary from `OverdueResource.uploadOverdueConfigXmlOriginal` to uploadOverdueConfig. Use the expected state as an explicit precondition, and write after atomically comparing within a service transaction with change permissions. Conflict returns the current version and stable error code.
  - T1。 The following use cases are executed by covering `OverdueResource.uploadOverdueConfigXmlOriginal` `overdueXML`. Two clients concurrently modify after reading the same state. Expected result. The first successful modification expired the precondition of another request, and the expired requests were not written.
  - T2。 For the same business object, first use `overdueXML` from `OverdueResource.uploadOverdueConfigXmlOriginal`, then re-run the above test case using `overdueConfig` from `OverdueResource.uploadOverdueConfigJson`. Expected result. The first successful modification expired the precondition of another request, and the expired requests were not written.

#### F123

**`OverdueResource.getOverdueConfig`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → OverdueResource.getOverdueConfigJson · OverdueResource.java 120"]
    n2["First execute context.createTenantContextNoAccountId(request) and assign the result to tenantContext. · OverdueResource.java 121"]
    n1 --> n2
    n3["overdueApi.getOverdueConfig() · OverdueResource.java 122"]
    n2 --> n3
    n4["Static target DefaultOverdueApi.getOverdueConfig · DefaultOverdueApi.java 61"]
    n3 -.-> n4
    n5["Store the result in overdueConfig"]
    n3 --> n5
    n6["HTTP 200 OK · OverdueResource.java 124"]
    n5 -->|"If execution reaches this return"| n6
    end
    subgraph d ["Current behavior and proposed design"]
    n7["Current behavior · GET request → OverdueResource.getOverdueConfigJson · OverdueResource.java 120"]
    n8["Existing call · overdueApi.getOverdueConfig() · OverdueResource.java 122"]
    n7 --> n8
    n9["Static target DefaultOverdueApi.getOverdueConfig · DefaultOverdueApi.java 61"]
    n8 -.-> n9
    n10["Store the result in overdueConfig"]
    n8 --> n10
    n11["HTTP 200 OK · OverdueResource.java 124"]
    n10 -->|"If execution reaches this return"| n11
    n12["Existing variants · OverdueResource.getOverdueConfigXmlOriginal → getOverdueConfig() · OverdueResource.java 100"]
    n12 -.->|"Variants of the same rule"| n8
    n13["Proposed change · Normalize successful data and return optional fingerprint"]
    n8 -.->|"Design rationale"| n13
    n14["Proposed acceptance T1 · Summary remains the same only when reordered, but changes in business fields cause a change in summary."]
    n13 --> n14
    n15["Proposed acceptance T2 · Summary remains the same only when reordered, but changes in business fields cause a change in summary."]
    n13 --> n15
    end
```

- `repo.qa.503a17c2cb4bf179de0e` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/OverdueResource.java` ( rule 122 , entry 120 , context-1 121 ). `overdue/src/main/java/org/killbill/billing/overdue/api/DefaultOverdueApi.java`（call-target 61）。
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/OverdueResource.java` (entry declaration 120, actual call 122, subsequent return from the same method 124). `overdue/src/main/java/org/killbill/billing/overdue/api/DefaultOverdueApi.java` (static target declaration 61).
- `repo.qa.52c6521c6a8a5c9e32a7` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/OverdueResource.java` ( rule 122 , entry 120 , variant-1 100 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/OverdueResource.java` (entry declaration 120, actual call 122, subsequent return from the same method 124). `overdue/src/main/java/org/killbill/billing/overdue/api/DefaultOverdueApi.java` (static target declaration 61).
  Proposed change. Access boundary from `OverdueResource.getOverdueConfigJson` to getOverdueConfig. After building the response object, compute its digest with stable serialization and expose it through an optional field. Only business fields are included, excluding unstable values such as generation time.
  - T1。 The following use cases are executed by covering `OverdueResource.getOverdueConfigJson` `getOverdueConfig`. Rearrange fields for identical inputs, then modify a business field. Expected result. When reordered, the summary remains identical; when business fields change, the summary changes.
  - T2。 For the same business object, first use `getOverdueConfig` from `OverdueResource.getOverdueConfigJson`, then re-run the above test cases using `OverdueResource.getOverdueConfigXmlOriginal`. Expected result. When reordered, the summary remains identical; when business fields change, the summary changes.

#### F124

**`PluginInfoResource.getPluginsInfo`**

```mermaid
flowchart TD
    subgraph b ["Current business behavior"]
    n1["GET request → PluginInfoResource.getPluginsInfo · PluginInfoResource.java 84"]
    n2["pluginsInfoApi.getPluginsInfo() · PluginInfoResource.java 85"]
    n1 --> n2
    n3["Evidence ends at the call site · receiver_source_missing"]
    n2 -.-> n3
    n4["Store the result in result"]
    n2 --> n4
    n5["HTTP 200 OK · PluginInfoResource.java 88"]
    n4 -->|"If execution reaches this return"| n5
    end
    subgraph d ["Current behavior and proposed design"]
    n6["Current behavior · GET request → PluginInfoResource.getPluginsInfo · PluginInfoResource.java 84"]
    n7["Existing call · pluginsInfoApi.getPluginsInfo() · PluginInfoResource.java 85"]
    n6 --> n7
    n8["Evidence ends at the call site · receiver_source_missing"]
    n7 -.-> n8
    n9["Store the result in result"]
    n7 --> n9
    n10["HTTP 200 OK · PluginInfoResource.java 88"]
    n9 -->|"If execution reaches this return"| n10
    n11["Proposed change · Normalize successful data and return optional fingerprint"]
    n7 -.->|"Design rationale"| n11
    n12["Proposed acceptance T1 · Summary remains the same only when reordered, but changes in business fields cause a change in summary."]
    n11 --> n12
    end
```

- `repo.qa.2f55eab10aa3774bc452` · **Business Q&A**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PluginInfoResource.java` ( rule 85 – 87 , entry 84 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PluginInfoResource.java` (entry declaration 84, actual call 85, subsequent return from the same method 88).
- `repo.qa.c704f9ed975d6eed48d4` · **Architecture design**。 Original record source code location `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PluginInfoResource.java` ( rule 85 – 87 , entry 84 ).
  Checkpoint location in the diagram `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PluginInfoResource.java` (entry declaration 84, actual call 85, subsequent return from the same method 88).
  Proposed change. Access boundary from `PluginInfoResource.getPluginsInfo` to getPluginsInfo. After building the response object, compute its digest with stable serialization and expose it through an optional field. Only business fields are included, excluding unstable values such as generation time.
  - T1。 The following use cases are executed by covering `PluginInfoResource.getPluginsInfo` `getPluginsInfo`. Rearrange fields for identical inputs, then modify a business field. Expected result. When reordered, the summary remains identical; when business fields change, the summary changes.

<a name="complete-question-index"></a>
## Complete question index

Each row in the following tables corresponds to a `question_id`. The artifact link points to the Chinese line of this question, with the actual line numbers in three languages listed in parentheses, in the order: simplified Chinese／English／Hindi. If the local preview ignores line anchors, download JSONL and then use ID or line number retrieval. `rule_id` in scenario 2 can be queried at [design-rules.json](../outputs/20261202-200009-889082/design-rules.json).

<a name="section-195fdff40"></a>
### Business Q&A Index (Question 110)

| Question ID | Business Domain | Rules and Entries | Process Section | Outputs and Line Numbers |
|---|---|---|---|---|
| `repo.qa.509d700084a978c65b0b` | Payments and gateways | `switch-dispatch` · `PaymentResource.createComboPayment` | [F001](#f001) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L1)（1/2/3） |
| `repo.qa.de12a15433fc51fd267d` | Accounts and permissions | `workflow-call` · `AccountResource.createPaymentMethod` | [F031](#f031) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L4)（4/5/6） |
| `repo.qa.940f4c1eeec42394b63b` | Catalog and billable usage | `workflow-call` · `UsageResource.recordUsage` | [F066](#f066) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L7)（7/8/9） |
| `repo.qa.eace141f46a534d6cfbf` | Subscriptions and bundles | `workflow-call` · `SubscriptionResource.createSubscriptionWithAddOns` | [F049](#f049) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L10)（10/11/12） |
| `repo.qa.de71401386eb2a4401c8` | Subscriptions and bundles | `workflow-call` · `BundleResource.addBundleBlockingState` | [F050](#f050) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L13)（13/14/15） |
| `repo.qa.7779f822319d8679c179` | Catalog and billable usage | `workflow-call` · `CatalogResource.addSimplePlan` | [F067](#f067) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L16)（16/17/18） |
| `repo.qa.9faa7d57cc7b8f14811e` | Invoice payments and credits | `workflow-call` · `InvoiceResource.createMigrationInvoice` | [F079](#f079) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L19)（19/20/21） |
| `repo.qa.288a3f00de97ba47d60c` | Expiration configuration and plugin information | `workflow-call` · `OverdueResource.uploadOverdueConfigXmlOriginal` | [F122](#f122) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L22)（22/23/24） |
| `repo.qa.af156fec83ccd9499811` | Payments and gateways | `workflow-call` · `PaymentMethodResource.deletePaymentMethod` | [F002](#f002) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L25)（25/26/27） |
| `repo.qa.888121d85adcc792e3cd` | Invoice payments and credits | `workflow-call` · `InvoicePaymentResource.createChargebackReversal` | [F080](#f080) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L28)（28/29/30） |
| `repo.qa.1b329cf9d4d65595d4c2` | Payments and gateways | `workflow-call` · `PaymentGatewayResource.buildComboFormDescriptor` | [F003](#f003) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L31)（31/32/33） |
| `repo.qa.30752a26c1b168240429` | Payments and gateways | `workflow-call` · `TransactionResource.notifyStateChanged` | [F004](#f004) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L34)（34/35/36） |
| `repo.qa.1323b2d5349828052e51` | Invoice payments and credits | `workflow-call` · `CreditResource.createCredits` | [F081](#f081) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L37)（37/38/39） |
| `repo.qa.a1cd5369c5888442ef61` | Payments and gateways | `workflow-call` · `PaymentResource.cancelScheduledPaymentTransactionById` | [F005](#f005) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L40)（40/41/42） |
| `repo.qa.46316ede56e99c5a8520` | Accounts and permissions | `workflow-call` · `AccountResource.deleteAccountTags` | [F032](#f032) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L43)（43/44/45） |
| `repo.qa.5ff613bda99bd1b926e8` | Subscriptions and bundles | `workflow-call` · `SubscriptionResource.undoChangeSubscriptionPlan` | [F051](#f051) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L46)（46/47/48） |
| `repo.qa.88083210814819ebb88b` | Subscriptions and bundles | `workflow-call` · `BundleResource.pauseBundle` | [F052](#f052) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L49)（49/50/51） |
| `repo.qa.af560c964e852514a36e` | Catalog and billable usage | `workflow-call` · `CatalogResource.uploadCatalogXmlOriginal` | [F068](#f068) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L52)（52/53/54） |
| `repo.qa.ee7f94d8c9e4f09e5e11` | Invoice payments and credits | `workflow-call` · `InvoiceResource.createExternalCharges` | [F082](#f082) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L55)（55/56/57） |
| `repo.qa.00380e59616928ff2b3e` | Invoice payments and credits | `workflow-call` · `InvoicePaymentResource.createChargeback` | [F083](#f083) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L58)（58/59/60） |
| `repo.qa.350f564639a6369d21a3` | Accounts and permissions | `workflow-call` · `AccountResource.transferChildCreditToParent` | [F033](#f033) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L61)（61/62/63） |
| `repo.qa.515e6f0aff5737ad312a` | Subscriptions and bundles | `workflow-call` · `SubscriptionResource.addSubscriptionBlockingState` | [F053](#f053) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L64)（64/65/66） |
| `repo.qa.db8e986130d707680bae` | Subscriptions and bundles | `workflow-call` · `BundleResource.resumeBundle` | [F054](#f054) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L67)（67/68/69） |
| `repo.qa.7e388f74b0c7a20a58ca` | Catalog and billable usage | `workflow-call` · `CatalogResource.validateCatalogXml` | [F069](#f069) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L70)（70/71/72） |
| `repo.qa.f3e716df687b4fbabcbd` | Invoice payments and credits | `workflow-call` · `InvoiceResource.createTaxItems` | [F084](#f084) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L73)（73/74/75） |
| `repo.qa.d6d8f098cb4b57af3270` | Payments and gateways | `workflow-call` · `PaymentGatewayResource.processNotification` | [F006](#f006) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L76)（76/77/78） |
| `repo.qa.418a7f1393f6451852a7` | Accounts and permissions | `workflow-call` · `AccountResource.setDefaultPaymentMethod` | [F034](#f034) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L79)（79/80/81） |
| `repo.qa.4a0ee34c98b5a6b84b29` | Subscriptions and bundles | `workflow-call` · `SubscriptionResource.uncancelSubscriptionPlan` | [F055](#f055) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L82)（82/83/84） |
| `repo.qa.fd45a34917bb09785fed` | Subscriptions and bundles | `workflow-call` · `BundleResource.transferBundle` | [F056](#f056) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L85)（85/86/87） |
| `repo.qa.fc9ef734d65cfe0af795` | Catalog and billable usage | `workflow-call` · `CatalogResource.deleteCatalog` | [F070](#f070) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L88)（88/89/90） |
| `repo.qa.478ca0b6c8417d5ea3b5` | Invoice payments and credits | `workflow-call` · `InvoiceResource.deleteCBA` | [F085](#f085) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L91)（91/92/93） |
| `repo.qa.515db28ed2c45871bc21` | Accounts and permissions | `workflow-call` · `AccountResource.createAccount` | [F035](#f035) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L94)（94/95/96） |
| `repo.qa.92642fcb4415305997d9` | Invoice payments and credits | `workflow-call` · `InvoiceResource.commitInvoice` | [F086](#f086) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L97)（97/98/99） |
| `repo.qa.569f7ed852be5b39de37` | Accounts and permissions | `workflow-call` · `AccountResource.processPaymentByExternalKey` | [F036](#f036) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L100)（100/101/102） |
| `repo.qa.a6baacb4fb283e37caec` | Invoice payments and credits | `workflow-call` · `InvoiceResource.voidInvoice` | [F087](#f087) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L103)（103/104/105） |
| `repo.qa.2fe517730646721589c6` | Invoice payments and credits | `workflow-call` · `InvoiceResource.createInstantPayment` | [F088](#f088) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L106)（106/107/108） |
| `repo.qa.faf7e79f921bdbc163e7` | Accounts and permissions | `workflow-call` · `AccountResource.getBlockingStateAuditLogsWithHistory` | [F037](#f037) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L109)（109/110/111） |
| `repo.qa.77b35d463a8548b62f8c` | Tags and custom fields | `workflow-call` · `CustomFieldResource.getCustomFieldAuditLogsWithHistory` | [F111](#f111) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L112)（112/113/114） |
| `repo.qa.8982b85031a952dbcd61` | Invoice payments and credits | `workflow-call` · `InvoiceItemResource.getInvoiceItemAuditLogsWithHistory` | [F089](#f089) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L115)（115/116/117） |
| `repo.qa.f63793b3e9b6bc52fb1e` | Invoice payments and credits | `workflow-call` · `InvoicePaymentResource.getInvoicePaymentAuditLogsWithHistory` | [F090](#f090) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L118)（118/119/120） |
| `repo.qa.a04e26684ce30f086391` | Payments and gateways | `workflow-call` · `PaymentMethodResource.getPaymentMethodAuditLogsWithHistory` | [F007](#f007) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L121)（121/122/123） |
| `repo.qa.7a818dab6a44fc9673d8` | Payments and gateways | `workflow-call` · `PaymentResource.getPaymentAttemptAuditLogsWithHistory` | [F008](#f008) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L124)（124/125/126） |
| `repo.qa.5a4b4738eed414d2e41d` | Subscriptions and bundles | `workflow-call` · `SubscriptionResource.getSubscriptionEventAuditLogsWithHistory` | [F057](#f057) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L127)（127/128/129） |
| `repo.qa.3248bbf1b969316260be` | Tags and custom fields | `workflow-call` · `TagDefinitionResource.getTagDefinitionAuditLogsWithHistory` | [F112](#f112) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L130)（130/131/132） |
| `repo.qa.06faf76bc3bbcee24fc1` | Payments and gateways | `workflow-call` · `TransactionResource.getPaymentByTransactionExternalKey` | [F009](#f009) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L133)（133/134/135） |
| `repo.qa.6508a9a4656b781abc24` | Invoice payments and credits | `workflow-call` · `InvoiceResource.getInvoiceAuditLogsWithHistory` | [F091](#f091) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L136)（136/137/138） |
| `repo.qa.da4b156f3fbba20b664b` | Tags and custom fields | `workflow-call` · `TagResource.getTagAuditLogsWithHistory` | [F113](#f113) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L139)（139/140/141） |
| `repo.qa.5308efe761fc7049ddb9` | Subscriptions and bundles | `workflow-call` · `BundleResource.getBundleAuditLogsWithHistory` | [F058](#f058) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L142)（142/143/144） |
| `repo.qa.503a17c2cb4bf179de0e` | Expiration configuration and plugin information | `workflow-call` · `OverdueResource.getOverdueConfigJson` | [F123](#f123) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L145)（145/146/147） |
| `repo.qa.2f55eab10aa3774bc452` | Expiration configuration and plugin information | `workflow-call` · `PluginInfoResource.getPluginsInfo` | [F124](#f124) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L148)（148/149/150） |
| `repo.qa.b20d4952d3f663c0d8ec` | Payments and gateways | `workflow-call` · `PaymentBusEventHandler.processPaymentEvent` | [F010](#f010) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L151)（151/152/153） |
| `repo.qa.a179cfe41dda6978aa87` | Catalog and billable usage | `workflow-call` · `CatalogResource.getPriceListForSubscriptionAndDate` | [F071](#f071) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L154)（154/155/156） |
| `repo.qa.6a5b3a28f091dc477e0d` | Catalog and billable usage | `workflow-call` · `UsageResource.getAllUsage` | [F072](#f072) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L157)（157/158/159） |
| `repo.qa.8be797803d62364d8a12` | Invoice payments and credits | `workflow-call` · `InvoiceListener.handleChildrenInvoiceCreationEvent` | [F092](#f092) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L160)（160/161/162） |
| `repo.qa.1d5e311b25a33add3a67` | Invoice payments and credits | `workflow-call` · `CreditResource.getCredit` | [F093](#f093) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L163)（163/164/165） |
| `repo.qa.993c55fe6ef89e6993ab` | Accounts and permissions | `workflow-call` · `AccountResource.getAccountEmailAuditLogsWithHistory` | [F038](#f038) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L166)（166/167/168） |
| `repo.qa.d8e95a334b836d297fbb` | Tags and custom fields | `workflow-call` · `CustomFieldResource.getCustomFields` | [F114](#f114) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L169)（169/170/171） |
| `repo.qa.93c5e1a7f57fe937685b` | Invoice payments and credits | `workflow-call` · `InvoiceItemResource.getCustomFields` | [F094](#f094) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L172)（172/173/174） |
| `repo.qa.4ae3bd4bcab9bf47d869` | Invoice payments and credits | `workflow-call` · `InvoicePaymentResource.getCustomFields` | [F095](#f095) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L175)（175/176/177） |
| `repo.qa.f2fa48903003819cd599` | Payments and gateways | `workflow-call` · `PaymentMethodResource.getPaymentMethods` | [F011](#f011) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L178)（178/179/180） |
| `repo.qa.fab9e5e9f10d3f548399` | Payments and gateways | `workflow-call` · `PaymentResource.getPaymentAuditLogsWithHistory` | [F012](#f012) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L181)（181/182/183） |
| `repo.qa.f77631dd7e7df261798c` | Subscriptions and bundles | `workflow-call` · `SubscriptionResource.getSubscriptionAuditLogsWithHistory` | [F059](#f059) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L184)（184/185/186） |
| `repo.qa.1370621d9ced35b9f4d6` | Tags and custom fields | `workflow-call` · `TagDefinitionResource.getTagDefinitions` | [F115](#f115) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L187)（187/188/189） |
| `repo.qa.5e1d292b99b83e0f3ee0` | Payments and gateways | `workflow-call` · `TransactionResource.getTransactionAuditLogsWithHistory` | [F013](#f013) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L190)（190/191/192） |
| `repo.qa.5b7e3b355e3910ec5339` | Invoice payments and credits | `workflow-call` · `InvoiceResource.getInvoiceByNumber` | [F096](#f096) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L193)（193/194/195） |
| `repo.qa.49eacab8f2dc1b0cb4bf` | Tags and custom fields | `workflow-call` · `TagResource.getTags` | [F116](#f116) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L196)（196/197/198） |
| `repo.qa.97e344898484e3ea4cde` | Subscriptions and bundles | `workflow-call` · `BundleResource.getCustomFields` | [F060](#f060) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L199)（199/200/201） |
| `repo.qa.ec0264a61a85a959b184` | Catalog and billable usage | `workflow-call` · `CatalogResource.getAvailableBasePlans` | [F073](#f073) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L202)（202/203/204） |
| `repo.qa.d2614aba39af913c8d8a` | Catalog and billable usage | `workflow-call` · `UsageResource.getUsage` | [F074](#f074) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L205)（205/206/207） |
| `repo.qa.cf4f0bef68fda6f2e72d` | Accounts and permissions | `workflow-call` · `AccountResource.getAccountAuditLogsWithHistory` | [F039](#f039) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L208)（208/209/210） |
| `repo.qa.88fce8b16725263d92dd` | Tags and custom fields | `workflow-call` · `CustomFieldResource.searchCustomFields` | [F117](#f117) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L211)（211/212/213） |
| `repo.qa.def648ef1ce9b326dd19` | Invoice payments and credits | `workflow-call` · `InvoiceItemResource.createInvoiceItemCustomFields` | [F097](#f097) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L214)（214/215/216） |
| `repo.qa.e2f2531b1e0aca1eebc6` | Payments and gateways | `workflow-call` · `PaymentMethodResource.searchPaymentMethods` | [F014](#f014) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L217)（217/218/219） |
| `repo.qa.7b2b5dc513c40f307976` | Payments and gateways | `workflow-call` · `PaymentResource.getCustomFields` | [F015](#f015) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L220)（220/221/222） |
| `repo.qa.4026e796acd309961d46` | Tags and custom fields | `workflow-call` · `TagDefinitionResource.getTagDefinition` | [F118](#f118) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L223)（223/224/225） |
| `repo.qa.eb7f0e98a818c99e75af` | Payments and gateways | `workflow-call` · `TransactionResource.getCustomFields` | [F016](#f016) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L226)（226/227/228） |
| `repo.qa.2cb12d91f01626852e3f` | Invoice payments and credits | `workflow-call` · `InvoiceResource.getInvoiceByItemId` | [F098](#f098) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L229)（229/230/231） |
| `repo.qa.4e46599ee64388108815` | Tags and custom fields | `workflow-call` · `TagResource.searchTags` | [F119](#f119) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L232)（232/233/234） |
| `repo.qa.44b7c0171fdfbfa1de93` | Catalog and billable usage | `workflow-call` · `CatalogResource.getCatalogXmlOriginal` | [F075](#f075) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L235)（235/236/237） |
| `repo.qa.99e1d899709910adfc66` | Accounts and permissions | `workflow-call` · `AccountResource.getPaymentMethodsForAccount` | [F040](#f040) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L238)（238/239/240） |
| `repo.qa.3df649b7dad561d3330e` | Invoice payments and credits | `workflow-call` · `InvoiceItemResource.deleteInvoiceItemCustomFields` | [F099](#f099) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L241)（241/242/243） |
| `repo.qa.1f07195cecd530b0c945` | Payments and gateways | `workflow-call` · `PaymentMethodResource.getCustomFields` | [F017](#f017) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L244)（244/245/246） |
| `repo.qa.553e3f678eb51450ae54` | Payments and gateways | `workflow-call` · `PaymentResource.createPaymentCustomFields` | [F018](#f018) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L247)（247/248/249） |
| `repo.qa.ea131f35eea12f92b313` | Subscriptions and bundles | `workflow-call` · `SubscriptionResource.getCustomFields` | [F061](#f061) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L250)（250/251/252） |
| `repo.qa.f31e5d45877ecfb0c116` | Tags and custom fields | `workflow-call` · `TagDefinitionResource.createTagDefinition` | [F120](#f120) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L253)（253/254/255） |
| `repo.qa.dc03f4beaaf7d5787976` | Invoice payments and credits | `workflow-call` · `InvoiceResource.getInvoiceAsHTML` | [F100](#f100) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L256)（256/257/258） |
| `repo.qa.38e40b9a810de37b22e0` | Accounts and permissions | `workflow-call` · `AccountResource.getAccountAuditLogs` | [F041](#f041) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L259)（259/260/261） |
| `repo.qa.abd0279bf397f1f02f36` | Invoice payments and credits | `workflow-call` · `InvoiceItemResource.getTags` | [F101](#f101) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L262)（262/263/264） |
| `repo.qa.5e03fee6b26df65846e8` | Invoice payments and credits | `workflow-call` · `InvoicePaymentResource.getInvoicePayment` | [F102](#f102) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L265)（265/266/267） |
| `repo.qa.33a71c57dbc2a6a06777` | Payments and gateways | `workflow-call` · `PaymentResource.deletePaymentCustomFields` | [F019](#f019) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L268)（268/269/270） |
| `repo.qa.65f8e635d3bb0fd283cf` | Tags and custom fields | `workflow-call` · `TagDefinitionResource.deleteTagDefinition` | [F121](#f121) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L271)（271/272/273） |
| `repo.qa.35c356ee5906ed87125b` | Invoice payments and credits | `workflow-call` · `InvoiceResource.getCustomFields` | [F103](#f103) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L274)（274/275/276） |
| `repo.qa.7bfe14c4a1190c60ff05` | Subscriptions and bundles | `workflow-call` · `BundleResource.getTags` | [F062](#f062) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L277)（277/278/279） |
| `repo.qa.c4048c062df572bae099` | Catalog and billable usage | `workflow-call` · `CatalogResource.getPlanForSubscriptionAndDate` | [F076](#f076) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L280)（280/281/282） |
| `repo.qa.3ce16974e8525c013b88` | Accounts and permissions | `workflow-call` · `AccountResource.getPaymentsForAccount` | [F042](#f042) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L283)（283/284/285） |
| `repo.qa.ed0572051d832cb94557` | Invoice payments and credits | `workflow-call` · `InvoiceItemResource.createInvoiceItemTags` | [F104](#f104) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L286)（286/287/288） |
| `repo.qa.1cc59106a3cd3f94f4c6` | Invoice payments and credits | `workflow-call` · `InvoicePaymentResource.getTags` | [F105](#f105) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L289)（289/290/291） |
| `repo.qa.a32237904f55e575e54b` | Payments and gateways | `workflow-call` · `PaymentResource.chargebackReversalPayment` | [F020](#f020) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L292)（292/293/294） |
| `repo.qa.a8cbcc6e8d81e0b3c88b` | Payments and gateways | `workflow-call` · `TransactionResource.getTags` | [F021](#f021) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L295)（295/296/297） |
| `repo.qa.6d0d1e389572c87ec880` | Subscriptions and bundles | `workflow-call` · `BundleResource.createBundleTags` | [F063](#f063) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L298)（298/299/300） |
| `repo.qa.4930a6542d8998c807e8` | Catalog and billable usage | `workflow-call` · `CatalogResource.getPhaseForSubscriptionAndDate` | [F077](#f077) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L301)（301/302/303） |
| `repo.qa.ac0ccc5664ea82c85fb1` | Accounts and permissions | `workflow-call` · `AccountResource.getBlockingStates` | [F043](#f043) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L304)（304/305/306） |
| `repo.qa.67b3a246c5765b989c89` | Invoice payments and credits | `workflow-call` · `InvoiceItemResource.deleteInvoiceItemTags` | [F106](#f106) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L307)（307/308/309） |
| `repo.qa.b270faf2836efbfae78f` | Invoice payments and credits | `workflow-call` · `InvoicePaymentResource.createInvoicePaymentTags` | [F107](#f107) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L310)（310/311/312） |
| `repo.qa.7ab025bbe1a39b3bc097` | Payments and gateways | `workflow-call` · `PaymentMethodResource.getPaymentMethod` | [F022](#f022) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L313)（313/314/315） |
| `repo.qa.10490e2885ac0c44a32c` | Subscriptions and bundles | `workflow-call` · `SubscriptionResource.getTags` | [F064](#f064) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L316)（316/317/318） |
| `repo.qa.4b2a56ece20fa9271bda` | Payments and gateways | `workflow-call` · `TransactionResource.createTransactionTags` | [F023](#f023) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L319)（319/320/321） |
| `repo.qa.67cb65ec2624c0d03513` | Subscriptions and bundles | `workflow-call` · `BundleResource.deleteBundleTags` | [F065](#f065) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L322)（322/323/324） |
| `repo.qa.2377c36293e37c32ebf8` | Catalog and billable usage | `workflow-call` · `CatalogResource.getProductForSubscriptionAndDate` | [F078](#f078) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L325)（325/326/327） |
| `repo.qa.c8f765accd951d6dfae1` | Accounts and permissions | `workflow-call` · `AccountResource.addAccountBlockingState` | [F044](#f044) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L328)（328/329/330） |

<a name="section-be933f874"></a>
### Architecture Design Index (Question 50)

| Question ID | Business Domain | Rules and Entries | Process Section | Outputs and Line Numbers |
|---|---|---|---|---|
| `repo.qa.c1ca16ab2cc6bc3b727c` | Payments and gateways | `schedule-cancel` · `PaymentResource.cancelScheduledPaymentTransactionById` · `design.f26e3790f92b4e69a348` | [F024](#f024) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L1)（1/2/3） |
| `repo.qa.52c6521c6a8a5c9e32a7` | Expiration configuration and plugin information | `fingerprint` · `OverdueResource.getOverdueConfigJson` · `design.e2af924caecc6f0dfd71` | [F123](#f123) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L4)（4/5/6） |
| `repo.qa.883c1f2d79757b092347` | Payments and gateways | `preview` · `PaymentResource.refundPayment` · `design.0343105304aa79e4a657` | [F025](#f025) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L7)（7/8/9） |
| `repo.qa.5e6e4b8a66cf3cb5de42` | Expiration configuration and plugin information | `version` · `OverdueResource.uploadOverdueConfigXmlOriginal` · `design.3bf7f6373cf356833c26` | [F122](#f122) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L10)（10/11/12） |
| `repo.qa.99245affae94687eae4f` | Payments and gateways | `validation` · `PaymentResource.captureAuthorization` · `design.6dc987338ce8d982ebdc` | [F026](#f026) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L13)（13/14/15） |
| `repo.qa.ec6f77158e525dd1e494` | Invoice payments and credits | `projection` · `InvoiceResource.getInvoiceByNumber` · `design.628ba7f2eaadc3fa90fb` | [F108](#f108) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L16)（16/17/18） |
| `repo.qa.5840a6888fbe82d3c227` | Payments and gateways | `audit` · `PaymentResource.chargebackReversalPayment` · `design.1450c9825d8ed851e767` | [F020](#f020) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L19)（19/20/21） |
| `repo.qa.9cd81f4a8a09843d9974` | Payments and gateways | `validation` · `PaymentResource.completeTransaction` · `design.cc6eb845c856da6f0e7a` | [F027](#f027) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L22)（22/23/24） |
| `repo.qa.e6609c2e6d34f73165d8` | Payments and gateways | `audit` · `PaymentResource.chargebackPayment` · `design.5bc0a5fd97f1fcee33f2` | [F028](#f028) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L25)（25/26/27） |
| `repo.qa.96ed31c22108f9151ffc` | Payments and gateways | `projection` · `PaymentMethodResource.getPaymentMethod` · `design.a52d52217a8822bd20fa` | [F022](#f022) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L28)（28/29/30） |
| `repo.qa.e635b16993db6417eb0a` | Accounts and permissions | `retry` · `AccountResource.processPaymentByExternalKey` · `design.9bb52916bbdeb9ceb1fe` | [F036](#f036) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L31)（31/32/33） |
| `repo.qa.b83eb07f5a637b2e3839` | Payments and gateways | `version` · `PaymentResource.voidPayment` · `design.651bc0b0ab68c2876119` | [F029](#f029) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L34)（34/35/36） |
| `repo.qa.3a784ab8c298c94e8491` | Catalog and billable usage | `projection` · `CatalogResource.getCatalogXmlOriginal` · `design.7df44ef8f2e30271736f` | [F075](#f075) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L37)（37/38/39） |
| `repo.qa.3c072531438af21309df` | Accounts and permissions | `projection` · `AccountResource.getAccount` · `design.3842832ce6a366b93b25` | [F045](#f045) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L40)（40/41/42） |
| `repo.qa.50e25842cd55f74cd86d` | Accounts and permissions | `retry` · `AccountResource.createPaymentMethod` · `design.0fbf20edd0d498af4837` | [F031](#f031) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L43)（43/44/45） |
| `repo.qa.9ce27845206afd1c2533` | Accounts and permissions | `version` · `AccountResource.deleteAccountTags` · `design.e1ee76eb48f8ca877cde` | [F032](#f032) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L46)（46/47/48） |
| `repo.qa.393273b7e06e5949cd54` | Catalog and billable usage | `ordering` · `UsageResource.recordUsage` · `design.73dd158f0c6abbae939f` | [F066](#f066) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L49)（49/50/51） |
| `repo.qa.5ac9f1b032f3ef3cf980` | Accounts and permissions | `audit` · `AccountResource.transferChildCreditToParent` · `design.3421f7d1ab229a7947a1` | [F033](#f033) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L52)（52/53/54） |
| `repo.qa.54d3b8de26215b2008b0` | Invoice payments and credits | `reconcile` · `InvoiceResource.createTaxItems` · `design.38ace1bf85ebb011360e` | [F084](#f084) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L55)（55/56/57） |
| `repo.qa.c2f292ffa7a1cab18519` | Payments and gateways | `delivery` · `PaymentGatewayResource.buildComboFormDescriptor` · `design.7f223e409962c5f10db6` | [F003](#f003) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L58)（58/59/60） |
| `repo.qa.0309744014a0ba281f55` | Catalog and billable usage | `diagnostic` · `CatalogResource.validateCatalogXml` · `design.e12a13ca5a1b0185afcb` | [F069](#f069) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L61)（61/62/63） |
| `repo.qa.94d30d6c7c5af361c92a` | Subscriptions and bundles | `schedule` · `BundleResource.resumeBundle` · `design.77d4ed66527df043940f` | [F054](#f054) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L64)（64/65/66） |
| `repo.qa.553f34a6749ce69dab42` | Accounts and permissions | `history` · `AccountResource.getBlockingStateAuditLogsWithHistory` · `design.e5b2cf3eb92b76574c23` | [F037](#f037) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L67)（67/68/69） |
| `repo.qa.d9a8725adb69861c8e36` | Payments and gateways | `projection` · `TransactionResource.getPaymentByTransactionExternalKey` · `design.c0a9c50312b60ae16a8f` | [F030](#f030) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L70)（70/71/72） |
| `repo.qa.85b0754f79559b4e472c` | Tags and custom fields | `page` · `CustomFieldResource.getCustomFields` · `design.33dbadd40f184b152463` | [F114](#f114) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L73)（73/74/75） |
| `repo.qa.ff958c9a66b8b3138fb2` | Accounts and permissions | `validation` · `AccountResource.refreshPaymentMethods` · `design.26dfbe121cace0ba10d9` | [F046](#f046) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L76)（76/77/78） |
| `repo.qa.fbd572e52700f2c0acb0` | Accounts and permissions | `idempotency` · `AccountResource.addEmail` · `design.5691683568050b8e294d` | [F047](#f047) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L79)（79/80/81） |
| `repo.qa.0a9c4b8fe5df66559d14` | Catalog and billable usage | `empty-envelope` · `CatalogResource.getAvailableBasePlans` · `design.41f221fde385a83eca79` | [F073](#f073) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L82)（82/83/84） |
| `repo.qa.13ddfd99c99e08457fc2` | Payments and gateways | `selection-provenance` · `PaymentMethodResource.getPaymentMethods` · `design.e8b2681176508fa7b80f` | [F011](#f011) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L85)（85/86/87） |
| `repo.qa.356938b8cce294bc82a8` | Subscriptions and bundles | `retry` · `SubscriptionResource.createSubscriptionWithAddOns` · `design.ed375e7b2c2441834d81` | [F049](#f049) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L88)（88/89/90） |
| `repo.qa.13666b8e1818b00f1315` | Payments and gateways | `ordering` · `TransactionResource.notifyStateChanged` · `design.71f1b33bab4327d8042e` | [F004](#f004) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L91)（91/92/93） |
| `repo.qa.b66c19938b3e1907ee51` | Invoice payments and credits | `audit` · `InvoiceResource.commitInvoice` · `design.5e3369ff1f2b7cba3889` | [F086](#f086) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L94)（94/95/96） |
| `repo.qa.57a18fef6a2e48bea45e` | Catalog and billable usage | `reconcile` · `UsageResource.getAllUsage` · `design.db9a71949e06fa922ee5` | [F072](#f072) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L97)（97/98/99） |
| `repo.qa.eaae34227d0abc8cc653` | Accounts and permissions | `projection` · `AccountResource.getPaymentMethodsForAccount` · `design.0ce77fbf9f43f3779c55` | [F040](#f040) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L100)（100/101/102） |
| `repo.qa.c704f9ed975d6eed48d4` | Expiration configuration and plugin information | `fingerprint` · `PluginInfoResource.getPluginsInfo` · `design.f77aeef240d0d82459f9` | [F124](#f124) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L103)（103/104/105） |
| `repo.qa.a733a0e0bba432581097` | Catalog and billable usage | `diagnostics` · `CatalogResource.getPlanForSubscriptionAndDate` · `design.82e72d2c4fe66f25b48c` | [F076](#f076) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L106)（106/107/108） |
| `repo.qa.d010baec8edb432b05e7` | Invoice payments and credits | `empty-envelope` · `InvoiceResource.getPaymentsForInvoice` · `design.c1a681015a859baa393f` | [F109](#f109) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L109)（109/110/111） |
| `repo.qa.2f86c80ce232d9f3eca1` | Subscriptions and bundles | `retry` · `BundleResource.addBundleBlockingState` · `design.ab0af94d17d62e6f8622` | [F050](#f050) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L112)（112/113/114） |
| `repo.qa.d88c0ed9fdfc5ccd3fea` | Payments and gateways | `version` · `PaymentMethodResource.deletePaymentMethod` · `design.01f60c3f0e48a73f8ed1` | [F002](#f002) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L115)（115/116/117） |
| `repo.qa.c3a905bb28185391a9fb` | Payments and gateways | `ordering` · `PaymentGatewayResource.processNotification` · `design.243067ec77ecce387471` | [F006](#f006) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L118)（118/119/120） |
| `repo.qa.f73fbd2f647accf76131` | Subscriptions and bundles | `audit` · `BundleResource.transferBundle` · `design.9721aaa0866d6c4c56c3` | [F056](#f056) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L121)（121/122/123） |
| `repo.qa.679868ebc1199cd1d922` | Accounts and permissions | `page` · `AccountResource.getInvoicesForAccountPaginated` · `design.67dccec506a0dc335035` | [F048](#f048) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L124)（124/125/126） |
| `repo.qa.a7650db798deb7dec579` | Catalog and billable usage | `retry` · `CatalogResource.addSimplePlan` · `design.f69fe5a7f26666d0703e` | [F067](#f067) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L127)（127/128/129） |
| `repo.qa.89e02d2533f2e9e3df11` | Catalog and billable usage | `version` · `CatalogResource.uploadCatalogXmlOriginal` · `design.1d7992d1e87252674174` | [F068](#f068) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L130)（130/131/132） |
| `repo.qa.64566462432b24ef2697` | Payments and gateways | `ordering` · `PaymentBusEventHandler.processPaymentEvent` · `design.41dbab1ff9b1bf4a2876` | [F010](#f010) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L133)（133/134/135） |
| `repo.qa.6a134b5baaa0e508604f` | Subscriptions and bundles | `projection` · `BundleResource.getCustomFields` · `design.61b459733719b554fdb2` | [F060](#f060) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L136)（136/137/138） |
| `repo.qa.ffc1d6673d27e9a71117` | Invoice payments and credits | `page` · `InvoiceResource.getInvoices` · `design.dd7d36508d140e2b9d56` | [F110](#f110) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L139)（139/140/141） |
| `repo.qa.d24cd7ffd7bac3e4078c` | Invoice payments and credits | `retry` · `InvoiceResource.createMigrationInvoice` · `design.550dce6469a9f8cf6fc2` | [F079](#f079) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L142)（142/143/144） |
| `repo.qa.65befe6568f28cc8f90a` | Invoice payments and credits | `version` · `InvoiceResource.deleteCBA` · `design.1b9fc6e853654ec4e45d` | [F085](#f085) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L145)（145/146/147） |
| `repo.qa.946e33f1ba346e3f004e` | Invoice payments and credits | `ordering` · `InvoiceListener.handleChildrenInvoiceCreationEvent` · `design.a9cac37645a7d94dcd00` | [F092](#f092) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L148)（148/149/150） |
