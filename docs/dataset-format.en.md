# Data Format for the Two Repository Training Tasks

**English** · [简体中文](dataset-format.md) · [हिन्दी](dataset-format.hi.md)

Data uses UTF-8 JSON Lines ( JSONL ), and each line is an independent unigram sample. Simplified Chinese, English, and Hindi are all evaluable; samples based on shared source code are grouped into the same source group.

<a name="system-workflow"></a>
## System workflow

1. [Unified Entry](../src/generate_dataset.py) Parse `--repo` and `--commit` into fixed Git commits, and create a timestamp directory. [Source Code Scan](../src/scan_source.py) Build the index using file and overlapping line windows. [Process Discovery](../src/discover_flows.py) Identify JAX-RS, Spring MVC, and event entrances with Java AST, track resolved calls, and record unresolved targets.
2. [Automated Question Generation](../src/automatic_question_generation.py) Prioritize primary business calls, with clear conditions and results. [Design Rules](../src/design_rules.py) Infer mechanisms such as projection, retry, versioning, auditing, and sorting from the current run's call and branch. `design-rules.json` With repository, commit, evidence, and variants, read back from disk and recheck.
3. [External requirements](../src/requirement_design.py) Through [Source code retrieval](../src/design_source_search.py) search for candidates by business object, entry action, symbol, and branch, then obtain downstream implementations along the graph. Each segment is located by index and compared to a fixed commit. The report distinguishes confirmed calls and source code candidates, preserving ambiguities and missing locations. [Local model client](../src/local_model_client.py) Start [Offline model backend](../finetuning/local_model_backend.py), read the original requirements and evidence.
4. [Automated Q&A Assembly](../src/compose_automatic_qa.py) Combine business facts based on the selected call, conditions, and return results; combine design decisions and item-by-item acceptance based on rules and evidence. Three languages use the same set of selected facts and evidence. [Design Scheme Generation and Presentation](../src/design_plan_content.py) Responsible for external requirements.
5. [Release verification](../src/dataset_validation.py) Check Schema, evidence references, identifiers and evidence consistent with the same question language, as well as the correspondence between design records and verified rules. After batch release, [Divider](../src/split_dataset.py) generates training and test data by source group JSONL. External single-item generation is retained as an independent solution.

<a name="shared-fields"></a>
## Shared fields

| Field | Meaning |
|---|---|
| `schema_version` | `1.2.0` Business Q&A must include ordered derivation. The validator continues to accept `1.1.0` multilingual records and `1.0.0` Chinese-English records. |
| `record_id` | Unique identifier for a single sample. Three versions in each of the three languages for the same question. |
| `question_id` | Indicator that the language versions of the same question are shared. For automated question generation and external requirements, historical records can be omitted. |
| `group_id` | Source group for data partitioning. Samples sharing critical business rules, identical requirements, or translation relationships are grouped together. |
| `workflow_id` | Business process identifier, such as `accountresource.payallinvoices`, used to summarize coverage by process. |
| `task_type` | `business_qa` indicates existing business rule Q&A, `architecture_design` indicates how to determine how new requirements can be implemented in the existing repository. |
| `language` | Simplified Chinese is `zh-CN`, English is `en`, Hindi is `hi`. Hindi support starts from `1.1.0`. |
| `usage` | `reference_evaluation` Manual examples for tagging history, `generated_candidate` automatically generated candidates for tagging. |
| `source` | Source code repository address and complete commit SHA, facilitating locating the same version. |
| `input` | Issues or new requirements for the model. |
| `evidence` | Evidence snippet. Evidence ID within each saved record, relative repository path, start and end line numbers containing endpoints, and original snippet. The current pipeline extracts segments from the index or call graph and compares them with the original bytes of Git object. |
| `output` | Expected output, with fields varying by task type. |

<a name="the-two-output-formats"></a>
## The two output formats

| Task | Output Fields | Usage Rules |
|---|---|---|
| Business Q&A | `answer`、`facts[]`、`reasoning_trace[]` | `answer` is the directly readable answer. Each `facts` contains `statement` and `evidence_ids`. Starting from `1.2.0`, `reasoning_trace` records derivations in array order, each step containing `condition_or_call`, `conclusion`, and at least one valid `evidence_ids` within the record. |
| Architecture design | `summary`、`current_facts[]`、`proposed_changes[]`、`constraints[]`、`acceptance_checks[]`、`design_trace[]` | `current_facts` and `proposed_changes` are both composed of `statement` and `evidence_ids`, respectively describing the current state and proposed changes. `constraints` Document business and architecture boundaries. Each acceptance item is indicated as `scenario` with the trigger condition, and as `expected` with the observable result. Starting from `1.2.0`, `design_trace` uses `observation`, `constraint`, `decision`, and `evidence_ids` to associate source code facts, trade-offs, and change locations. |

The design question can be supported by the same source code segment for the current status and design rationale. For example, an existing HTTP 200 empty list of directory queries belongs to `current_facts` and the response envelope of choice belongs to `proposed_changes` .

<a name="optional-metadata-on-lookup-results"></a>
### Optional metadata on lookup results

