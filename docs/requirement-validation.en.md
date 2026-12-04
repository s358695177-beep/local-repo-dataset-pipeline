# External Requirement Validation Runs

**English** · [简体中文](requirement-validation.md) · [हिन्दी](requirement-validation.hi.md)

Kill Bill Use commit `5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9` . Refer to the question from the accepted `outputs/20261202-200009-889082/architecture-design.jsonl`. The acceptance criteria below describe tests to run after implementing the proposed features.

This re-run uses the current code, the same fixed commit, and the attached input. The actual output of the link for this re-run table below; the historical path is provided at the end of this page.

<a name="command-and-backend"></a>
## Command and backend

Run from the project root directory, replace `$repo` with the root directory of the repository on Kill Bill the review machine. Each file generates a timestamp directory separately.

```powershell
$repo = 'C:/repos/killbill'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'
$cases = @(
    'plugin-fingerprint-original', 'plugin-fingerprint-paraphrase', 'plugin-fingerprint-name-only',
    'base-plans-envelope-original', 'base-plans-envelope-paraphrase',
    'invoice-item-field-dry-run', 'tag-definition-name-header',
    'account-lookup-metadata', 'before-subscription-start', 'after-subscription-cancel',
    'catalog-diagnostics-query', 'ambiguous-catalog'
)
foreach ($case in $cases) {
    .\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --requirement-file "docs/requirements/$case.json"
}
```

