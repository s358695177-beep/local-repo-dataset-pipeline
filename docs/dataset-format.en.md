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

[Go to first-run and export commands](../README.md#first-run-setup)