The `projection` rule in `--auto-pilot` infers the body shape separately for each entry point from the declared response and successful returns. The primary entry and each variant record the shape, HTTP boundary, evidence references, empty result, and existing errors under `lookup_response` in `design-rules.json`. Media-type declarations, successful returns, value types, and the response schema can establish the body shape. Reading the rules back rechecks both the source and response contract. [Response analysis](../src/lookup_response.py) · [Example rules](../outputs/20261203-085409-537854/design-rules.json)

| Body shape | Proposed contract with `includeLookupMeta=true` |
|---|---|
| XML document or top-level JSON array | Keep the existing status, media type, and body. Return `X-Lookup-Match: FOUND` to indicate a match. |
| Confirmed JSON object | Keep the existing status, media type, and fields. Add `lookupMeta.matchState=FOUND` to the body. |
| HTTP response with unconfirmed shape | State the evidence gap. Record the actual media type and top-level shape at the pinned commit. Propose using a response header to keep the body intact and verify that existing clients can still read it. |
| Unconfirmed HTTP boundary and body shape | State the gap and verify the actual return and public protocol before deciding where to put metadata. |

Every entry point gets separate acceptance cases for omitting the flag, explicitly disabling it, and finding a match with it enabled. Checks also cover existing errors cited in the evidence and dependency failure. An `EMPTY` case requires a citable, explicit successful empty branch. That branch's return shape determines whether to use a header or the body. All three languages use the same rule and evidence. Response changes and acceptance checks are generated design proposals. [First-generation examples](reviewer-guide.en.md#xmljson-verification-on-first-generation)

<a name="trilingual-examples"></a>
## Trilingual examples

Reader-facing text in `input` and `output` uses the language specified by `language`. Hindi prose uses the Devanagari script. Enumerations and code identifiers keep their source spelling. All three versions of a question preserve the repository URL, commit SHA, evidence IDs, paths, line numbers, and source excerpts. Conditions, business rules, design constraints, and expected acceptance outcomes should have the same meaning across languages.

<a name="validation-and-dataset-split"></a>
## Validation and dataset split

1. **Format validation.** Verify required fields, language, task type, and output structure via `schemas/record.schema.json`. This file uses JSON Schema Draft 2020-12.
2. **Consistency within records.** Evidence IDs are unique within the record, and all references can be found in this record. File paths can be resolved relative to the repository. Line number range is valid and consistent with the fragment line count.
3. **Evidence authenticity and relevance.** During generation, use Git original verification snippet to construct conclusions on static analysis-visible branch, call, and exception contract. Report saves the selected location, index fragment ID, and source. Semantic coverage, translation quality, and design feasibility are subject to separate review.
4. **Deduplication and grouping.** Remove duplicate candidates based on process and business or design semantics. Equivalent identifier entry can be merged into acceptance variants of the same rule. Tasks can share a source group when they rely on the same verified underlying operation and core evidence. Workflows sharing only general-purpose response helpers use separate groups.
5. **Partitioning and Training.** Merge the two question types and divide them by `group_id`. Under fixed seeds, prioritize making the number of test questions close to 20%, then prioritize matching the target ratio for each question type. During release, `group_id`, `question_id`, and `record_id` are mutually exclusive; after merge, the original data is overwritten and JSONL original lines are retained.
6. **Coverage.** `generation-report.json` Entry, process, and evidence for each question are preserved, summarized by question type into modules, components, entry types, rules, and evidence modules. The actual distribution and point verification are provided in [Submission checklist](submission-checklist.en.md).

<a name="reproducible-checks"></a>
## Reproducible checks

[Six historical evaluation records](../tests/fixtures/reference-samples.jsonl) Used by [Format Test](../tests/test_dataset_format.py) to verify compatibility with old versions and general format. Subscription cancellation, Q&A, and preview design are available in three languages each, sharing the source group `killbill.subscription.cancel.policy-dates`.

- Business sample verification `IMMEDIATE` the timing points for benefit cancellation and `END_OF_TERM` billing cancellation, respectively. Kill Bill Fixed commit `5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9`'s `beatrix/src/test/java/org/killbill/billing/beatrix/integration/TestInvoicePayment.java` line 110 – 112 is expected when canceling the request `BLOCK`, while lines 126 – 129 are expected to charge `CANCEL` events and advance the test clock. These are upstream test assertions for static verification.
- Design sample requires frozen reference times, account time zones, and subscription snapshots, to compare the two points of preview and actual cancellation. Verify subscriptions, bills, business events, and notification queues before and after preview. If the billing deadline changes after preview, the actual cancellation will be recalculated based on the new status. The paths involving plugin modifications must be separately verified for equivalence. These are the acceptance criteria for the proposed design.

[Automated Question Generation Test](../tests/test_automatic_question_generation.py) Verify trilinguistic identification and evidence consistency, as well as evidence references for business derivation and design derivation. Run the following command for review.

```powershell
.\.flow-venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

<a name="run-the-pipeline-from-the-repository-root"></a>
## Run the pipeline from the repository root

The re-run command is provided in [README](../README.md#regenerate-the-full-kill-bill-dataset). The generator creates the execution time directory under `outputs/` for each execution, scanning the source code and build call graph from the same Git commit. `design-rules.json` Generated by the calls and branches discovered in this instance. Different entry points for the same underlying operation can be recorded as acceptance variants within the same rule. Pre-release validation: share the multilingual records of question identifiers, source groups, and evidence, and check design requirements and evidence against this rule.