The runs used Qwen2.5-1.5B-Instruct locally and offline through `.train-venv`, with CUDA, PyTorch `2.9.1+cu128`, and Transformers `5.17.0`. The report records model calls, the device, selected source, and unconfirmed bindings. The external requirement workflow retrieves pinned Git evidence first, then generates a draft. For requests with explicit options and source evidence, the existing behavior is grounded in the source. The plan checks flags, compatibility, and observable results against the request. The report retains the original model proposal. Automatic question generation continues to use local rules. [Instructions for Use](../README.md#generate-a-design-for-an-external-requirement)

<a name="reproduction-runs-for-natural-language-and-three-language-coverage"></a>
## Reproduction runs for natural language and three-language coverage

| Use Cases and Re-run Input | Verification Results | This re-run output |
|---|---|---|
| [Simplified Chinese input, no matching catalog event](requirements/before-subscription-start.json) | `CatalogResource.getPlanForSubscriptionAndDate` 391 – 393 line. The original branch is plain text HTTP 400. The scheme selects diagnosis using `Accept: application/problem+json`. | [Input Snapshot](../outputs/20261203-070754-628663/requirement-input.json) · [Solution JSONL](../outputs/20261203-070754-628663/architecture-design.jsonl) · [Run Report](../outputs/20261203-070754-628663/generation-report.json) |
| [English input, account hit metadata](requirements/account-lookup-metadata.json) | `AccountResource.getAccount` Retrieve account on line 212. Upon hit, append `lookupMeta.matchState=FOUND` at `includeLookupMeta=true`, retaining the default response and existing errors. | [Input Snapshot](../outputs/20261203-070754-661122/requirement-input.json) · [Solution JSONL](../outputs/20261203-070754-661122/architecture-design.jsonl) · [Run Report](../outputs/20261203-070754-661122/generation-report.json) |
| [Hindi input, canceled subscription](requirements/after-subscription-cancel.json) | `CatalogResource.getPlanForSubscriptionAndDate` 396 – 399 line. First check the matching events, then proceed to the independent `plan == null` branch 400. | [Input Snapshot](../outputs/20261203-070814-320147/requirement-input.json) · [Solution JSONL](../outputs/20261203-070814-320147/architecture-design.jsonl) · [Run Report](../outputs/20261203-070814-320147/generation-report.json) |
| [Change trigger constraint, output three languages](requirements/catalog-diagnostics-query.json) | The same lines 391–393 as for the Simplified Chinese input. Switch to `diagnostics=true`, use `application/json` and return `code=NO_MATCHING_EVENT`. Three-language acceptance is compared under the same common Accept request header, with comparison switch enabled and default. | [Input Snapshot](../outputs/20261203-070814-290915/requirement-input.json) · [Solution JSONL](../outputs/20261203-070814-290915/architecture-design.jsonl) · [Run Report](../outputs/20261203-070814-290915/generation-report.json) |

<a name="reproduction-runs-for-locating-external-requirements"></a>
## Reproduction runs for locating external requirements

| Use Cases and Re-run Input | Verification Results | This re-run output |
|---|---|---|
| [Plugin fingerprint original question](requirements/plugin-fingerprint-original.json) | `PluginInfoResource.getPluginsInfo` 84 – 89 line. The new `X-Content-Fingerprint` will be added to compute the hash of the complete response content. | [Input Snapshot](../outputs/20261203-070831-755466/requirement-input.json) · [Solution JSONL](../outputs/20261203-070831-755466/architecture-design.jsonl) · [Run Report](../outputs/20261203-070831-755466/generation-report.json) |
| [Plugin fingerprint rewrite](requirements/plugin-fingerprint-paraphrase.json) | Consistent with the original entry, evidence, and acceptance array. | [Input Snapshot](../outputs/20261203-070831-607896/requirement-input.json) · [Solution JSONL](../outputs/20261203-070831-607896/architecture-design.jsonl) · [Run Report](../outputs/20261203-070831-607896/generation-report.json) |
| [Plugin fingerprint changed to dedicated name](requirements/plugin-fingerprint-name-only.json) | Same entry. Return `X-Plugin-Fingerprint` only when `includeFingerprint=true`, hashing only the sorted `pluginName` values. Version changes do not alter the fingerprint; renaming does. | [Input Snapshot](../outputs/20261203-070929-400503/requirement-input.json) · [Solution JSONL](../outputs/20261203-070929-400503/architecture-design.jsonl) · [Run Report](../outputs/20261203-070929-400503/generation-report.json) |
| [Package response encapsulation original question](requirements/base-plans-envelope-original.json) | `CatalogResource.getAvailableBasePlans` 361 – 377 line. `includeCount=true` returns `items` and `count`, acceptance covers a normal result with 2 items, an empty list, and the default array. | [Input Snapshot](../outputs/20261203-070859-511826/requirement-input.json) · [Solution JSONL](../outputs/20261203-070859-511826/architecture-design.jsonl) · [Run Report](../outputs/20261203-070859-511826/generation-report.json) |
| [Package response encapsulation rewrite](requirements/base-plans-envelope-paraphrase.json) | Consistent with the original entry, evidence, and acceptance array. | [Input Snapshot](../outputs/20261203-070858-684067/requirement-input.json) · [Solution JSONL](../outputs/20261203-070858-684067/architecture-design.jsonl) · [Run Report](../outputs/20261203-070858-684067/generation-report.json) |
| [Invoice-item custom-field dry run](requirements/invoice-item-field-dry-run.json) | `InvoiceItemResource.modifyInvoiceItemCustomFields` delegates to `JaxRsResourceBase.modifyCustomFields`. The proposal branches after existing validation and before the write on line 287. With valid input and `dryRun=true`, return HTTP 204 with zero write calls. Omitting the flag keeps the write, and invalid input keeps the existing error. | [Input Snapshot](../outputs/20261203-070929-286989/requirement-input.json) · [Solution JSONL](../outputs/20261203-070929-286989/architecture-design.jsonl) · [Run Report](../outputs/20261203-070929-286989/generation-report.json) |
| [Tag name response header](requirements/tag-definition-name-header.json) | `TagDefinitionResource.getTagDefinition` 119 – 127 line. After enabling `includeNameHeader=true`, generate `X-Tag-Definition-Name` using `tagDefinition.getName()` in the successful response. Three language records, `DefaultTagUserApi` remains a candidate for runtime binding not confirmed. | [Input Snapshot](../outputs/20261203-070957-253149/requirement-input.json) · [Solution JSONL](../outputs/20261203-070957-253149/architecture-design.jsonl) · [Run Report](../outputs/20261203-070957-253149/generation-report.json) |
| [Ambiguous catalog request](requirements/ambiguous-catalog.json) | Exit at stage `source_retrieval`. The failure reasons are listed in four parallel positions: line `CatalogResource.java` for package 391, stage 417, product 443, and price list 469. The report retains the complete candidate list. | [Input Snapshot](../outputs/20261203-070957-469740/requirement-input.json) · [Run Report](../outputs/20261203-070957-469740/generation-report.json) |

12 During reruns, 11 designs generated, totaling 15 records. Successively pass Schema, evidence and rule citation verification for the same question, at 52 the evidence is consistent with the fixed commit Git original text. The ambiguity case returned exit code 1 as expected and the report retained the candidates. Describe tests after implementation for design acceptance items.

<a name="past-runs"></a>
## Past runs

The following raw run directories are missing from the current commit workspace. Retain historical paths for traceability.

<a name="bank-question-paraphrase-and-key-constraint"></a>
### Bank question, paraphrase, and key constraint

| Use Cases | Core source code and results for verification | Actual Output |
|---|---|---|
| Plugin information fingerprint original question `repo.qa.c704f9ed975d6eed48d4.en` and rewrite | Both times hit `PluginInfoResource.java:84–89`. 85 – 87 list line reads and map to `PluginInfoJson`, 88 lines return the original JSON. A complete content fingerprint will be added to the existing responses, with the order being standardized only during computation. | Original issue JSONL `outputs/20261203-023456-322263/architecture-design.jsonl` · Rewrite JSONL `outputs/20261203-023603-827262/architecture-design.jsonl` |
| Special constraints for additional feature names of the same plugin | Same entry. DTO `PluginInfoJson.java:31–71` Also provide `pluginName` and `version`. Change to return only `X-Plugin-Fingerprint` at `includeFingerprint=true`, using only the hashed-sorted names. The fingerprint remains unchanged when the acceptance version changes individually, changes occur upon renaming, and this header is not present by default. | JSONL `outputs/20261203-023653-548899/architecture-design.jsonl` · Structured solution `outputs/20261203-023653-548899/requirement-plan.json` · Report `outputs/20261203-023653-548899/generation-report.json` |
| Response encapsulation for available plans, original question `repo.qa.0a9c4b8fe5df66559d14.en`, and rewriting | Both times hit `CatalogResource.java:355–377`, covering the empty array in lines 368–369 and the normal list in lines 371–376. When the switch is enabled, return `items` and this `count`, otherwise keep the original array. Acceptance compares the 2-item and 0-item cases. | Original issue JSONL `outputs/20261203-023807-203992/architecture-design.jsonl` · Rewrite JSONL `outputs/20261203-023927-840089/architecture-design.jsonl` |

The idempotent original question for adding an email address to an account is saved in the rules for the acceptance batch `design.5691683568050b8e294d`. Corresponding record `repo.qa.fbd572e52700f2c0acb0.en` requires that the operation takes effect at most once despite concurrent or timeout retries, and the original process is followed when the idempotent key is omitted. [Acceptance Criteria](../outputs/20261202-200009-889082/design-rules.json) · [Design Record](../outputs/20261202-200009-889082/architecture-design.jsonl)

<a name="two-requirements-outside-the-bank"></a>
### Two requirements outside the bank

| Use Cases | Source code evidence and acceptance | Actual Output |
|---|---|---|
| Update of Custom Fields in Invoice Details Run | `InvoiceItemResource.java:156–157` Confirmed via diagram to `JaxRsResourceBase.modifyCustomFields`. After the verification in lines 282 – 283, add a branch before line 287 and before `customFieldUserApi.updateCustomFields`. Valid execution is 204 and the call count is zero; missing field ID aligns with the original error; omitted switch executes the original write. | English JSONL `outputs/20261203-023700-753538/architecture-design.jsonl` · Report `outputs/20261203-023700-753538/generation-report.json` |
| Name response header for single tag definition | `TagDefinitionResource.java:119–126` Query and assemble successfully according to ID, JSON; `TagDefinitionJson.java:65` uses `tagDefinition.getName()`. Add an explicit switch and `X-Tag-Definition-Name` at the successful response construction; the closed and missed cases continue to follow the original contract. `DefaultTagUserApi.java:102–107` Source code candidates marked as lacking runtime binding evidence. | Three Languages JSONL `outputs/20261203-023835-356849/architecture-design.jsonl` · Structured Solution `outputs/20261203-023835-356849/requirement-plan.json` · Report `outputs/20261203-023835-356849/generation-report.json` |

<a name="earlier-entry-point-and-exception-paths"></a>
### Earlier entry point and exception paths

| Validation | Results | Actual Report |
|---|---|---|
| Account metadata | Query hits are returned according to `includeLookupMeta=true`, `FOUND`; the original error is retained. | Report `outputs/20261203-023157-147858/generation-report.json` |
| Catalog lookup has no matching event | Simplified Chinese, `CatalogResource.java:391–393`, default plain text 400. | Report `outputs/20261203-023241-728563/generation-report.json` |
| Catalog lookup after subscription cancellation | Hindi, `CatalogResource.java:396–399` , default plain text 400 . | Report `outputs/20261203-023329-249938/generation-report.json` |
| Catalog diagnostics via query parameter | Multilingual, default 400, only returns structured content at `diagnostics=true`. | Report `outputs/20261203-023405-123117/generation-report.json` |
| Ambiguous Input | Exit code 1, list four candidates: package, phase, product, and price list. | Report `outputs/20261203-022027-760397/generation-report.json` |
| Missing model configuration | On pointing to an inexistent temporary model path, exit code 1, stage `model_startup`, clearly indicating a lack of loadable `REQUIREMENT_MODEL_DIR`. | Report `outputs/20261203-020813-542686/generation-report.json` |
| Automated Question Generation | `--auto-pilot 1 1` Generate two questions and six three-language records, with a breakdown attached to the report. | Report `outputs/20261203-020750-364893/generation-report.json` |

Regression test 48 items passed. The selected 11 external runs yielded 15 records, which were verified item by item through Schema, citations, and cross-issue evidence. 52 Evidence is byte-for-byte aligned with the fixed commit Git original text. Two sets of original questions and rewrites share the same entry point, evidence, and acceptance array. The model during early attempts produced invalid structures, unverified current states, or literal expressions in lost translations. The final random inspection covers two original design types and two functions outside the question bank. Other model drafts for free requirements still require review of the source code.
