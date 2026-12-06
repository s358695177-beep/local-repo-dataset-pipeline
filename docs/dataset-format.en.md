# System design and data format

**English** · [简体中文](dataset-format.md) · [हिन्दी](dataset-format.hi.md)

Every JSONL line is one record in one language. The Chinese, English and Hindi versions of the same question are stored on separate lines.

[JSON Schema](../schemas/record.schema.json)

<a name="system-workflow"></a>
## Pipeline

The CLI reads `--repo` and `--commit`, then creates a timestamped run. Tree-sitter parses complete Java files from the pinned Git commit. It discovers JAX-RS and Spring MVC routes and event handlers, follows resolvable calls, and reports unresolved boundaries. Evidence is read from Git by repository-relative path and exact line range.

In `--auto-pilot`, the generator selects business calls, conditions, branches and results. It saves designs grounded in the discovered source to `design-rules.json`, then uses the same structured facts to compose all three languages. With `--requirement-file`, source search ranks relevant entries and downstream code for the input requirement. The local model uses the verified evidence to create a plan. Its report lists ambiguous candidates and evidence gaps when it cannot identify a reliable target.

```mermaid
flowchart LR
  A["Local repository at a pinned Git commit"] --> C["discover_flows.py"]
  C --> D["--auto-pilot"] --> V["source_evidence.py"] --> E["compose_automatic_qa.py"] --> F["dataset_validation.py"] --> G["split_dataset.py"]
  C --> H["--requirement-file"] --> I["design_source_search.py"] --> W["source_evidence.py"] --> J["local_model_backend.py"] --> K["design_plan_content.py"]
```

[Generation CLI](../src/data_pipeline/generate_dataset.py) · [Git excerpt verification](../src/source_analysis/source_evidence.py) · [Call graph](../src/source_analysis/discover_flows.py) · [Automatic generation](../src/qa_generation/automatic_question_generation.py) · [Design rules](../src/qa_generation/design_rules.py) · [Trilingual composition](../src/qa_generation/compose_automatic_qa.py) · [External requirements](../src/qa_generation/requirement_design.py) · [Source search](../src/source_analysis/design_source_search.py)

<a name="implementation-and-test-map"></a>
## Implementation and test map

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

<a name="shared-fields"></a>
## Shared fields

| Field | Purpose |
|---|---|
| `schema_version` | Version `1.2.0` stores ordered traces. Validation also supports the older `1.1.0` trilingual and `1.0.0` Chinese-English records. |
| `record_id` | Unique for one record. A question’s three language versions have separate `record_id` values. |
| `question_id` | Shared by all language versions of one question. Historical records may omit this field. |
| `group_id` | Source group used to prevent leakage across train and test. |
| `workflow_id` | `workflow_id` identifies a business flow for coverage reporting. |
| `task_type` | `business_qa` covers current behavior. `architecture_design` proposes changes. |
| `language` | `zh-CN`, `en` or `hi`. Code symbols and evidence retain their original form. |
| `usage` | `generated_candidate` marks generated records. `reference_evaluation` marks historical reference samples. |
| `source` | Repository URL and pinned Git commit SHA. |
| `input` | Question or requirement given to the model. |
| `evidence` | Each item has a record-local `evidence_id`, repository-relative `file_path`, inclusive `start_line` and `end_line`, and original `code`. |
| `output` | The expected response. Its shape depends on `task_type`. |

<a name="the-two-output-formats"></a>
## Business and design content

In business Q&A, `answer` gives the result and `facts[]` cites supporting code. In order, `reasoning_trace[]` records the `condition_or_call`, `conclusion` and matching `evidence_ids` for each step.

In design Q&A, `summary` describes the solution. `current_facts[]` describes behavior seen in the pinned source, and `proposed_changes[]` describes what would change. Both use `statement` and `evidence_ids`. `constraints[]` records constraints. Each `acceptance_checks[]` entry uses `scenario` for the trigger and `expected` for the observable result. `design_trace[]` links `observation`, `constraint`, `decision` and `evidence_ids`. Design acceptance describes future implementation tests.

<a name="optional-metadata-on-lookup-results"></a>
### Optional lookup metadata

Each entry and its variants are inspected separately, using response declarations and successful returns. The `lookup_response` metadata preserves the evidence, response shape and known failure or empty paths.

| Response shape | Proposed change with `includeLookupMeta=true` |
|---|---|
| XML or top-level JSON array | Preserve status, media type and body. Add `X-Lookup-Match: FOUND`. |
| Confirmed JSON object | Preserve the existing fields, media type and status. Add `lookupMeta.matchState=FOUND`. |
| Unknown | Document the gap. A response header can preserve the body when the HTTP boundary is confirmed. If it is not confirmed, verify the return value and protocol before choosing where to put metadata. |

Each design covers the flag omitted, explicitly disabled, and enabled on a match, plus existing errors when supported by evidence. An `EMPTY` acceptance case requires an explicit successful empty branch in the source.

[Example design rules](../outputs/killbill-regeneration-reference/design-rules.json)

<a name="validation-and-dataset-split"></a>
## Coverage, validation and splitting

The call graph report records 1,702 parsed Java files. Among selected business questions, 108 are HTTP entries and 2 are event handlers. Among design questions, 48 are HTTP entries and 2 are event handlers. Payment, account, catalog, invoice, subscription and bundle operations recur. The 50 designs use 19 rule types, including projection, versioning, retry, auditing and ordering. This distribution shows the coverage and its concentration on HTTP interfaces.

The validator checks the JSON Schema, citation IDs, repository-relative paths, inclusive line ranges, source code, and agreement across the three language records. Git verification checks excerpts and association with the records. Semantic review evaluates the interpretation and design separately. The tool deduplicates equivalent operations or design decisions and groups questions with the same underlying operation and evidence.

Combining both tasks, the splitter keeps each `group_id` in one partition. With a fixed seed, it targets an 80/20 question ratio and seeks a matching task mix. It checks disjoint `group_id`, `question_id` and `record_id` sets. The train and test files contain the original JSONL lines in their original relative order. The manifest keeps its historical `source_batch` after relocation through `release-layout.json`.

[Validator](../src/data_pipeline/dataset_validation.py) · [Splitter](../src/data_pipeline/split_dataset.py) · [Formal generation report](../outputs/killbill-formal-release/generation-report.json)

<a name="alpaca-export"></a>
## Alpaca export

Alpaca uses the existing ordered split. Every `instruction` is the original `input`, every Alpaca `input` is the serialized `evidence`, and every Alpaca `output` is the complete serialized `output` object. The registry maps `prompt`, `query` and `response` to these columns. Re-splitting updates the exports; export-only preserves the source JSONL and manifest. The formal model training used the original format.

[First-run commands](../README.md#first-run-setup) · [Alpaca export command](../README.md#question-bank-and-alpaca-export)
