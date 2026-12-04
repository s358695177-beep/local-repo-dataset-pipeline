# 评审操作与交付物指南

[English](reviewer-guide.en.md) · **简体中文** · [हिन्दी](reviewer-guide.hi.md)

**XML／JSON 首次自动生成验证 `20261203-085409-537854`** · [响应契约与样例](#xmljson-首次自动生成验证) · [架构设计 JSONL](../outputs/20261203-085409-537854/architecture-design.jsonl) · [独立复验报告](../outputs/20261203-085409-537854/delivery-verification.json)

**逐题静态修订版 `20261203-081908-448784`** · [修订与复验说明](data-quality-revision.md) · [业务问答 JSONL](../outputs/20261203-081908-448784/business-qa.jsonl) · [架构设计 JSONL](../outputs/20261203-081908-448784/architecture-design.jsonl) · [修订报告](../outputs/20261203-081908-448784/revision-report.json)

已有的微调与评测使用原批次 `20261202-200009-889082`。下文的题目索引、流程图和原批次复跑命令继续对应这份数据。

正式批次是 `outputs/20261202-200009-889082/`，使用 Kill Bill 提交 `5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9`。批次含 **110 道业务题、50 道设计题、480 条三语记录**。[公开仓库](https://github.com/killbill/killbill) · [固定提交](https://github.com/killbill/killbill/commit/5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9) · [生成报告](../outputs/20261202-200009-889082/generation-report.json)

## 最短阅读路径

1. 用下面的只读命令复验正式批次。再看[题干与交付物](#题干与交付物)。
2. 阅读[业务样题](#业务样题)和[设计样题](#设计样题)，按题目 ID 找到三语原记录。
3. 需要复跑时看[工具操作总览](#工具操作总览)。按业务域查找时看[正式批次业务流程](#正式批次业务流程)与[全量题目索引](#全量题目索引)。

从项目根目录 `dataset-pipeline` 打开 PowerShell。把 `$repo` 换成本机 Kill Bill Git 仓库的根目录。验证器按原始 `origin` 字符串和提交识别批次。仓库须包含上述提交，`origin` 为 `https://github.com/killbill/killbill.git`。[准备固定提交和 Python 环境](../README.zh-CN.md#复跑-kill-bill-全量数据)

```powershell
$repo = 'C:/repos/killbill'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'
$batch = 'outputs/20261202-200009-889082'
$flow = '.\.flow-venv\Scripts\python.exe'

& $flow -B src/verify_release.py --repo $repo --run-dir $batch
& $flow -B -m unittest discover -s tests -v
```

只读复验将结果打印到终端。应看到 `triplets=160`、`design_rule_links=50`、`fixed_commit_evidence_spans=579` 和 `split_exact_source_lines=true`。当前 Python 回归为 65 项通过。[随附复验报告](../outputs/20261202-200009-889082/delivery-verification.json)

如需看新生成的输出，沿用前面的变量，按目的任选一条。第一条自动生成两题共六条记录，将 `1 1` 换成 `110 50` 可全量生成。第二条按标签定义 ID 的响应头需求生成三语设计，需要已装好的本地模型环境。第三条用撤回取消的同义问法演示题库命中。

```powershell
& $flow -B src/generate_dataset.py --repo $repo --commit $commit --auto-pilot 1 1
& $flow -B src/generate_dataset.py --repo $repo --commit $commit --requirement-file docs/requirements/tag-definition-name-header.json
& $flow -B src/generate_dataset.py --repo $repo --commit $commit --question-file docs/questions/uncancel-paraphrase.json
```

在命令打印的新 `Run directory` 下看结果。自动出题看两份问答 JSONL 及 `generation-report.json`。给定需求先看 `requirement-plan.json` 与同目录报告中的 `requirement_match`，再看 `architecture-design.jsonl`。离线问答看 `question-answer.jsonl` 和报告的 `question_route`。正式报告的绝对路径参与自动适配器匹配，迁移到其他机器可能触发补训。评审可用随附报告和权重核对既有实验。GitHub 对较大的 JSONL 和二进制权重可使用原始文件下载，再按题目 ID 或行号核对。[下载基础模型与配置环境](../README.zh-CN.md#本地模型与适配器准备) · [跨机器直接加载正式 Astra](../README.zh-CN.md#跨机器加载正式-astra)

## XML/JSON 首次自动生成验证

批次 `20261203-085409-537854` 由 `--auto-pilot 110 50` 在上述 Kill Bill 固定提交直接生成，共 160 道题、480 条三语记录。独立复验确认了 627 处 Git 证据和来源组划分。下面的方案及验收条目可用 `question_id` 在设计 JSONL 中查到。[设计 JSONL](../outputs/20261203-085409-537854/architecture-design.jsonl) · [本轮设计规则](../outputs/20261203-085409-537854/design-rules.json) · [生成报告](../outputs/20261203-085409-537854/generation-report.json) · [独立复验报告](../outputs/20261203-085409-537854/delivery-verification.json)

| 题目与入口 | 源码证据 | 启用 `includeLookupMeta=true` 的预期 |
|---|---|---|
| `repo.qa.3a784ab8c298c94e8491` · `getCatalogXmlOriginal` | `CatalogResource.java` 第 145 行声明 `TEXT_XML`，第 182–195 行以流式正文返回。 | 原 XML 正文和媒体类型保持一致，响应头为 `X-Lookup-Match: FOUND`。 |
| 同题 · `getCatalogJson` | 同文件第 267–269 行声明 JSON 数组，第 283 行构造集合，第 293 行返回。 | 原 JSON 顶层数组和媒体类型保持一致，响应头为 `X-Lookup-Match: FOUND`。 |
| `repo.qa.3c072531438af21309df` · `getAccount` | `AccountResource.java` 第 201–205 行声明 JSON 和错误响应，第 214–215 行返回 `AccountJson`。 | 原 JSON 对象字段保留，正文增加 `lookupMeta.matchState=FOUND`。原 400 和 404 继续适用。 |

沿用上面的 PowerShell 变量。第一条命令打印新生成的批次目录，第二条独立复验随附的首次自动生成批次。要验证自己的复跑结果，将第二条的目录换成第一条打印的目录。

```powershell
& $flow -B src/generate_dataset.py --repo $repo --commit $commit --auto-pilot 110 50
& $flow -B src/verify_release.py --repo $repo --run-dir outputs/20261203-085409-537854
```

首次自动生成批次的业务问答和按组划分明细也随附。英文付款分派记录 `repo.qa.509d700084a978c65b0b.en` 可与下文的业务样题对照。[首次生成业务 JSONL](../outputs/20261203-085409-537854/business-qa.jsonl) · [首次生成划分清单](../outputs/20261203-085409-537854/dataset/split-manifest.json)

## 题干与交付物

| 题干要求 | 交付文件 | 打开后看什么 | 如何验证 |
|---|---|---|---|
| 场景 1，自动生成业务问答、源码原文与推导 | [业务 JSONL](../outputs/20261202-200009-889082/business-qa.jsonl) · [完整样题导览](#业务样题) | `input`、`output.answer`、`facts`、`reasoning_trace`、`evidence` | 用题目 ID 取一条中文或三语记录，通过 `evidence_ids` 顺着条件、调用和结论核对 Git 原文。 |
| 场景 2，给定需求生成设计和 trace | [设计 JSONL](../outputs/20261202-200009-889082/architecture-design.jsonl) · [设计规则](../outputs/20261202-200009-889082/design-rules.json) · [外部需求 JSON](requirements/tag-definition-name-header.json) · [完整样题导览](#设计样题) | `current_facts`、`proposed_changes`、`constraints`、`acceptance_checks`、`design_trace` | 用正式批次报告的 `selected[].design_rule_id` 对应规则。运行上面的 `--requirement-file`，检查输入快照、方案 JSON、证据及三语输出。 |
| 系统设计、Schema 和元数据 | [系统设计与数据格式](dataset-format.md) · [JSON Schema](../schemas/record.schema.json) · [验收清单](submission-checklist.md) | `source.commit_sha`、`group_id`、三语 ID、相对文件路径和行号 | 跑单元测试与 `verify_release.py`，检查引用与版本。 |
| 多样性、代表性、去重和分组 | [生成报告](../outputs/20261202-200009-889082/generation-report.json) · [划分清单](../outputs/20261202-200009-889082/dataset/split-manifest.json) | `coverage`、`candidate_pool`、`counts.*.rejections`、`splits` | 检查入选入口、候选拒绝理由、三语证据一致及来源组互斥。 |
| 使用公开 GitHub 仓库和固定提交核验 | [Kill Bill 固定提交](https://github.com/killbill/killbill/commit/5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9) · [随附复验结果](../outputs/20261202-200009-889082/delivery-verification.json) | 579 处 Git 证据、160 道题、50 条规则映射和 105 个来源组 | 替换本机仓库路径运行 `src/verify_release.py`，对照终端与报告。 |
| 可选三语支持 | [训练集](../outputs/20261202-200009-889082/dataset/train.jsonl) · [测试集](../outputs/20261202-200009-889082/dataset/test.jsonl) | 每题 `zh-CN`、`en`、`hi` 各一条。训练 128 题、384 条，测试 32 题、96 条 | 按 `question_id` 合并三语，核对相同证据和 `group_id`，对照清单的语言计数。 |
| 可选小模型微调与评测 | [运行报告](../outputs/20261202-200009-889082/finetuning/run-report.json) · [盲评报告](reports/quality-evaluation.zh-CN.md) · [抽样清单](../outputs/20261202-200009-889082/finetuning/quality-sample-manifest.json) | Qwen2.5-1.5B-Instruct 原版、LoRA、Astra 各生成 96 条答案。质量分来自 12 道题的三语盲评，共 36 条测试记录和 108 份答案。 | 对照三份逐题 JSONL 的测试 ID 顺序、模型与适配器记录、抽样锁定分及解盲总分。 |

正式批次扫描 2,079 个文件、4,187 个源码片段。发现 285 个 HTTP 入口、42 个事件总线入口和 6 个通知队列入口，共跟踪 1,174 个状态。31 个业务分支和 415 个调用点进入候选，规范化为 209 个候选流程。报告中的 160 条设计候选规则和最终 50 道设计题各有自己的计数。两个题型分别覆盖 20 和 15 个组件，最终入选 HTTP 108／48 道，事件总线 2／2 道，通知队列 0 道。候选阶段用规范化业务操作去重，发布阶段用 `group_id` 保留跨题型的共同核心证据。训练与测试的 86／19 个来源组互斥。[覆盖与去重明细](../outputs/20261202-200009-889082/generation-report.json) · [划分明细](../outputs/20261202-200009-889082/dataset/split-manifest.json)

跨仓验证用 Spring Petclinic 固定提交 `6b2ad3e46f086bcafdb102314a605e837f582e1e` 本次复跑。识别 17 个 Spring MVC HTTP 入口和 42 个跟踪状态，生成两道调用链业务题、一道查询投影设计、一道重试设计，12 条三语记录通过复验。[Petclinic 报告](../outputs/20261203-072710-575956/generation-report.json) · [业务 JSONL](../outputs/20261203-072710-575956/business-qa.jsonl) · [设计 JSONL](../outputs/20261203-072710-575956/architecture-design.jsonl) · [复验报告](../outputs/20261203-072710-575956/delivery-verification.json)

正式 Kill Bill 批次另有 160 道逐题静态评审。可按 ID 查业务结论、分支、三语关键语义和设计落点、兼容性及验收缺口。设计的实施后测试与静态评审分别记录。[逐题语义与可行性评审](semantic-review.md)

## 业务样题

**创建付款时，按交易类型调用哪一个支付操作？** 在 [业务 JSONL](../outputs/20261202-200009-889082/business-qa.jsonl) 查找 `question_id=repo.qa.509d700084a978c65b0b`，中文记录 ID 为 `repo.qa.509d700084a978c65b0b.zh-cn`。该题所在的[付款分派流程](#f001)同时说明了处理边界。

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

| 触发条件 | 调用和可观察结果 | 原文位置 |
|---|---|---|
| `AUTHORIZE` | `paymentApi.createAuthorizationWithPaymentControl` 把授权结果写入 `result`，之后组装响应。 | `PaymentResource.java` 746–750、764 行 |
| `PURCHASE` | `paymentApi.createPurchaseWithPaymentControl` 把购买结果写入 `result`，之后组装响应。 | 751–755、764 行 |
| `CREDIT` | `paymentApi.createCreditWithPaymentControl` 把贷记结果写入 `result`，之后组装响应。 | 756–760、764 行 |
| 进入 `default` | 提前返回 `Status.PRECONDITION_FAILED`，即 HTTP 412。 | 761–762 行 |

`facts` 和 `reasoning_trace` 的四项都引用 `rule`，对应 `evidence` 中的 745–763 行原文。历史短答案的“该分支”可用 trace 的 `default` 定位。第 764 行是本导览另外核对的响应组装边界。三语记录保留同一 `rule`。支付 API 的运行时绑定及插件行为另需证据。[业务 JSONL](../outputs/20261202-200009-889082/business-qa.jsonl)

## 设计样题

**账户命中查询时，如何选择性返回命中元数据？** 在 [设计 JSONL](../outputs/20261202-200009-889082/architecture-design.jsonl) 查找 `question_id=repo.qa.3c072531438af21309df`。中文记录 ID 为 `repo.qa.3c072531438af21309df.zh-cn`，对应 `design.3842832ce6a366b93b25`。

```powershell
$design = Get-Content -Encoding UTF8 (Join-Path $batch 'architecture-design.jsonl') |
    ForEach-Object { $_ | ConvertFrom-Json } |
    Where-Object { $_.question_id -eq 'repo.qa.3c072531438af21309df' -and $_.language -eq 'zh-CN' }
$design | ConvertTo-Json -Depth 16
$rules = Get-Content -Raw -Encoding UTF8 (Join-Path $batch 'design-rules.json') | ConvertFrom-Json
$rules.rules | Where-Object { $_.rule_id -eq 'design.3842832ce6a366b93b25' } | ConvertTo-Json -Depth 16
```

| 从输入到验收 | 记录中的信息 |
|---|---|
| 需求 `input` | 查询已有 `accountId` 时，只有启用 `includeLookupMeta=true` 才追加 `lookupMeta.matchState=FOUND`。 |
| 源码现状 `current_facts` | `AccountResource.java` 212–215 行先调用 `accountUserApi.getAccountById`，再用账户和审计日志组装 200 响应。203–205 行声明原 404 契约。379–382 行的外部键变体使用 `getAccountByKey`。 |
| 拟议改动与权衡 `proposed_changes`、`constraints` | 把可选元数据置于命中后的响应组装处。沿用现有身份、租户和授权限制，也保留缺省表示和错误响应。只在启用时引入额外信息，控制暴露和读取成本。 |
| `design_trace` | 由成功组装位置、既有 404 与外部键变体，推导出开关的位置和原有错误路径的保留方式。 |
| `acceptance_checks` | 用已有 ID 比较启用和缺省请求，分别观察 `FOUND` 和原结构。模拟依赖失败，比较原错误状态及响应体。启用后查询缺失 ID，断言原未找到错误。用同一业务对象的外部键重复命中、依赖失败和缺失用例。 |

本题走的是正式批次自动生成路径。要演示给定需求的独立入口，运行前文标签定义响应头的命令，或直接阅读本次随附的三语结果。`generation-report.json` 的 `requirement_match` 给出选中的入口和未确认的绑定。用 `architecture-design.jsonl` 的 `acceptance_checks` 核对启用、缺省和失败时的预期。[标签响应头输入快照](../outputs/20261203-070957-253149/requirement-input.json) · [三语方案](../outputs/20261203-070957-253149/architecture-design.jsonl) · [运行报告](../outputs/20261203-070957-253149/generation-report.json)

同一目录分支的方案可对照 Accept 和查询参数两种触发约束。定位能力可对照插件指纹、套餐封装的原题与改写，也可读取歧义候选的实际报告。[本次复跑的三语证据](requirement-validation.md#本次复跑-自然语言与三语覆盖) · [本次复跑的定位证据](requirement-validation.md#本次复跑-外部需求定位范围)

发票明细 `dryRun` 用例也从全新 Windows 解包目录使用本地模型复跑。Git 证据支持仅校验的拟议分支，Java 改动与验收尚未实施。[已发布的输入、设计推导和运行报告](requirement-validation.md#本次复跑-外部需求定位范围)。

## 工具操作总览

```mermaid
flowchart LR
    R["评审目的"] --> A["批量出题  --auto-pilot"]
    R --> B["输入新需求  --requirement-file"]
    R --> C["就现有代码提问  --question-file"]
    R --> D["核对交付  verify_release.py"]
    A --> S["问答 JSONL 与按组划分"]
    B --> E["方案 JSON 与设计 JSONL"]
    C --> F["单条问答 JSONL"]
    D --> G["固定提交与划分复验"]
    S --> T["可选训练与同集评测"]
```

三个模式由 [generate_dataset.py](../src/generate_dataset.py) 的 `main()` 互斥选择。每次生成创建新时间目录。只读复验读取既有目录。正式批次记录的是当时的生成结果，下面的函数名和组织结构以交付代码为准。

### 自动出题调用链

```mermaid
flowchart TD
    A["main 解析 Git 提交与题数"] --> B["scan 建源码索引"]
    B --> C["discover 建调用图"]
    C --> D["gather 找分支、调用点及候选"]
    D --> E["设计规则生成并读回"]
    D --> F["业务规则选题"]
    E --> H["generate_pilot 去重并取证"]
    F --> H
    H --> I["build_records 按共同证据组装三语"]
    I --> J["validate_release 检查 Schema 与引用"]
    J --> K["publish 写 JSONL 和报告"]
    K --> L["split_dataset 按 group_id 划分"]
```

| 文件与函数 | 输入和输出 |
|---|---|
| [scan_source.py](../src/scan_source.py) `scan()` · [discover_flows.py](../src/discover_flows.py) `discover()` | 固定 Git 提交 → `source-scan/source-index.jsonl` → `flow-discovery/flow-discovery.json`，图内含入口、方法、状态和调用定位。 |
| [automatic_question_generation.py](../src/automatic_question_generation.py) `gather()`、`workflow_calls()`、`design_rules()`、`read_design_rules()` | 调用图和已核验源码 → 分支与调用候选、动态 `design-rules.json`；规则读回时检查仓库、提交与位置。分类见 [design_rules.py](../src/design_rules.py)。 |
| [automatic_question_generation.py](../src/automatic_question_generation.py) `generate_pilot()`、`verify_candidate()`、`build_records()` · [compose_automatic_qa.py](../src/compose_automatic_qa.py) | 用 `SourceEvidence.extract()` 和候选规则选取证据；`switch_qa()`、`workflow_qa()`、`design_content()`、`workflow_design()` 按事实及验收片段组装输出。此路径为确定性的本地规则。 |
| [dataset_validation.py](../src/dataset_validation.py) `validate_release()` · [generate_dataset.py](../src/generate_dataset.py) `publish()` · [split_dataset.py](../src/split_dataset.py) `split_dataset()` | 验证同题多语、引用及设计规则映射 → 两份 JSONL 和报告 → 成功全批按组输出 `train.jsonl`、`test.jsonl` 与 `split-manifest.json`。 |

### 给定需求调用链

```mermaid
flowchart TD
    A["需求 JSON  read_requirement"] --> B["固定提交扫描、调用图与候选"]
    B --> C["generate_requirement 启动本地模型"]
    C --> D["find_implementation 和 top_entries 定位入口"]
    D -->|"歧义或无证据"| Z["报告候选和缺口"]
    D --> E["follow 找下游并校核 Git 证据"]
    E --> F["generate_plan 生成方案与验收"]
    F --> G["present_plan 按 output_languages 呈现"]
    G --> H["校验并输出方案、规则、设计 JSONL、报告"]
```

[requirement_design.py](../src/requirement_design.py) 的 `read_requirement()` 读取 `requirement` 及可选 `output_languages`。 `generate_requirement()` 调用 `find_implementation()`、[design_source_search.py](../src/design_source_search.py) 的 `top_entries()`、`ImplementationEvidence.follow()`，再调用 [design_plan_content.py](../src/design_plan_content.py) 的 `generate_plan()`、`validate_plan()`、`present_plan()`。模型由 [local_model_client.py](../src/local_model_client.py) 的 `LocalDesignModel` 启动 [local_model_backend.py](../finetuning/local_model_backend.py) 子进程。发布的 `current_facts` 引用已核验位置，`proposed_changes` 和验收描述拟议行为。单条需求写独立方案文件。

### 离线问答调用链

```mermaid
flowchart TD
    A["question JSON  read_question"] --> B["matching_batches 以仓库和提交选题库"]
    B --> C{"lookup_question 是否唯一命中"}
    C -->|"命中"| D["核验 Git 证据并直接返回记录"]
    C -->|"未命中或有歧义"| E{"resolve_adapter 模型和本地环境可用"}
    E -->|"缺模型或执行环境"| F["报告缺项、路径和复跑命令"]
    E -->|"可用"| G{"已有适配器匹配训练批次"}
    G -->|"匹配"| H["保留适配器路径"]
    G -->|"缺适配器但有校验通过的训练集"| I["train_question_astra.py 补训、导出、验证重载"]
    G -->|"缺匹配训练集"| J["报告缺少 train.jsonl 或划分清单等原因"]
    I --> H
    H --> K["scan、discover、gather 后 answer_miss"]
    K --> L["业务问答核验推导或调用设计流程"]
    L --> M["确认加载了所选适配器及权重张量"]
    M --> O["输出 question-answer.jsonl 与报告"]
    D --> O
```

[question_answer.py](../src/question_answer.py) 的 `lookup_question()` 同时比较仓库、提交、语言和归一化问题；命中时由 `SourceEvidence.verify_excerpt()` 校验原文。`answer_miss()` 分派到 `answer_business()` 或带 `adapter` 的 `generate_requirement()`。[astra_adapter_manager.py](../src/astra_adapter_manager.py) 的 `resolve_adapter()` 调用 `verify_training_batch()` 与 `matching_adapter()`，必要时通过 `train_adapter()` 启动 [train_question_astra.py](../finetuning/train_question_astra.py) 子进程。补训需要 CUDA BF16。命中题库时报告 `corpus_hit`，已有权重或补训分别报告 `existing_adapter_generation`、`trained_adapter_generation`。适配器加载张量检查在模型子进程完成。

### 交付复验、正式训练和评测

```mermaid
flowchart TD
    B["正式批次 20261202-200009-889082"] --> V["verify_release 检查 Git、JSONL 和现有划分"]
    G["Kill Bill 固定 Git 提交"] --> V
    B --> S["split-manifest 与 384／96 划分"]
    S --> T["384 条 train  标准 LoRA／Astra"]
    M["本地 Qwen2.5-1.5B-Instruct"] --> T
    T --> A["LoRA 和 Astra 转换后适配器"]
    S --> Q["共同 96 条 test"]
    M --> E["正式评测  原版、LoRA、Astra"]
    A --> E
    Q --> E
    E --> J["三份逐题答案 JSONL 与运行报告"]
    J --> K["锁定抽样 12 题 × 3 语言  盲评与解盲"]
```

[verify_release.py](../src/verify_release.py) 的 `verify()` 读取发布文件和固定提交，比较源码、划分哈希及逐条原始 JSONL。`split_dataset.py --run-dir` 可单独重建划分，只读评审用 `verify_release.py`。正式训练由 [train_and_evaluate.py](../finetuning/train_and_evaluate.py) 的 `prepare()`、`train_method()`、`train_epochs()` 完成，LoRA 和 Astra 各 96 次优化器更新。 `evaluate_method()` 重新加载基础模型和对应权重，调用 [evaluation.py](../finetuning/evaluation.py) 的 `generate_test_answers()` 和 `automatic_checks()`。按报告读取 96 条测试答案即可复核，无需训练。盲评平均分为原版 2.50、LoRA 3.14、Astra 3.50，满分 6，样本为 12 道独立题的三语记录。[正式运行报告](../outputs/20261202-200009-889082/finetuning/run-report.json) · [原版答案](../outputs/20261202-200009-889082/finetuning/base-test-answers.jsonl) · [LoRA 答案](../outputs/20261202-200009-889082/finetuning/lora-test-answers.jsonl) · [Astra 答案](../outputs/20261202-200009-889082/finetuning/astra-test-answers.jsonl) · [抽样盲评](reports/quality-evaluation.zh-CN.md)

## 正式批次业务流程

流程数量按 `generation-report.json` 的 `selected[].workflow` 去重。**124 个已确认的入选流程**中，110 个有业务题，50 个有设计题，36 个同时有两类题。候选池有 209 个流程。归一化流程可收纳标识入口变体，仍保留报告中的独立流程编号。每节的图结合业务步骤与源码调用链。图中的实线表示入口、所示源码步骤或显式返回路径，虚线表示静态解析、同规则变体或现状到设计的推导。

每节用题目 ID 对照原记录。证据行是固定提交内的仓库相对路径，图中简称为文件名和行号。图的补充位置也已从同一 Git 提交读取。仅能从调用语句确认时，图显示“证据边界”和调用图的原因。局部变量和响应语句仅描述可见的静态效果，运行时绑定、插件、数据库副作用及未跟踪异常需另行验证。设计验收 T1、T2 等对应该题 `acceptance_checks` 的数组顺序。

| 业务域 | 入选流程数 |
|---|---:|
| [支付与网关](#支付与网关) | 30 |
| [账户与权限](#账户与权限) | 18 |
| [订阅与服务包](#订阅与服务包) | 17 |
| [目录与计费用量](#目录与计费用量) | 13 |
| [发票付款与贷记](#发票付款与贷记) | 32 |
| [标签与自定义字段](#标签与自定义字段) | 11 |
| [逾期配置与插件信息](#逾期配置与插件信息) | 3 |

### 例示的调用证据缺口

- 标签单查及给定需求示例共用 `TagDefinitionResource.getTagDefinition`。 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagDefinitionResource.java` 第 123 行调用 `tagUserApi.getTagDefinition`。调用图标记 `receiver_source_missing`。 `util/src/main/java/org/killbill/billing/util/tag/api/DefaultTagUserApi.java` 第 103 行是源码候选，缺少实际接收者绑定。可据资源层组装位置设计响应头并把绑定作为待复核项。
- 付款事件分派经 `shouldDispatch(event)`。源码证明通过条件才调用 `Janitor.processPaymentEvent`。具体启用哪一个 `BusDispatcherOptimizer` 实现属运行时绑定，不能由这段证据确认。

### 支付与网关

#### F001

**`PaymentResource.createComboPayment`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → PaymentResource.createComboPayment · PaymentResource.java 720"]
    n2{"transactionType · PaymentResource.java 745"}
    n1 --> n2
    n3["createPaymentResponse() · PaymentResource.java 764"]
    n4["paymentApi.createAuthorizationWithPaymentControl() · PaymentResource.java 747–749"]
    n2 -->|"AUTHORIZE"| n4
    n5["证据边界 到调用点 · receiver_source_missing"]
    n4 -.-> n5
    n4 -->|"结果赋给 result 并退出 switch"| n3
    n6["paymentApi.createPurchaseWithPaymentControl() · PaymentResource.java 752–754"]
    n2 -->|"PURCHASE"| n6
    n7["证据边界 到调用点 · receiver_source_missing"]
    n6 -.-> n7
    n6 -->|"结果赋给 result 并退出 switch"| n3
    n8["paymentApi.createCreditWithPaymentControl() · PaymentResource.java 757–759"]
    n2 -->|"CREDIT"| n8
    n9["证据边界 到调用点 · receiver_source_missing"]
    n8 -.-> n9
    n8 -->|"结果赋给 result 并退出 switch"| n3
    n10["HTTP 412 PRECONDITION_FAILED · PaymentResource.java 761–762"]
    n2 -->|"default"| n10
    end
```

- `repo.qa.509d700084a978c65b0b` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（rule 745–763）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（入口声明 720、switch 745、响应组装 764、实际调用 747–749、实际调用 752–754、实际调用 757–759、default 761–762）。

#### F002

**`PaymentMethodResource.deletePaymentMethod`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["DELETE 请求 → PaymentMethodResource.deletePaymentMethod · PaymentMethodResource.java 274"]
    n2["先执行 extractPluginProperties(pluginPropertiesString)，将结果绑定到 pluginProperties。 · PaymentMethodResource.java 282"]
    n1 --> n2
    n3["先执行 context.createCallContextNoAccountId(createdBy, reason, comment, request)，将结果绑定到 callC… · PaymentMethodResource.java 283"]
    n2 --> n3
    n4["先执行 accountUserApi.getAccountById(paymentMethod.getAccountId(), callContext)，将结果绑定到 accoun… · PaymentMethodResource.java 286"]
    n3 --> n4
    n5["paymentApi.deletePaymentMethod() · PaymentMethodResource.java 288"]
    n4 --> n5
    n6["证据边界 到调用点 · receiver_source_missing"]
    n5 -.-> n6
    n7["HTTP 204 NO_CONTENT · PaymentMethodResource.java 290"]
    n5 -->|"后续到达该返回时"| n7
    end
    subgraph d ["设计题的现状与提议"]
    n8["已有行为 · DELETE 请求 → PaymentMethodResource.deletePaymentMethod · PaymentMethodResource.java 274"]
    n9["已有调用 · paymentApi.deletePaymentMethod() · PaymentMethodResource.java 288"]
    n8 --> n9
    n10["证据边界 到调用点 · receiver_source_missing"]
    n9 -.-> n10
    n11["HTTP 204 NO_CONTENT · PaymentMethodResource.java 290"]
    n9 -->|"后续到达该返回时"| n11
    n12["拟议改动 · 先比对预期版本或状态"]
    n9 -.->|"设计推导"| n12
    n13["拟议验收 T1 · 第一个成功修改使另一个请求的前置条件过期，过期请求没有写入。"]
    n12 --> n13
    end
```

- `repo.qa.af156fec83ccd9499811` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java`（rule 288、entry 274、context-1 282、context-2 283、context-3 286）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java`（入口声明 274、实际调用 288、同方法后续返回 290）。
- `repo.qa.d88c0ed9fdfc5ccd3fea` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java`（rule 288、entry 274）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java`（入口声明 274、实际调用 288、同方法后续返回 290）。
  拟议改动。从 `PaymentMethodResource.deletePaymentMethod` 调用 deletePaymentMethod 的边界接入。把预期状态作为显式前置条件，在拥有变更权限的服务事务中原子比较后再写入。冲突返回当前版本和稳定错误码。
  - T1。通过 `PaymentMethodResource.deletePaymentMethod` 覆盖 `account`, `paymentMethodId`, `deleteDefaultPaymentMethodWithAutoPayOff`, `forceDefaultPaymentMethodDeletion`，执行以下用例。两个客户端读取同一状态后并发修改。 预期。第一个成功修改使另一个请求的前置条件过期，过期请求没有写入。

#### F003

**`PaymentGatewayResource.buildComboFormDescriptor`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → PaymentGatewayResource.buildComboFormDescriptor · PaymentGatewayResource.java 102"]
    n2["先执行 getOrCreateAccount(json.getAccount(), callContext)，将结果绑定到 account。 · PaymentGatewayResource.java 116"]
    n1 --> n2
    n3["先执行 getOrCreatePaymentMethod(account, json.getPaymentMethod(), paymentMethodPluginProperti… · PaymentGatewayResource.java 119"]
    n2 --> n3
    n4["先执行 extractPluginProperties(hostedPaymentPageFields != null ? hostedPaymentPageFields.getF… · PaymentGatewayResource.java 122"]
    n3 --> n4
    n5["paymentGatewayApi.buildFormDescriptorWithPaymentControl() · PaymentGatewayResource.java 124"]
    n4 --> n5
    n6["静态目标 DefaultPaymentGatewayApi.buildFormDescriptorWithPaymentControl · DefaultPaymentGatewayApi.java 79"]
    n5 -.-> n6
    n7["调用结果保存到 descriptor"]
    n5 --> n7
    n8["HTTP 200 OK · PaymentGatewayResource.java 127"]
    n7 -->|"后续到达该返回时"| n8
    end
    subgraph d ["设计题的现状与提议"]
    n9["已有行为 · POST 请求 → PaymentGatewayResource.buildComboFormDescriptor · PaymentGatewayResource.java 102"]
    n10["已有调用 · paymentGatewayApi.buildFormDescriptorWithPaymentControl() · PaymentGatewayResource.java 124"]
    n9 --> n10
    n11["静态目标 DefaultPaymentGatewayApi.buildFormDescriptorWithPaymentControl · DefaultPaymentGatewayApi.java 79"]
    n10 -.-> n11
    n12["调用结果保存到 descriptor"]
    n10 --> n12
    n13["HTTP 200 OK · PaymentGatewayResource.java 127"]
    n12 -->|"后续到达该返回时"| n13
    n14["拟议改动 · 持久化可追踪的投递状态"]
    n10 -.->|"设计推导"| n14
    n15["拟议验收 T1 · 仅符合有效期、会话与操作范围的请求可继续。"]
    n14 --> n15
    end
```

- `repo.qa.1b329cf9d4d65595d4c2` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentGatewayResource.java`（rule 124、entry 102、context-1 116、context-2 119、context-3 122）。`payment/src/main/java/org/killbill/billing/payment/api/DefaultPaymentGatewayApi.java`（call-target 79）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentGatewayResource.java`（入口声明 102、实际调用 124、同方法后续返回 127）。`payment/src/main/java/org/killbill/billing/payment/api/DefaultPaymentGatewayApi.java`（静态目标声明 79）。
- `repo.qa.c2f292ffa7a1cab18519` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentGatewayResource.java`（rule 124、entry 102）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentGatewayResource.java`（入口声明 102、实际调用 124、同方法后续返回 127）。`payment/src/main/java/org/killbill/billing/payment/api/DefaultPaymentGatewayApi.java`（静态目标声明 79）。
  拟议改动。从 `PaymentGatewayResource.buildComboFormDescriptor` 调用 buildFormDescriptorWithPaymentControl 的边界接入。由会话服务签发绑定账户和操作范围的短期描述符，在消费入口检查过期、绑定关系和重复使用。
  - T1。通过 `PaymentGatewayResource.buildComboFormDescriptor` 覆盖 `account`, `paymentMethodId`, `customFields`, `paymentOptions`，执行以下用例。在原会话、错误会话及过期后分别使用描述符。 预期。仅符合有效期、会话与操作范围的请求可继续。

#### F004

**`TransactionResource.notifyStateChanged`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → TransactionResource.notifyStateChanged · TransactionResource.java 156"]
    n2["先执行 context.createCallContextNoAccountId(createdBy, reason, comment, request)，将结果绑定到 callC… · TransactionResource.java 169"]
    n1 --> n2
    n3["先执行 accountUserApi.getAccountById(payment.getAccountId(), callContext)，将结果绑定到 account。 · TransactionResource.java 173"]
    n2 --> n3
    n4["先执行 TransactionStatus.SUCCESS.name().equals(json.getStatus())，将结果绑定到 success。 · TransactionResource.java 175"]
    n3 --> n4
    n5["paymentApi.notifyPendingTransactionOfStateChangedWithPaymentControl() · TransactionResource.java 176"]
    n4 --> n5
    n6["证据边界 到调用点 · receiver_source_missing"]
    n5 -.-> n6
    n7["调用结果保存到 result"]
    n5 --> n7
    n8["返回 uriBuilder.buildResponse(uriInfo, PaymentResource.class, #34;getPayment#34;, result… · TransactionResource.java 178"]
    n7 -->|"后续到达该返回时"| n8
    end
    subgraph d ["设计题的现状与提议"]
    n9["已有行为 · POST 请求 → TransactionResource.notifyStateChanged · TransactionResource.java 156"]
    n10["已有调用 · paymentApi.notifyPendingTransactionOfStateChangedWithPaymentControl() · TransactionResource.java 176"]
    n9 --> n10
    n11["证据边界 到调用点 · receiver_source_missing"]
    n10 -.-> n11
    n12["调用结果保存到 result"]
    n10 --> n12
    n13["返回 uriBuilder.buildResponse(uriInfo, PaymentResource.class, #34;getPayment#34;, result… · TransactionResource.java 178"]
    n12 -->|"后续到达该返回时"| n13
    n14["拟议改动 · 稳定业务顺序与重放规则"]
    n10 -.->|"设计推导"| n14
    n15["拟议验收 T1 · 同对象按规则合并或去重，另一对象独立处理。"]
    n14 --> n15
    end
```

- `repo.qa.30752a26c1b168240429` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java`（rule 176、entry 156、context-1 169、context-2 173、context-3 175）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java`（入口声明 156、实际调用 176、同方法后续返回 178）。
- `repo.qa.13666b8e1818b00f1315` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java`（rule 176、entry 156）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java`（入口声明 156、实际调用 176、同方法后续返回 178）。
  拟议改动。从 `TransactionResource.notifyStateChanged` 调用 notifyPendingTransactionOfStateChangedWithPaymentControl 的边界接入。在事件接收与业务调用之间以业务键保存已处理序号或窗口记录，再在同一一致性边界决定忽略、合并或调用。
  - T1。通过 `TransactionResource.notifyStateChanged` 覆盖 `account`, `transactionId`, `success`, `paymentOptions`，执行以下用例。对同一对象交错发送新旧事件并重放一条，同时发送另一对象的事件。 预期。同对象按规则合并或去重，另一对象独立处理。

#### F005

**`PaymentResource.cancelScheduledPaymentTransactionById`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["DELETE 请求 → PaymentResource.cancelScheduledPaymentTransactionById · PaymentResource.java 775"]
    n2["先执行 context.createCallContextNoAccountId(createdBy, reason, comment, request)，将结果绑定到 callC… · PaymentResource.java 781"]
    n1 --> n2
    n3["paymentApi.cancelScheduledPaymentTransaction() · PaymentResource.java 782"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["HTTP 204 NO_CONTENT · PaymentResource.java 783"]
    n3 -->|"后续到达该返回时"| n5
    end
```

- `repo.qa.a1cd5369c5888442ef61` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（rule 782、entry 775、context-1 781）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（入口声明 775、实际调用 782、同方法后续返回 783）。

#### F006

**`PaymentGatewayResource.processNotification`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → PaymentGatewayResource.processNotification · PaymentGatewayResource.java 172"]
    n2["先执行 extractPluginProperties(pluginPropertiesString)，将结果绑定到 pluginProperties。 · PaymentGatewayResource.java 181"]
    n1 --> n2
    n3["先执行 createControlPluginApiPaymentOptions(paymentControlPluginNames)，将结果绑定到 paymentOptions。 · PaymentGatewayResource.java 182"]
    n2 --> n3
    n4["先执行 context.createCallContextNoAccountId(createdBy, reason, comment, request)，将结果绑定到 callC… · PaymentGatewayResource.java 183"]
    n3 --> n4
    n5["paymentGatewayApi.processNotificationWithPaymentControl() · PaymentGatewayResource.java 193"]
    n4 --> n5
    n6["静态目标 DefaultPaymentGatewayApi.processNotificationWithPaymentControl · DefaultPaymentGatewayApi.java 95"]
    n5 -.-> n6
    n7["调用结果保存到 notification"]
    n5 --> n7
    n8["返回 result.toResponse() · PaymentGatewayResource.java 197"]
    n7 -->|"后续到达该返回时"| n8
    end
    subgraph d ["设计题的现状与提议"]
    n9["已有行为 · POST 请求 → PaymentGatewayResource.processNotification · PaymentGatewayResource.java 172"]
    n10["已有调用 · paymentGatewayApi.processNotificationWithPaymentControl() · PaymentGatewayResource.java 193"]
    n9 --> n10
    n11["静态目标 DefaultPaymentGatewayApi.processNotificationWithPaymentControl · DefaultPaymentGatewayApi.java 95"]
    n10 -.-> n11
    n12["调用结果保存到 notification"]
    n10 --> n12
    n13["返回 result.toResponse() · PaymentGatewayResource.java 197"]
    n12 -->|"后续到达该返回时"| n13
    n14["拟议改动 · 稳定业务顺序与重放规则"]
    n10 -.->|"设计推导"| n14
    n15["拟议验收 T1 · 同对象按规则合并或去重，另一对象独立处理。"]
    n14 --> n15
    end
```

- `repo.qa.d6d8f098cb4b57af3270` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentGatewayResource.java`（rule 193、entry 172、context-1 181、context-2 182、context-3 183）。`payment/src/main/java/org/killbill/billing/payment/api/DefaultPaymentGatewayApi.java`（call-target 95）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentGatewayResource.java`（入口声明 172、实际调用 193、同方法后续返回 197）。`payment/src/main/java/org/killbill/billing/payment/api/DefaultPaymentGatewayApi.java`（静态目标声明 95）。
- `repo.qa.c3a905bb28185391a9fb` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentGatewayResource.java`（rule 193、entry 172）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentGatewayResource.java`（入口声明 172、实际调用 193、同方法后续返回 197）。`payment/src/main/java/org/killbill/billing/payment/api/DefaultPaymentGatewayApi.java`（静态目标声明 95）。
  拟议改动。从 `PaymentGatewayResource.processNotification` 调用 processNotificationWithPaymentControl 的边界接入。在事件接收与业务调用之间以业务键保存已处理序号或窗口记录，再在同一一致性边界决定忽略、合并或调用。
  - T1。通过 `PaymentGatewayResource.processNotification` 覆盖 `notificationPayload`, `pluginName`, `paymentOptions`，执行以下用例。对同一对象交错发送新旧事件并重放一条，同时发送另一对象的事件。 预期。同对象按规则合并或去重，另一对象独立处理。

#### F007

**`PaymentMethodResource.getPaymentMethodAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → PaymentMethodResource.getPaymentMethodAuditLogsWithHistory · PaymentMethodResource.java 370"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · PaymentMethodResource.java 372"]
    n1 --> n2
    n3["paymentApi.getPaymentMethodAuditLogsWithHistoryForId() · PaymentMethodResource.java 373"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · PaymentMethodResource.java 374"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.a04e26684ce30f086391` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java`（rule 373、entry 370、context-1 372）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java`（入口声明 370、实际调用 373、同方法后续返回 374）。

#### F008

**`PaymentResource.getPaymentAttemptAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → PaymentResource.getPaymentAttemptAuditLogsWithHistory · PaymentResource.java 950"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · PaymentResource.java 952"]
    n1 --> n2
    n3["paymentApi.getPaymentAttemptAuditLogsWithHistoryForId() · PaymentResource.java 953"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · PaymentResource.java 954"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.7a818dab6a44fc9673d8` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（rule 953、entry 950、context-1 952）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（入口声明 950、实际调用 953、同方法后续返回 954）。

#### F009

**`TransactionResource.getPaymentByTransactionExternalKey`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → TransactionResource.getPaymentByTransactionExternalKey · TransactionResource.java 133"]
    n2["先执行 extractPluginProperties(pluginPropertiesString)，将结果绑定到 pluginProperties。 · TransactionResource.java 139"]
    n1 --> n2
    n3["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · TransactionResource.java 140"]
    n2 --> n3
    n4["paymentApi.getPaymentByTransactionExternalKey() · TransactionResource.java 141"]
    n3 --> n4
    n5["证据边界 到调用点 · receiver_source_missing"]
    n4 -.-> n5
    n6["调用结果保存到 payment"]
    n4 --> n6
    n7["HTTP 200 OK · TransactionResource.java 144"]
    n6 -->|"后续到达该返回时"| n7
    end
```

- `repo.qa.06faf76bc3bbcee24fc1` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java`（rule 141、entry 133、context-1 139、context-2 140）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java`（入口声明 133、实际调用 141、同方法后续返回 144）。

#### F010

**`PaymentBusEventHandler.processPaymentEvent`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["PaymentInternalEvent 事件 → PaymentBusEventHandler.processPaymentEvent · PaymentBusEventHandler.java 148"]
    n2{"(busDispatcherOptimizer.shouldDispatch(event)) · PaymentBusEventHandler.java 149"}
    n1 --> n2
    n3["janitor.processPaymentEvent() · PaymentBusEventHandler.java 150"]
    n2 -->|"成立"| n3
    n4["静态目标 Janitor.processPaymentEvent · Janitor.java 147"]
    n3 -.-> n4
    n5["处理器完成该调用 · 返回类型 void"]
    n3 --> n5
    end
    subgraph d ["设计题的现状与提议"]
    n6["已有行为 · PaymentInternalEvent 事件 → PaymentBusEventHandler.processPaymentEvent · PaymentBusEventHandler.java 148"]
    n7["已有调用 · janitor.processPaymentEvent() · PaymentBusEventHandler.java 150"]
    n6 --> n7
    n8["静态目标 Janitor.processPaymentEvent · Janitor.java 147"]
    n7 -.-> n8
    n9["处理器完成该调用 · 返回类型 void"]
    n7 --> n9
    n10["拟议改动 · 稳定业务顺序与重放规则"]
    n7 -.->|"设计推导"| n10
    n11["拟议验收 T1 · 同对象按规则合并或去重，另一对象独立处理。"]
    n10 --> n11
    end
```

- `repo.qa.b20d4952d3f663c0d8ec` · **业务问答**。原记录源码位置 `payment/src/main/java/org/killbill/billing/payment/bus/PaymentBusEventHandler.java`（rule 149–150、entry 148）。`payment/src/main/java/org/killbill/billing/payment/core/janitor/Janitor.java`（call-target 147）。
  图中核对位置 `payment/src/main/java/org/killbill/billing/payment/bus/PaymentBusEventHandler.java`（入口声明 148、调用所在条件 149、实际调用 150）。`payment/src/main/java/org/killbill/billing/payment/core/janitor/Janitor.java`（静态目标声明 147）。
- `repo.qa.64566462432b24ef2697` · **架构设计**。原记录源码位置 `payment/src/main/java/org/killbill/billing/payment/bus/PaymentBusEventHandler.java`（rule 149–150、entry 148）。
  图中核对位置 `payment/src/main/java/org/killbill/billing/payment/bus/PaymentBusEventHandler.java`（入口声明 148、实际调用 150）。`payment/src/main/java/org/killbill/billing/payment/core/janitor/Janitor.java`（静态目标声明 147）。
  拟议改动。从 `PaymentBusEventHandler.processPaymentEvent` 调用 processPaymentEvent 的边界接入。在事件接收与业务调用之间以业务键保存已处理序号或窗口记录，再在同一一致性边界决定忽略、合并或调用。
  - T1。通过 `PaymentBusEventHandler.processPaymentEvent` 覆盖 `event`，执行以下用例。对同一对象交错发送新旧事件并重放一条，同时发送另一对象的事件。 预期。同对象按规则合并或去重，另一对象独立处理。

#### F011

**`PaymentMethodResource.getPaymentMethods`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → PaymentMethodResource.getPaymentMethods · PaymentMethodResource.java 202"]
    n2{"(Strings.isNullOrEmpty(pluginName)) · PaymentMethodResource.java 213"}
    n1 --> n2
    n3["paymentApi.getPaymentMethods() · PaymentMethodResource.java 214"]
    n2 -->|"成立"| n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["返回 buildPaymentMethodsStreamingPaginationResponse(paymentMethods, nextPageUri, a… · PaymentMethodResource.java 227"]
    n3 -->|"后续到达该返回时"| n5
    end
    subgraph d ["设计题的现状与提议"]
    n6["已有行为 · GET 请求 → PaymentMethodResource.getPaymentMethods · PaymentMethodResource.java 202"]
    n7{"已有判断 · (Strings.isNullOrEmpty(pluginName)) · PaymentMethodResource.java 213–217"}
    n6 --> n7
    n8["已有操作 · paymentMethods = paymentApi.getPaymentMethods(offset, limit, withPluginInfo, pluginProperties, tenantC… · PaymentMethodResource.java 213–215"]
    n7 -->|"成立"| n8
    n9["已有操作 · paymentMethods = paymentApi.getPaymentMethods(offset, limit, pluginName, withPluginInfo, pluginPropert… · PaymentMethodResource.java 215–217"]
    n7 -->|"否则"| n9
    n10["拟议改动 · 暴露可选选择依据"]
    n7 -.->|"设计推导"| n10
    n11["拟议验收 T1 · 响应头对应实际分支，查询结果与关闭标记时一致。"]
    n10 --> n11
    n12["拟议验收 T2 · 响应没有来源头，分页结果和链接保持一致。"]
    n10 --> n12
    end
```

- `repo.qa.f2fa48903003819cd599` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java`（rule 213–214、entry 202）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java`（入口声明 202、调用所在条件 213、实际调用 214、同方法后续返回 227）。
- `repo.qa.13ddfd99c99e08457fc2` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java`（rule 213–217、entry-context 202–217）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java`（入口声明 202、原有规则分支 213–217、原分支 213–215、原分支 215–217）。
  拟议改动。在 `PaymentMethodResource.getPaymentMethods` 的两个查询分支记录实际分支，在汇合后构造响应时按请求选项发送 `default` 或 `explicit`。
  - T1。分别触发两个查询分支并开启标记。 预期。响应头对应实际分支，查询结果与关闭标记时一致。
  - T2。关闭标记并查询多页结果。 预期。响应没有来源头，分页结果和链接保持一致。

#### F012

**`PaymentResource.getPaymentAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → PaymentResource.getPaymentAuditLogsWithHistory · PaymentResource.java 936"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · PaymentResource.java 938"]
    n1 --> n2
    n3["paymentApi.getPaymentAuditLogsWithHistoryForId() · PaymentResource.java 939"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · PaymentResource.java 940"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.fab9e5e9f10d3f548399` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（rule 939、entry 936、context-1 938）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（入口声明 936、实际调用 939、同方法后续返回 940）。

#### F013

**`TransactionResource.getTransactionAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → TransactionResource.getTransactionAuditLogsWithHistory · TransactionResource.java 313"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · TransactionResource.java 315"]
    n1 --> n2
    n3["paymentApi.getPaymentTransactionAuditLogsWithHistoryForId() · TransactionResource.java 316"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · TransactionResource.java 317"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.5e1d292b99b83e0f3ee0` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java`（rule 316、entry 313、context-1 315）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java`（入口声明 313、实际调用 316、同方法后续返回 317）。

#### F014

**`PaymentMethodResource.searchPaymentMethods`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → PaymentMethodResource.searchPaymentMethods · PaymentMethodResource.java 236"]
    n2{"(Strings.isNullOrEmpty(pluginName)) · PaymentMethodResource.java 249"}
    n1 --> n2
    n3["paymentApi.searchPaymentMethods() · PaymentMethodResource.java 250"]
    n2 -->|"成立"| n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["返回 buildPaymentMethodsStreamingPaginationResponse(paymentMethods, nextPageUri, a… · PaymentMethodResource.java 263"]
    n3 -->|"后续到达该返回时"| n5
    end
```

- `repo.qa.e2f2531b1e0aca1eebc6` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java`（rule 249–250、entry 236）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java`（入口声明 236、调用所在条件 249、实际调用 250、同方法后续返回 263）。

#### F015

**`PaymentResource.getCustomFields`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → PaymentResource.getCustomFields · PaymentResource.java 814"]
    n2["super.getCustomFields() · PaymentResource.java 817"]
    n1 --> n2
    n3["证据边界 到调用点 · argument_or_parameter_type_unknown"]
    n2 -.-> n3
    n4["直接返回调用结果 · PaymentResource.java 817"]
    n2 --> n4
    end
```

- `repo.qa.7b2b5dc513c40f307976` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（rule 817、entry 814）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（入口声明 814、实际调用 817、直接返回 817）。

#### F016

**`TransactionResource.getCustomFields`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → TransactionResource.getCustomFields · TransactionResource.java 189"]
    n2["super.getCustomFields() · TransactionResource.java 192"]
    n1 --> n2
    n3["静态目标 JaxRsResourceBase.getCustomFields · JaxRsResourceBase.java 245"]
    n2 -.-> n3
    n4["已引用的下游语句 final List#60;CustomField#62; fields = customFieldUserApi.getCustomFieldsFo… · JaxRsResourceBase.java 246"]
    n3 -.-> n4
    n5["直接返回调用结果 · TransactionResource.java 192"]
    n2 --> n5
    end
```

- `repo.qa.eb7f0e98a818c99e75af` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java`（rule 192、entry 189、object-scope-1 320–323）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 245、downstream 246）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java`（入口声明 189、实际调用 192、直接返回 192）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（静态目标声明 245）。

#### F017

**`PaymentMethodResource.getCustomFields`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → PaymentMethodResource.getCustomFields · PaymentMethodResource.java 300"]
    n2["super.getCustomFields() · PaymentMethodResource.java 303"]
    n1 --> n2
    n3["静态目标 JaxRsResourceBase.getCustomFields · JaxRsResourceBase.java 245"]
    n2 -.-> n3
    n4["已引用的下游语句 final List#60;CustomField#62; fields = customFieldUserApi.getCustomFieldsFo… · JaxRsResourceBase.java 246"]
    n3 -.-> n4
    n5["直接返回调用结果 · PaymentMethodResource.java 303"]
    n2 --> n5
    end
```

- `repo.qa.1f07195cecd530b0c945` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java`（rule 303、entry 300、object-scope-1 377–380）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 245、downstream 246）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java`（入口声明 300、实际调用 303、直接返回 303）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（静态目标声明 245）。

#### F018

**`PaymentResource.createPaymentCustomFields`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → PaymentResource.createPaymentCustomFields · PaymentResource.java 828"]
    n2["super.createCustomFields() · PaymentResource.java 835–836"]
    n1 --> n2
    n3["证据边界 到调用点 · argument_or_parameter_type_unknown"]
    n2 -.-> n3
    n4["直接返回调用结果 · PaymentResource.java 835–836"]
    n2 --> n4
    end
```

- `repo.qa.553e3f678eb51450ae54` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（rule 835–836、entry 828）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（入口声明 828、实际调用 835–836、直接返回 835–836）。

#### F019

**`PaymentResource.deletePaymentCustomFields`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["DELETE 请求 → PaymentResource.deletePaymentCustomFields · PaymentResource.java 865"]
    n2["super.deleteCustomFields() · PaymentResource.java 871–872"]
    n1 --> n2
    n3["证据边界 到调用点 · argument_or_parameter_type_unknown"]
    n2 -.-> n3
    n4["直接返回调用结果 · PaymentResource.java 871–872"]
    n2 --> n4
    end
```

- `repo.qa.33a71c57dbc2a6a06777` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（rule 871–872、entry 865）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（入口声明 865、实际调用 871–872、直接返回 871–872）。

#### F020

**`PaymentResource.chargebackReversalPayment`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → PaymentResource.chargebackReversalPayment · PaymentResource.java 647"]
    n2["chargebackReversalPaymentInternal() · PaymentResource.java 656"]
    n1 --> n2
    n3["静态目标 PaymentResource.chargebackReversalPaymentInternal · PaymentResource.java 683"]
    n2 -.-> n3
    n4["直接返回调用结果 · PaymentResource.java 656"]
    n2 --> n4
    end
    subgraph d ["设计题的现状与提议"]
    n5["已有行为 · POST 请求 → PaymentResource.chargebackReversalPayment · PaymentResource.java 647"]
    n6["已有调用 · chargebackReversalPaymentInternal() · PaymentResource.java 656"]
    n5 --> n6
    n7["静态目标 PaymentResource.chargebackReversalPaymentInternal · PaymentResource.java 683"]
    n6 -.-> n7
    n8["直接返回调用结果 · PaymentResource.java 656"]
    n6 --> n8
    n9["已有变体 · PaymentResource.chargebackReversalPaymentByExternalKey → chargebackReversalPaymentInternal() · PaymentResource.java 680"]
    n9 -.->|"同一规则的变体"| n6
    n10["拟议改动 · 以关联标识记录业务审计"]
    n6 -.->|"设计推导"| n10
    n11["拟议验收 T1 · 成功操作可通过业务标识查到相关审计字段，失败操作没有成功记录。"]
    n10 --> n11
    n12["拟议验收 T2 · 成功操作可通过业务标识查到相关审计字段，失败操作没有成功记录。"]
    n10 --> n12
    end
```

- `repo.qa.a32237904f55e575e54b` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（rule 656、entry 647、call-target 683）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（入口声明 647、实际调用 656、静态目标声明 683、直接返回 656）。
- `repo.qa.5840a6888fbe82d3c227` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（rule 656、entry 647、variant-1 680）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（入口声明 647、实际调用 656、静态目标声明 683、直接返回 656）。
  拟议改动。从 `PaymentResource.chargebackReversalPayment` 调用 chargebackReversalPaymentInternal 的边界接入。为变更生成关联标识，在业务变更提交处由已核验的实体写入最少必要审计字段。按原实体权限提供查询。
  - T1。通过 `PaymentResource.chargebackReversalPayment` 覆盖 `json`, `paymentId`, `paymentControlPluginNames`，执行以下用例。提交一次成功操作并让另一次操作在提交前失败。 预期。成功操作可通过业务标识查到相关审计字段，失败操作没有成功记录。
  - T2。对同一个业务对象，先用 `PaymentResource.chargebackReversalPayment` 的 `json`, `paymentId`, `paymentControlPluginNames`，再用 `PaymentResource.chargebackReversalPaymentByExternalKey` 的 `json`, `paymentControlPluginNames` 重跑上述用例。 预期。成功操作可通过业务标识查到相关审计字段，失败操作没有成功记录。

#### F021

**`TransactionResource.getTags`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → TransactionResource.getTags · TransactionResource.java 260"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · TransactionResource.java 264"]
    n1 --> n2
    n3["先执行 paymentApi.getPaymentByTransactionId(id, false, false, Collections.emptyList(), tenant… · TransactionResource.java 265"]
    n2 --> n3
    n4["super.getTags() · TransactionResource.java 266"]
    n3 --> n4
    n5["静态目标 JaxRsResourceBase.getTags · JaxRsResourceBase.java 201"]
    n4 -.-> n5
    n6["已引用的下游语句 final List#60;Tag#62; tags = tagUserApi.getTagsForObject(taggedObjectId, ge… · JaxRsResourceBase.java 202"]
    n5 -.-> n6
    n7["直接返回调用结果 · TransactionResource.java 266"]
    n4 --> n7
    end
```

- `repo.qa.a8cbcc6e8d81e0b3c88b` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java`（rule 266、entry 260、context-1 264、context-2 265、object-scope-1 320–323）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 201、downstream 202）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java`（入口声明 260、实际调用 266、直接返回 266）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（静态目标声明 201）。

#### F022

**`PaymentMethodResource.getPaymentMethod`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → PaymentMethodResource.getPaymentMethod · PaymentMethodResource.java 127"]
    n2["先执行 extractPluginProperties(pluginPropertiesString)，将结果绑定到 pluginProperties。 · PaymentMethodResource.java 133"]
    n1 --> n2
    n3["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · PaymentMethodResource.java 134"]
    n2 --> n3
    n4["paymentApi.getPaymentMethodById() · PaymentMethodResource.java 136"]
    n3 --> n4
    n5["证据边界 到调用点 · receiver_source_missing"]
    n4 -.-> n5
    n6["调用结果保存到 paymentMethod"]
    n4 --> n6
    n7["返回 buildPaymentMethodResponse(paymentMethod, auditMode, tenantContext) · PaymentMethodResource.java 137"]
    n6 -->|"后续到达该返回时"| n7
    end
    subgraph d ["设计题的现状与提议"]
    n8["已有行为 · GET 请求 → PaymentMethodResource.getPaymentMethod · PaymentMethodResource.java 127"]
    n9["已有调用 · paymentApi.getPaymentMethodById() · PaymentMethodResource.java 136"]
    n8 --> n9
    n10["证据边界 到调用点 · receiver_source_missing"]
    n9 -.-> n10
    n11["调用结果保存到 paymentMethod"]
    n9 --> n11
    n12["返回 buildPaymentMethodResponse(paymentMethod, auditMode, tenantContext) · PaymentMethodResource.java 137"]
    n11 -->|"后续到达该返回时"| n12
    n13["已有声明 · HTTP 404 · PaymentMethodResource.java 124–126"]
    n8 -.->|"接口公开错误契约"| n13
    n14["已有变体 · PaymentMethodResource.getPaymentMethodByKey → getPaymentMethodByExternalKey() · PaymentMethodResource.java 155–156"]
    n14 -.->|"同一规则的变体"| n9
    n15["拟议改动 · 成功命中时追加可选查询元数据"]
    n9 -.->|"设计推导"| n15
    n16["拟议验收 T1 · 默认响应保留原结构。启用后，命中时返回原数据及 FOUND。依赖失败的状态码和错误体沿用原响应。"]
    n15 --> n16
    n17["拟议验收 T2 · 沿用原未找到错误的状态码和错误体。"]
    n15 --> n17
    n18["拟议验收 T3 · 默认响应保留原结构。启用后，命中时返回原数据及 FOUND。依赖失败的状态码和错误体沿用原响应。"]
    n15 --> n18
    n19["拟议验收 T4 · 沿用原未找到错误的状态码和错误体。"]
    n15 --> n19
    end
```

- `repo.qa.7ab025bbe1a39b3bc097` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java`（rule 136、entry 127、context-1 133、context-2 134）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java`（入口声明 127、实际调用 136、同方法后续返回 137）。
- `repo.qa.96ed31c22108f9151ffc` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java`（rule 136、entry 127、lookup-flow 136–137、lookup-error-contract 124–126、variant-1 155–156）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentMethodResource.java`（入口声明 127、实际调用 136、同方法后续返回 137）。
  拟议改动。从 `PaymentMethodResource.getPaymentMethod` 调用 getPaymentMethodById 的边界接入。在成功响应组装处保留原响应数据，以 `paymentMethod` 的命中结果生成元数据。`includeLookupMeta=true` 时返回原数据和 `lookupMeta.matchState=FOUND`。缺省响应保持原表示，原有异常和错误状态照常返回。
  - T1。通过 `PaymentMethodResource.getPaymentMethod` 覆盖 `paymentMethodId`, `includedDeleted`, `withPluginInfo`，执行以下用例。分别在默认请求与 `includeLookupMeta=true` 下查询已有数据，再模拟依赖失败。 预期。默认响应保留原结构。启用后，命中时返回原数据及 `FOUND`。依赖失败的状态码和错误体沿用原响应。
  - T2。启用 `includeLookupMeta=true`，用一个不存在的标识执行查询。 预期。沿用原未找到错误的状态码和错误体。
  - T3。对同一个业务对象，先用 `PaymentMethodResource.getPaymentMethod` 的 `paymentMethodId`, `includedDeleted`, `withPluginInfo`，再用 `PaymentMethodResource.getPaymentMethodByKey` 的 `externalKey`, `includedDeleted`, `withPluginInfo` 重跑上述用例。 预期。默认响应保留原结构。启用后，命中时返回原数据及 `FOUND`。依赖失败的状态码和错误体沿用原响应。
  - T4。`PaymentMethodResource.getPaymentMethodByKey` · 启用 `includeLookupMeta=true`，用一个不存在的标识执行查询。 预期。沿用原未找到错误的状态码和错误体。

#### F023

**`TransactionResource.createTransactionTags`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → TransactionResource.createTransactionTags · TransactionResource.java 277"]
    n2["super.createTags() · TransactionResource.java 284–285"]
    n1 --> n2
    n3["静态目标 JaxRsResourceBase.createTags · JaxRsResourceBase.java 224"]
    n2 -.-> n3
    n4["已引用的下游语句 tagUserApi.addTags() · JaxRsResourceBase.java 229"]
    n3 -.-> n4
    n5["直接返回调用结果 · TransactionResource.java 284–285"]
    n2 --> n5
    end
```

- `repo.qa.4b2a56ece20fa9271bda` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java`（rule 284–285、entry 277、object-scope-1 320–323）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 224、downstream 229）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java`（入口声明 277、实际调用 284–285、直接返回 284–285）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（静态目标声明 224）。

#### F024

**`PaymentResource.cancelScheduledPaymentTransaction`**

```mermaid
flowchart TD
    subgraph d ["设计题的现状与提议"]
    n1["已有行为 · DELETE 请求 → PaymentResource.cancelScheduledPaymentTransactionById · PaymentResource.java 775"]
    n2["已有调用 · paymentApi.cancelScheduledPaymentTransaction() · PaymentResource.java 782"]
    n1 --> n2
    n3["证据边界 到调用点 · receiver_source_missing"]
    n2 -.-> n3
    n4["HTTP 204 NO_CONTENT · PaymentResource.java 783"]
    n2 -->|"后续到达该返回时"| n4
    n5["已有变体 · PaymentResource.cancelScheduledPaymentTransactionByExternalKey → cancelScheduledPaymentTransaction() · PaymentResource.java 801"]
    n5 -.->|"同一规则的变体"| n2
    n6["拟议改动 · 竞态下持久化唯一 scheduleState"]
    n2 -.->|"设计推导"| n6
    n7["拟议验收 T1 · 取消先提交返回 CANCELLED，执行先提交返回 ALREADY_EXECUTED。重复请求获得已提交的状态，终态转换只发…"]
    n6 --> n7
    n8["拟议验收 T2 · 取消先提交返回 CANCELLED，执行先提交返回 ALREADY_EXECUTED。重复请求获得已提交的状态，终态转换只发…"]
    n6 --> n8
    end
```

- `repo.qa.c1ca16ab2cc6bc3b727c` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（rule 782、entry 775、variant-1 801）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（入口声明 775、实际调用 782、同方法后续返回 783）。
  拟议改动。从 `PaymentResource.cancelScheduledPaymentTransactionById` 调用 cancelScheduledPaymentTransaction 的边界接入。在调度服务中先把请求标识解析到同一排程记录。执行端和取消端对同一记录做原子状态转换。资源层在 `includeScheduleState=true` 时映射服务返回的 `scheduleState`，缺省保留原响应。
  - T1。通过 `PaymentResource.cancelScheduledPaymentTransactionById` 覆盖 `paymentTransactionId`，执行以下用例。分别安排取消先提交、执行先提交和重复取消三种情况。 预期。取消先提交返回 `CANCELLED`，执行先提交返回 `ALREADY_EXECUTED`。重复请求获得已提交的状态，终态转换只发生一次。
  - T2。对同一个业务对象，先用 `PaymentResource.cancelScheduledPaymentTransactionById` 的 `paymentTransactionId`，再用 `PaymentResource.cancelScheduledPaymentTransactionByExternalKey` 的 `paymentTransactionExternalKey` 重跑上述用例。 预期。取消先提交返回 `CANCELLED`，执行先提交返回 `ALREADY_EXECUTED`。重复请求获得已提交的状态，终态转换只发生一次。

#### F025

**`PaymentResource.refundPayment`**

```mermaid
flowchart TD
    subgraph d ["设计题的现状与提议"]
    n1["已有行为 · POST 请求 → PaymentResource.refundPayment · PaymentResource.java 405"]
    n2["已有调用 · refundPaymentInternal() · PaymentResource.java 414"]
    n1 --> n2
    n3["静态目标 PaymentResource.refundPaymentInternal · PaymentResource.java 442"]
    n2 -.-> n3
    n4["直接返回调用结果 · PaymentResource.java 414"]
    n2 --> n4
    n5["已有变体 · PaymentResource.refundPaymentByExternalKey → refundPaymentInternal() · PaymentResource.java 438"]
    n5 -.->|"同一规则的变体"| n2
    n6["拟议改动 · 先计算预览并保留提交路径"]
    n2 -.->|"设计推导"| n6
    n7["拟议验收 T1 · 相同状态下结果一致，预览本身没有写入，正式操作使用新状态重新计算。"]
    n6 --> n7
    n8["拟议验收 T2 · 相同状态下结果一致，预览本身没有写入，正式操作使用新状态重新计算。"]
    n6 --> n8
    end
```

- `repo.qa.883c1f2d79757b092347` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（rule 414、entry 405、variant-1 438）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（入口声明 405、实际调用 414、静态目标声明 442、直接返回 414）。
  拟议改动。从 `PaymentResource.refundPayment` 调用 refundPaymentInternal 的边界接入。新增只读预览入口，从与执行路径相同的已授权输入快照计算提案。抽取纯计算逻辑，正式写入仍由原路径完成并重新判定状态。
  - T1。通过 `PaymentResource.refundPayment` 覆盖 `json`, `paymentId`, `paymentControlPluginNames`，执行以下用例。固定输入和参考时刻比较预览与实际操作，再在预览后改变状态。 预期。相同状态下结果一致，预览本身没有写入，正式操作使用新状态重新计算。
  - T2。对同一个业务对象，先用 `PaymentResource.refundPayment` 的 `json`, `paymentId`, `paymentControlPluginNames`，再用 `PaymentResource.refundPaymentByExternalKey` 的 `json`, `paymentControlPluginNames` 重跑上述用例。 预期。相同状态下结果一致，预览本身没有写入，正式操作使用新状态重新计算。

#### F026

**`PaymentResource.captureAuthorization`**

```mermaid
flowchart TD
    subgraph d ["设计题的现状与提议"]
    n1["已有行为 · POST 请求 → PaymentResource.captureAuthorization · PaymentResource.java 327"]
    n2["已有调用 · captureAuthorizationInternal() · PaymentResource.java 336"]
    n1 --> n2
    n3["静态目标 PaymentResource.captureAuthorizationInternal · PaymentResource.java 362"]
    n2 -.-> n3
    n4["直接返回调用结果 · PaymentResource.java 336"]
    n2 --> n4
    n5["已有变体 · PaymentResource.captureAuthorizationByExternalKey → captureAuthorizationInternal() · PaymentResource.java 359"]
    n5 -.->|"同一规则的变体"| n2
    n6["拟议改动 · 派发前校验参数组合"]
    n2 -.->|"设计推导"| n6
    n7["拟议验收 T1 · 有效输入继续原操作。违规输入得到对应规则码且没有产生部分更新。"]
    n6 --> n7
    n8["拟议验收 T2 · 有效输入继续原操作。违规输入得到对应规则码且没有产生部分更新。"]
    n6 --> n8
    end
```

- `repo.qa.99245affae94687eae4f` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（rule 336、entry 327、variant-1 359）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（入口声明 327、实际调用 336、静态目标声明 362、直接返回 336）。
  拟议改动。从 `PaymentResource.captureAuthorization` 调用 captureAuthorizationInternal 的边界接入。在操作所属服务中用同一份已授权业务快照完成输入与交叉字段检查，再进入调用链。返回稳定的规则码和失败字段。
  - T1。通过 `PaymentResource.captureAuthorization` 覆盖 `json`, `paymentId`, `paymentControlPluginNames`，执行以下用例。构造一个满足边界的输入及一个只违反目标规则的输入。 预期。有效输入继续原操作。违规输入得到对应规则码且没有产生部分更新。
  - T2。对同一个业务对象，先用 `PaymentResource.captureAuthorization` 的 `json`, `paymentId`, `paymentControlPluginNames`，再用 `PaymentResource.captureAuthorizationByExternalKey` 的 `json`, `paymentControlPluginNames` 重跑上述用例。 预期。有效输入继续原操作。违规输入得到对应规则码且没有产生部分更新。

#### F027

**`PaymentResource.completeTransaction`**

```mermaid
flowchart TD
    subgraph d ["设计题的现状与提议"]
    n1["已有行为 · PUT 请求 → PaymentResource.completeTransaction · PaymentResource.java 268"]
    n2["已有调用 · completeTransactionInternalWithoutPayment() · PaymentResource.java 277"]
    n1 --> n2
    n3["证据边界 到调用点 · no_compatible_signature"]
    n2 -.-> n3
    n4["HTTP 204 NO_CONTENT · PaymentResource.java 278"]
    n2 -->|"后续到达该返回时"| n4
    n5["已有变体 · PaymentResource.completeTransactionByExternalKey → completeTransactionInternalWithoutPayment() · PaymentResource.java 303"]
    n5 -.->|"同一规则的变体"| n2
    n6["拟议改动 · 派发前校验参数组合"]
    n2 -.->|"设计推导"| n6
    n7["拟议验收 T1 · 有效输入继续原操作。违规输入得到对应规则码且没有产生部分更新。"]
    n6 --> n7
    n8["拟议验收 T2 · 有效输入继续原操作。违规输入得到对应规则码且没有产生部分更新。"]
    n6 --> n8
    end
```

- `repo.qa.9cd81f4a8a09843d9974` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（rule 277、entry 268、variant-1 303）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（入口声明 268、实际调用 277、同方法后续返回 278）。
  拟议改动。从 `PaymentResource.completeTransaction` 调用 completeTransactionInternalWithoutPayment 的边界接入。在操作所属服务中用同一份已授权业务快照完成输入与交叉字段检查，再进入调用链。返回稳定的规则码和失败字段。
  - T1。通过 `PaymentResource.completeTransaction` 覆盖 `json`, `paymentId`, `paymentControlPluginNames`，执行以下用例。构造一个满足边界的输入及一个只违反目标规则的输入。 预期。有效输入继续原操作。违规输入得到对应规则码且没有产生部分更新。
  - T2。对同一个业务对象，先用 `PaymentResource.completeTransaction` 的 `json`, `paymentId`, `paymentControlPluginNames`，再用 `PaymentResource.completeTransactionByExternalKey` 的 `json`, `paymentControlPluginNames` 重跑上述用例。 预期。有效输入继续原操作。违规输入得到对应规则码且没有产生部分更新。

#### F028

**`PaymentResource.chargebackPayment`**

```mermaid
flowchart TD
    subgraph d ["设计题的现状与提议"]
    n1["已有行为 · POST 请求 → PaymentResource.chargebackPayment · PaymentResource.java 568"]
    n2["已有调用 · chargebackPaymentInternal() · PaymentResource.java 577"]
    n1 --> n2
    n3["静态目标 PaymentResource.chargebackPaymentInternal · PaymentResource.java 604"]
    n2 -.-> n3
    n4["直接返回调用结果 · PaymentResource.java 577"]
    n2 --> n4
    n5["已有变体 · PaymentResource.chargebackPaymentByExternalKey → chargebackPaymentInternal() · PaymentResource.java 601"]
    n5 -.->|"同一规则的变体"| n2
    n6["拟议改动 · 以关联标识记录业务审计"]
    n2 -.->|"设计推导"| n6
    n7["拟议验收 T1 · 成功操作可通过业务标识查到相关审计字段，失败操作没有成功记录。"]
    n6 --> n7
    n8["拟议验收 T2 · 成功操作可通过业务标识查到相关审计字段，失败操作没有成功记录。"]
    n6 --> n8
    end
```

- `repo.qa.e6609c2e6d34f73165d8` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（rule 577、entry 568、variant-1 601）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（入口声明 568、实际调用 577、静态目标声明 604、直接返回 577）。
  拟议改动。从 `PaymentResource.chargebackPayment` 调用 chargebackPaymentInternal 的边界接入。为变更生成关联标识，在业务变更提交处由已核验的实体写入最少必要审计字段。按原实体权限提供查询。
  - T1。通过 `PaymentResource.chargebackPayment` 覆盖 `json`, `paymentId`, `paymentControlPluginNames`，执行以下用例。提交一次成功操作并让另一次操作在提交前失败。 预期。成功操作可通过业务标识查到相关审计字段，失败操作没有成功记录。
  - T2。对同一个业务对象，先用 `PaymentResource.chargebackPayment` 的 `json`, `paymentId`, `paymentControlPluginNames`，再用 `PaymentResource.chargebackPaymentByExternalKey` 的 `json`, `paymentControlPluginNames` 重跑上述用例。 预期。成功操作可通过业务标识查到相关审计字段，失败操作没有成功记录。

#### F029

**`PaymentResource.voidPayment`**

```mermaid
flowchart TD
    subgraph d ["设计题的现状与提议"]
    n1["已有行为 · DELETE 请求 → PaymentResource.voidPayment · PaymentResource.java 487"]
    n2["已有调用 · voidPaymentInternal() · PaymentResource.java 496"]
    n1 --> n2
    n3["静态目标 PaymentResource.voidPaymentInternal · PaymentResource.java 522"]
    n2 -.-> n3
    n4["直接返回调用结果 · PaymentResource.java 496"]
    n2 --> n4
    n5["已有变体 · PaymentResource.voidPaymentByExternalKey → voidPaymentInternal() · PaymentResource.java 519"]
    n5 -.->|"同一规则的变体"| n2
    n6["拟议改动 · 先比对预期版本或状态"]
    n2 -.->|"设计推导"| n6
    n7["拟议验收 T1 · 第一个成功修改使另一个请求的前置条件过期，过期请求没有写入。"]
    n6 --> n7
    n8["拟议验收 T2 · 第一个成功修改使另一个请求的前置条件过期，过期请求没有写入。"]
    n6 --> n8
    end
```

- `repo.qa.b83eb07f5a637b2e3839` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（rule 496、entry 487、variant-1 519）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java`（入口声明 487、实际调用 496、静态目标声明 522、直接返回 496）。
  拟议改动。从 `PaymentResource.voidPayment` 调用 voidPaymentInternal 的边界接入。把预期状态作为显式前置条件，在拥有变更权限的服务事务中原子比较后再写入。冲突返回当前版本和稳定错误码。
  - T1。通过 `PaymentResource.voidPayment` 覆盖 `json`, `paymentId`, `paymentControlPluginNames`，执行以下用例。两个客户端读取同一状态后并发修改。 预期。第一个成功修改使另一个请求的前置条件过期，过期请求没有写入。
  - T2。对同一个业务对象，先用 `PaymentResource.voidPayment` 的 `json`, `paymentId`, `paymentControlPluginNames`，再用 `PaymentResource.voidPaymentByExternalKey` 的 `json`, `paymentControlPluginNames` 重跑上述用例。 预期。第一个成功修改使另一个请求的前置条件过期，过期请求没有写入。

#### F030

**`TransactionResource.getPayment`**

```mermaid
flowchart TD
    subgraph d ["设计题的现状与提议"]
    n1["已有行为 · GET 请求 → TransactionResource.getPaymentByTransactionExternalKey · TransactionResource.java 133"]
    n2["已有调用 · paymentApi.getPaymentByTransactionExternalKey() · TransactionResource.java 141"]
    n1 --> n2
    n3["证据边界 到调用点 · receiver_source_missing"]
    n2 -.-> n3
    n4["调用结果保存到 payment"]
    n2 --> n4
    n5["HTTP 200 OK · TransactionResource.java 144"]
    n4 -->|"后续到达该返回时"| n5
    n6["已有声明 · HTTP 404 · TransactionResource.java 131–132"]
    n1 -.->|"接口公开错误契约"| n6
    n7["拟议改动 · 成功命中时追加可选查询元数据"]
    n2 -.->|"设计推导"| n7
    n8["拟议验收 T1 · 默认响应保留原结构。启用后，命中时返回原数据及 FOUND。依赖失败的状态码和错误体沿用原响应。"]
    n7 --> n8
    n9["拟议验收 T2 · 沿用原未找到错误的状态码和错误体。"]
    n7 --> n9
    end
```

- `repo.qa.d9a8725adb69861c8e36` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java`（rule 141、entry 133、lookup-flow 141–144、lookup-error-contract 131–132）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TransactionResource.java`（入口声明 133、实际调用 141、同方法后续返回 144）。
  拟议改动。从 `TransactionResource.getPaymentByTransactionExternalKey` 调用 getPaymentByTransactionExternalKey 的边界接入。在成功响应组装处保留原响应数据，以 `payment` 的命中结果生成元数据。`includeLookupMeta=true` 时返回原数据和 `lookupMeta.matchState=FOUND`。缺省响应保持原表示，原有异常和错误状态照常返回。
  - T1。通过 `TransactionResource.getPaymentByTransactionExternalKey` 覆盖 `paymentTransactionExternalKey`, `withPluginInfo`, `withAttempts`，执行以下用例。分别在默认请求与 `includeLookupMeta=true` 下查询已有数据，再模拟依赖失败。 预期。默认响应保留原结构。启用后，命中时返回原数据及 `FOUND`。依赖失败的状态码和错误体沿用原响应。
  - T2。启用 `includeLookupMeta=true`，用一个不存在的标识执行查询。 预期。沿用原未找到错误的状态码和错误体。

### 账户与权限

#### F031

**`AccountResource.createPaymentMethod`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → AccountResource.createPaymentMethod · AccountResource.java 930"]
    n2["先执行 accountUserApi.getAccountById(data.getAccountId(), callContext)，将结果绑定到 account。 · AccountResource.java 947"]
    n1 --> n2
    n3{"(payAllUnpaidInvoices #38;#38; unpaidInvoices.size() #62; 0 #38;#38; !hasDefaultPaymentMethod) · AccountResource.java 952"}
    n2 --> n3
    n4["HTTP 400 BAD_REQUEST · AccountResource.java 953"]
    n3 -->|"成立"| n4
    n5["先执行 createControlPluginApiPaymentOptions(paymentControlPluginNames)，将结果绑定到 paymentOptions。 · AccountResource.java 956"]
    n3 -->|"不成立"| n5
    n6["paymentApi.addPaymentMethodWithPaymentControl() · AccountResource.java 957"]
    n5 --> n6
    n7["证据边界 到调用点 · receiver_source_missing"]
    n6 -.-> n7
    n8["调用结果保存到 paymentMethodId"]
    n6 --> n8
    n9["返回 uriBuilder.buildResponse(uriInfo, PaymentMethodResource.class, #34;getPaymentMet… · AccountResource.java 963"]
    n8 -->|"后续到达该返回时"| n9
    end
    subgraph d ["设计题的现状与提议"]
    n10["已有行为 · POST 请求 → AccountResource.createPaymentMethod · AccountResource.java 930"]
    n11["已有调用 · paymentApi.addPaymentMethodWithPaymentControl() · AccountResource.java 957"]
    n10 --> n11
    n12["证据边界 到调用点 · receiver_source_missing"]
    n11 -.-> n12
    n13["调用结果保存到 paymentMethodId"]
    n11 --> n13
    n14["返回 uriBuilder.buildResponse(uriInfo, PaymentMethodResource.class, #34;getPaymentMet… · AccountResource.java 963"]
    n13 -->|"后续到达该返回时"| n14
    n15["拟议改动 · 记录首次结果以处理重试"]
    n11 -.->|"设计推导"| n15
    n16["拟议验收 T1 · 并发重试只产生一次副作用，内容冲突被拒绝。"]
    n15 --> n16
    end
```

- `repo.qa.de12a15433fc51fd267d` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（rule 957、entry 930、context-1 947、context-2 952–954、context-3 956）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（入口声明 930、判断 952、提前结束 953、实际调用 957、同方法后续返回 963）。
- `repo.qa.50e25842cd55f74cd86d` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（rule 957、entry 930）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（入口声明 930、实际调用 957、同方法后续返回 963）。
  拟议改动。从 `AccountResource.createPaymentMethod` 调用 addPaymentMethodWithPaymentControl 的边界接入。规定业务去重键与租户作用域，在写入层用唯一记录绑定请求摘要和结果。同键同内容重放结果，内容冲突返回明确错误。
  - T1。通过 `AccountResource.createPaymentMethod` 覆盖 `account`, `externalKey`, `pluginName`, `isDefault`，执行以下用例。并发重试同一键，再以不同内容重用该键。 预期。并发重试只产生一次副作用，内容冲突被拒绝。

#### F032

**`AccountResource.deleteAccountTags`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["DELETE 请求 → AccountResource.deleteAccountTags · AccountResource.java 1448"]
    n2["先执行 context.createCallContextWithAccountId(accountId, createdBy, reason, comment, request)… · AccountResource.java 1454"]
    n1 --> n2
    n3["super.deleteTags() · AccountResource.java 1472"]
    n2 --> n3
    n4["静态目标 JaxRsResourceBase.deleteTags · JaxRsResourceBase.java 238"]
    n3 -.-> n4
    n5["已引用的下游语句 tagUserApi.removeTags() · JaxRsResourceBase.java 241"]
    n4 -.-> n5
    n6["直接返回调用结果 · AccountResource.java 1472"]
    n3 --> n6
    end
    subgraph d ["设计题的现状与提议"]
    n7["已有行为 · DELETE 请求 → AccountResource.deleteAccountTags · AccountResource.java 1448"]
    n8["已有调用 · super.deleteTags() · AccountResource.java 1472"]
    n7 --> n8
    n9["静态目标 JaxRsResourceBase.deleteTags · JaxRsResourceBase.java 238"]
    n8 -.-> n9
    n10["直接返回调用结果 · AccountResource.java 1472"]
    n8 --> n10
    n11["拟议改动 · 先比对预期版本或状态"]
    n8 -.->|"设计推导"| n11
    n12["拟议验收 T1 · 第一个成功修改使另一个请求的前置条件过期，过期请求没有写入。"]
    n11 --> n12
    end
```

- `repo.qa.46316ede56e99c5a8520` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（rule 1472、entry 1448、context-1 1454、context-2 1465–1469、object-scope-1 1571–1574）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 238、downstream 241）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（入口声明 1448、实际调用 1472、直接返回 1472）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（静态目标声明 238）。
- `repo.qa.9ce27845206afd1c2533` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（rule 1472、entry 1448、object-scope-1 1571–1574）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 238、downstream 241）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（入口声明 1448、实际调用 1472、直接返回 1472）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（静态目标声明 238）。
  拟议改动。从 `AccountResource.deleteAccountTags` 调用 deleteTags 的边界接入。把预期状态作为显式前置条件，在拥有变更权限的服务事务中原子比较后再写入。冲突返回当前版本和稳定错误码。
  - T1。通过 `AccountResource.deleteAccountTags` 覆盖 `accountId`, `tagList`，执行以下用例。两个客户端读取同一状态后并发修改。 预期。第一个成功修改使另一个请求的前置条件过期，过期请求没有写入。

#### F033

**`AccountResource.transferChildCreditToParent`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["PUT 请求 → AccountResource.transferChildCreditToParent · AccountResource.java 1614"]
    n2["先执行 context.createCallContextWithAccountId(childAccountId, createdBy, reason, comment, req… · AccountResource.java 1621"]
    n1 --> n2
    n3["invoiceApi.transferChildCreditToParent() · AccountResource.java 1623"]
    n2 --> n3
    n4["静态目标 DefaultInvoiceUserApi.transferChildCreditToParent · DefaultInvoiceUserApi.java 712"]
    n3 -.-> n4
    n5["HTTP 204 NO_CONTENT · AccountResource.java 1624"]
    n3 -->|"后续到达该返回时"| n5
    end
    subgraph d ["设计题的现状与提议"]
    n6["已有行为 · PUT 请求 → AccountResource.transferChildCreditToParent · AccountResource.java 1614"]
    n7["已有调用 · invoiceApi.transferChildCreditToParent() · AccountResource.java 1623"]
    n6 --> n7
    n8["静态目标 DefaultInvoiceUserApi.transferChildCreditToParent · DefaultInvoiceUserApi.java 712"]
    n7 -.-> n8
    n9["HTTP 204 NO_CONTENT · AccountResource.java 1624"]
    n7 -->|"后续到达该返回时"| n9
    n10["拟议改动 · 以关联标识记录业务审计"]
    n7 -.->|"设计推导"| n10
    n11["拟议验收 T1 · 成功操作可通过业务标识查到相关审计字段，失败操作没有成功记录。"]
    n10 --> n11
    end
```

- `repo.qa.350f564639a6369d21a3` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（rule 1623、entry 1614、context-1 1621）。`invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（call-target 712）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（入口声明 1614、实际调用 1623、同方法后续返回 1624）。`invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（静态目标声明 712）。
- `repo.qa.5ac9f1b032f3ef3cf980` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（rule 1623、entry 1614）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（入口声明 1614、实际调用 1623、同方法后续返回 1624）。`invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（静态目标声明 712）。
  拟议改动。从 `AccountResource.transferChildCreditToParent` 调用 transferChildCreditToParent 的边界接入。为变更生成关联标识，在业务变更提交处由已核验的实体写入最少必要审计字段。按原实体权限提供查询。
  - T1。通过 `AccountResource.transferChildCreditToParent` 覆盖 `childAccountId`，执行以下用例。提交一次成功操作并让另一次操作在提交前失败。 预期。成功操作可通过业务标识查到相关审计字段，失败操作没有成功记录。

#### F034

**`AccountResource.setDefaultPaymentMethod`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["PUT 请求 → AccountResource.setDefaultPaymentMethod · AccountResource.java 1031"]
    n2["先执行 extractPluginProperties(pluginPropertiesString)，将结果绑定到 pluginProperties。 · AccountResource.java 1039"]
    n1 --> n2
    n3["先执行 context.createCallContextWithAccountId(accountId, createdBy, reason, comment, request)… · AccountResource.java 1040"]
    n2 --> n3
    n4["先执行 accountUserApi.getAccountById(accountId, callContext)，将结果绑定到 account。 · AccountResource.java 1042"]
    n3 --> n4
    n5["paymentApi.setDefaultPaymentMethod() · AccountResource.java 1043"]
    n4 --> n5
    n6["证据边界 到调用点 · receiver_source_missing"]
    n5 -.-> n6
    n7["HTTP 204 NO_CONTENT · AccountResource.java 1051"]
    n5 -->|"后续到达该返回时"| n7
    end
```

- `repo.qa.418a7f1393f6451852a7` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（rule 1043、entry 1031、context-1 1039、context-2 1040、context-3 1042）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（入口声明 1031、实际调用 1043、同方法后续返回 1051）。

#### F035

**`AccountResource.createAccount`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → AccountResource.createAccount · AccountResource.java 406"]
    n2["先执行 json.toAccount(null)，将结果绑定到 data。 · AccountResource.java 414"]
    n1 --> n2
    n3["accountUserApi.createAccount() · AccountResource.java 415"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 account"]
    n3 --> n5
    n6["返回 uriBuilder.buildResponse(uriInfo, AccountResource.class, #34;getAccount#34;, accoun… · AccountResource.java 416"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.515db28ed2c45871bc21` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（rule 415、entry 406、context-1 414）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（入口声明 406、实际调用 415、同方法后续返回 416）。

#### F036

**`AccountResource.processPayment`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → AccountResource.processPaymentByExternalKey · AccountResource.java 1095"]
    n2["先执行 context.createCallContextNoAccountId(createdBy, reason, comment, request)，将结果绑定到 callC… · AccountResource.java 1105"]
    n1 --> n2
    n3["先执行 accountUserApi.getAccountByKey(externalKey, callContext)，将结果绑定到 account。 · AccountResource.java 1106"]
    n2 --> n3
    n4["processPayment() · AccountResource.java 1108"]
    n3 --> n4
    n5["静态目标 AccountResource.processPayment · AccountResource.java 1141"]
    n4 -.-> n5
    n6["直接返回调用结果 · AccountResource.java 1108"]
    n4 --> n6
    end
    subgraph d ["设计题的现状与提议"]
    n7["已有行为 · POST 请求 → AccountResource.processPaymentByExternalKey · AccountResource.java 1095"]
    n8["已有调用 · processPayment() · AccountResource.java 1108"]
    n7 --> n8
    n9["静态目标 AccountResource.processPayment · AccountResource.java 1141"]
    n8 -.-> n9
    n10["直接返回调用结果 · AccountResource.java 1108"]
    n8 --> n10
    n11["已有变体 · AccountResource.processPayment → processPayment() · AccountResource.java 1138"]
    n11 -.->|"同一规则的变体"| n8
    n12["拟议改动 · 记录首次结果以处理重试"]
    n8 -.->|"设计推导"| n12
    n13["拟议验收 T1 · 并发重试只产生一次副作用，内容冲突被拒绝。"]
    n12 --> n13
    n14["拟议验收 T2 · 并发重试只产生一次副作用，内容冲突被拒绝。"]
    n12 --> n14
    end
```

- `repo.qa.569f7ed852be5b39de37` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（rule 1108、entry 1095、call-target 1141、context-1 1105、context-2 1106）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（入口声明 1095、实际调用 1108、静态目标声明 1141、直接返回 1108）。
- `repo.qa.e635b16993db6417eb0a` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（rule 1108、entry 1095、variant-1 1138）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（入口声明 1095、实际调用 1108、静态目标声明 1141、直接返回 1108）。
  拟议改动。从 `AccountResource.processPaymentByExternalKey` 调用 processPayment 的边界接入。规定业务去重键与租户作用域，在写入层用唯一记录绑定请求摘要和结果。同键同内容重放结果，内容冲突返回明确错误。
  - T1。通过 `AccountResource.processPaymentByExternalKey` 覆盖 `json`, `account`, `paymentMethodId`, `paymentControlPluginNames`，执行以下用例。并发重试同一键，再以不同内容重用该键。 预期。并发重试只产生一次副作用，内容冲突被拒绝。
  - T2。对同一个业务对象，先用 `AccountResource.processPaymentByExternalKey` 的 `json`, `account`, `paymentMethodId`, `paymentControlPluginNames`，再用 `AccountResource.processPayment` 的 `json`, `account`, `inputPaymentMethodId`, `paymentControlPluginNames` 重跑上述用例。 预期。并发重试只产生一次副作用，内容冲突被拒绝。

#### F037

**`AccountResource.getBlockingStateAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → AccountResource.getBlockingStateAuditLogsWithHistory · AccountResource.java 1262"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · AccountResource.java 1264"]
    n1 --> n2
    n3["subscriptionApi.getBlockingStateAuditLogsWithHistoryForId() · AccountResource.java 1265"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · AccountResource.java 1266"]
    n5 -->|"后续到达该返回时"| n6
    end
    subgraph d ["设计题的现状与提议"]
    n7["已有行为 · GET 请求 → AccountResource.getBlockingStateAuditLogsWithHistory · AccountResource.java 1262"]
    n8["已有调用 · subscriptionApi.getBlockingStateAuditLogsWithHistoryForId() · AccountResource.java 1265"]
    n7 --> n8
    n9["证据边界 到调用点 · receiver_source_missing"]
    n8 -.-> n9
    n10["调用结果保存到 auditLogWithHistory"]
    n8 --> n10
    n11["HTTP 200 OK · AccountResource.java 1266"]
    n10 -->|"后续到达该返回时"| n11
    n12["拟议改动 · 增加稳定的历史读取顺序与续查位置"]
    n8 -.->|"设计推导"| n12
    n13["拟议验收 T1 · 同时间事件按稳定次序可查，已建立快照的续查保持原上界。"]
    n12 --> n13
    end
```

- `repo.qa.faf7e79f921bdbc163e7` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（rule 1265、entry 1262、context-1 1264）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（入口声明 1262、实际调用 1265、同方法后续返回 1266）。
- `repo.qa.553f34a6749ce69dab42` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（rule 1265、entry 1262）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（入口声明 1262、实际调用 1265、同方法后续返回 1266）。
  拟议改动。从 `AccountResource.getBlockingStateAuditLogsWithHistory` 调用 getBlockingStateAuditLogsWithHistoryForId 的边界接入。查询审计历史时在数据访问层以事件序号和记录标识固定快照顺序，并为响应生成续查位置。
  - T1。通过 `AccountResource.getBlockingStateAuditLogsWithHistory` 覆盖 `blockingId`，执行以下用例。准备两条同时间的不同事件，读第一页后补录一条事件。 预期。同时间事件按稳定次序可查，已建立快照的续查保持原上界。

#### F038

**`AccountResource.getAccountEmailAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → AccountResource.getAccountEmailAuditLogsWithHistory · AccountResource.java 1563"]
    n2["先执行 context.createTenantContextWithAccountId(accountId, request)，将结果绑定到 tenantContext。 · AccountResource.java 1566"]
    n1 --> n2
    n3["accountUserApi.getEmailAuditLogsWithHistoryForId() · AccountResource.java 1567"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · AccountResource.java 1568"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.993c55fe6ef89e6993ab` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（rule 1567、entry 1563、context-1 1566）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（入口声明 1563、实际调用 1567、同方法后续返回 1568）。

#### F039

**`AccountResource.getAccountAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → AccountResource.getAccountAuditLogsWithHistory · AccountResource.java 1652"]
    n2["先执行 context.createTenantContextWithAccountId(accountId, request)，将结果绑定到 tenantContext。 · AccountResource.java 1654"]
    n1 --> n2
    n3["accountUserApi.getAuditLogsWithHistoryForId() · AccountResource.java 1655"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · AccountResource.java 1656"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.cf4f0bef68fda6f2e72d` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（rule 1655、entry 1652、context-1 1654）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（入口声明 1652、实际调用 1655、同方法后续返回 1656）。

#### F040

**`AccountResource.getPaymentMethodsForAccount`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → AccountResource.getPaymentMethodsForAccount · AccountResource.java 974"]
    n2["先执行 extractPluginProperties(pluginPropertiesString)，将结果绑定到 pluginProperties。 · AccountResource.java 980"]
    n1 --> n2
    n3["先执行 context.createTenantContextWithAccountId(accountId, request)，将结果绑定到 tenantContext。 · AccountResource.java 981"]
    n2 --> n3
    n4["先执行 accountUserApi.getAccountById(accountId, tenantContext)，将结果绑定到 account。 · AccountResource.java 983"]
    n3 --> n4
    n5["paymentApi.getAccountPaymentMethods() · AccountResource.java 984"]
    n4 --> n5
    n6["证据边界 到调用点 · receiver_source_missing"]
    n5 -.-> n6
    n7["调用结果保存到 methods"]
    n5 --> n7
    n8["HTTP 200 OK · AccountResource.java 990"]
    n7 -->|"后续到达该返回时"| n8
    end
    subgraph d ["设计题的现状与提议"]
    n9["已有行为 · GET 请求 → AccountResource.getPaymentMethodsForAccount · AccountResource.java 974"]
    n10["已有调用 · paymentApi.getAccountPaymentMethods() · AccountResource.java 984"]
    n9 --> n10
    n11["证据边界 到调用点 · receiver_source_missing"]
    n10 -.-> n11
    n12["调用结果保存到 methods"]
    n10 --> n12
    n13["HTTP 200 OK · AccountResource.java 990"]
    n12 -->|"后续到达该返回时"| n13
    n14["已有声明 · HTTP 404 · AccountResource.java 971–973"]
    n9 -.->|"接口公开错误契约"| n14
    n15["拟议改动 · 成功命中时追加可选查询元数据"]
    n10 -.->|"设计推导"| n15
    n16["拟议验收 T1 · 默认响应保留原结构。启用后，命中时返回原数据及 FOUND。依赖失败的状态码和错误体沿用原响应。"]
    n15 --> n16
    n17["拟议验收 T2 · 沿用原未找到错误的状态码和错误体。"]
    n15 --> n17
    end
```

- `repo.qa.99e1d899709910adfc66` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（rule 984、entry 974、context-1 980、context-2 981、context-3 983）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（入口声明 974、实际调用 984、同方法后续返回 990）。
- `repo.qa.eaae34227d0abc8cc653` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（rule 984、entry 974、lookup-flow 984–990、lookup-error-contract 971–973）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（入口声明 974、实际调用 984、同方法后续返回 990）。
  拟议改动。从 `AccountResource.getPaymentMethodsForAccount` 调用 getAccountPaymentMethods 的边界接入。在成功响应组装处保留原响应数据，以 `methods` 的命中结果生成元数据。`includeLookupMeta=true` 时返回原数据和 `lookupMeta.matchState=FOUND`。缺省响应保持原表示，原有异常和错误状态照常返回。
  - T1。通过 `AccountResource.getPaymentMethodsForAccount` 覆盖 `id`, `includedDeleted`, `withPluginInfo`，执行以下用例。分别在默认请求与 `includeLookupMeta=true` 下查询已有数据，再模拟依赖失败。 预期。默认响应保留原结构。启用后，命中时返回原数据及 `FOUND`。依赖失败的状态码和错误体沿用原响应。
  - T2。启用 `includeLookupMeta=true`，用一个不存在的标识执行查询。 预期。沿用原未找到错误的状态码和错误体。

#### F041

**`AccountResource.getAccountAuditLogs`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → AccountResource.getAccountAuditLogs · AccountResource.java 1638"]
    n2["先执行 context.createTenantContextWithAccountId(accountId, request)，将结果绑定到 tenantContext。 · AccountResource.java 1640"]
    n1 --> n2
    n3["auditUserApi.getAccountAuditLogs() · AccountResource.java 1641"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 accountAuditLogs"]
    n3 --> n5
    n6["HTTP 200 OK · AccountResource.java 1642"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.38e40b9a810de37b22e0` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（rule 1641、entry 1638、context-1 1640）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（入口声明 1638、实际调用 1641、同方法后续返回 1642）。

#### F042

**`AccountResource.getPaymentsForAccount`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → AccountResource.getPaymentsForAccount · AccountResource.java 1064"]
    n2["先执行 extractPluginProperties(pluginPropertiesString)，将结果绑定到 pluginProperties。 · AccountResource.java 1070"]
    n1 --> n2
    n3["先执行 context.createTenantContextWithAccountId(accountId, request)，将结果绑定到 tenantContext。 · AccountResource.java 1071"]
    n2 --> n3
    n4["paymentApi.getAccountPayments() · AccountResource.java 1072"]
    n3 --> n4
    n5["证据边界 到调用点 · receiver_source_missing"]
    n4 -.-> n5
    n6["调用结果保存到 payments"]
    n4 --> n6
    n7["HTTP 200 OK · AccountResource.java 1078"]
    n6 -->|"后续到达该返回时"| n7
    end
```

- `repo.qa.3ce16974e8525c013b88` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（rule 1072、entry 1064、context-1 1070、context-2 1071）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（入口声明 1064、实际调用 1072、同方法后续返回 1078）。

#### F043

**`AccountResource.getBlockingStates`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → AccountResource.getBlockingStates · AccountResource.java 1238"]
    n2["先执行 this.context.createTenantContextWithAccountId(accountId, request)，将结果绑定到 tenantContext。 · AccountResource.java 1244"]
    n1 --> n2
    n3["subscriptionApi.getBlockingStates() · AccountResource.java 1245"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 blockingStates"]
    n3 --> n5
    n6["HTTP 200 OK · AccountResource.java 1252"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.ac0ccc5664ea82c85fb1` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（rule 1245、entry 1238、context-1 1244）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（入口声明 1238、实际调用 1245、同方法后续返回 1252）。

#### F044

**`AccountResource.addAccountBlockingState`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → AccountResource.addAccountBlockingState · AccountResource.java 1278"]
    n2["addBlockingState() · AccountResource.java 1287"]
    n1 --> n2
    n3["证据边界 到调用点 · argument_or_parameter_type_unknown"]
    n2 -.-> n3
    n4["直接返回调用结果 · AccountResource.java 1287"]
    n2 --> n4
    end
```

- `repo.qa.c8f765accd951d6dfae1` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（rule 1287、entry 1278）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（入口声明 1278、实际调用 1287、直接返回 1287）。

#### F045

**`AccountResource.getAccount`**

```mermaid
flowchart TD
    subgraph d ["设计题的现状与提议"]
    n1["已有行为 · GET 请求 → AccountResource.getAccount · AccountResource.java 206"]
    n2["已有调用 · accountUserApi.getAccountById() · AccountResource.java 212"]
    n1 --> n2
    n3["证据边界 到调用点 · receiver_source_missing"]
    n2 -.-> n3
    n4["调用结果保存到 account"]
    n2 --> n4
    n5["HTTP 200 OK · AccountResource.java 215"]
    n4 -->|"后续到达该返回时"| n5
    n6["已有声明 · HTTP 404 · AccountResource.java 203–205"]
    n1 -.->|"接口公开错误契约"| n6
    n7["已有变体 · AccountResource.getAccountByKey → getAccountByKey() · AccountResource.java 379–382"]
    n7 -.->|"同一规则的变体"| n2
    n8["拟议改动 · 成功命中时追加可选查询元数据"]
    n2 -.->|"设计推导"| n8
    n9["拟议验收 T1 · 默认响应保留原结构。启用后，命中时返回原数据及 FOUND。依赖失败的状态码和错误体沿用原响应。"]
    n8 --> n9
    n10["拟议验收 T2 · 沿用原未找到错误的状态码和错误体。"]
    n8 --> n10
    n11["拟议验收 T3 · 默认响应保留原结构。启用后，命中时返回原数据及 FOUND。依赖失败的状态码和错误体沿用原响应。"]
    n8 --> n11
    n12["拟议验收 T4 · 沿用原未找到错误的状态码和错误体。"]
    n8 --> n12
    end
```

- `repo.qa.3c072531438af21309df` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（rule 212、entry 206、lookup-flow 212–215、lookup-error-contract 203–205、variant-1 379–382）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（入口声明 206、实际调用 212、同方法后续返回 215）。
  拟议改动。从 `AccountResource.getAccount` 调用 getAccountById 的边界接入。在成功响应组装处保留原响应数据，以 `account` 的命中结果生成元数据。`includeLookupMeta=true` 时返回原数据和 `lookupMeta.matchState=FOUND`。缺省响应保持原表示，原有异常和错误状态照常返回。
  - T1。通过 `AccountResource.getAccount` 覆盖 `accountId`，执行以下用例。分别在默认请求与 `includeLookupMeta=true` 下查询已有数据，再模拟依赖失败。 预期。默认响应保留原结构。启用后，命中时返回原数据及 `FOUND`。依赖失败的状态码和错误体沿用原响应。
  - T2。启用 `includeLookupMeta=true`，用一个不存在的标识执行查询。 预期。沿用原未找到错误的状态码和错误体。
  - T3。对同一个业务对象，先用 `AccountResource.getAccount` 的 `accountId`，再用 `AccountResource.getAccountByKey` 的 `externalKey` 重跑上述用例。 预期。默认响应保留原结构。启用后，命中时返回原数据及 `FOUND`。依赖失败的状态码和错误体沿用原响应。
  - T4。`AccountResource.getAccountByKey` · 启用 `includeLookupMeta=true`，用一个不存在的标识执行查询。 预期。沿用原未找到错误的状态码和错误体。

#### F046

**`AccountResource.refreshPaymentMethods`**

```mermaid
flowchart TD
    subgraph d ["设计题的现状与提议"]
    n1["已有行为 · PUT 请求 → AccountResource.refreshPaymentMethods · AccountResource.java 1001"]
    n2["已有调用 · paymentApi.refreshPaymentMethods() · AccountResource.java 1014"]
    n1 --> n2
    n3["证据边界 到调用点 · receiver_source_missing"]
    n2 -.-> n3
    n4["HTTP 204 NO_CONTENT · AccountResource.java 1019"]
    n2 -->|"后续到达该返回时"| n4
    n5["拟议改动 · 派发前校验参数组合"]
    n2 -.->|"设计推导"| n5
    n6["拟议验收 T1 · 有效输入继续原操作。违规输入得到对应规则码且没有产生部分更新。"]
    n5 --> n6
    end
```

- `repo.qa.ff958c9a66b8b3138fb2` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（rule 1013–1014、entry 1001）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（入口声明 1001、实际调用 1014、同方法后续返回 1019）。
  拟议改动。从 `AccountResource.refreshPaymentMethods` 调用 refreshPaymentMethods 的边界接入。在操作所属服务中用同一份已授权业务快照完成输入与交叉字段检查，再进入调用链。返回稳定的规则码和失败字段。
  - T1。通过 `AccountResource.refreshPaymentMethods` 覆盖 `account`, `pluginName`，执行以下用例。构造一个满足边界的输入及一个只违反目标规则的输入。 预期。有效输入继续原操作。违规输入得到对应规则码且没有产生部分更新。

#### F047

**`AccountResource.addEmail`**

```mermaid
flowchart TD
    subgraph d ["设计题的现状与提议"]
    n1["已有行为 · POST 请求 → AccountResource.addEmail · AccountResource.java 1506"]
    n2{"已有判断 · (existingEmail == null) · AccountResource.java 1525–1527"}
    n1 --> n2
    n3["已有操作 · accountUserApi.addEmail(accountId, json.toAccountEmail(UUIDs.randomUUID()), callContext); · AccountResource.java 1525–1527"]
    n2 -->|"成立"| n3
    n4["拟议改动 · 按租户与目标记录幂等键"]
    n2 -.->|"设计推导"| n4
    n5["拟议验收 T1 · 业务最多写入一次，重试得到相同结果。"]
    n4 --> n5
    n6["拟议验收 T2 · 同租户同目标下返回 409，另一租户独立处理。"]
    n4 --> n6
    end
```

- `repo.qa.fbd572e52700f2c0acb0` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（rule 1525–1527、entry-context 1506–1527）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（入口声明 1506、原有规则分支 1525–1527、原分支 1525–1527）。
  拟议改动。在现有检查通过后，由写入服务在同一事务内按租户、目标和幂等键原子占位并记录请求摘要及结果。相同摘要重放结果，摘要冲突返回 409。
  - T1。并发提交两次同键同内容的请求，并在超时后重试。 预期。业务最多写入一次，重试得到相同结果。
  - T2。用同一键提交不同内容，再在不同租户使用同一键。 预期。同租户同目标下返回 409，另一租户独立处理。

#### F048

**`AccountResource.getInvoicesForAccount`**

```mermaid
flowchart TD
    subgraph d ["设计题的现状与提议"]
    n1["已有行为 · GET 请求 → AccountResource.getInvoicesForAccountPaginated · AccountResource.java 750"]
    n2["已有调用 · invoiceApi.getInvoicesByAccount() · AccountResource.java 759"]
    n1 --> n2
    n3["静态目标 DefaultInvoiceUserApi.getInvoicesByAccount · DefaultInvoiceUserApi.java 168"]
    n2 -.-> n3
    n4["调用结果保存到 invoices"]
    n2 --> n4
    n5["返回 buildStreamingPaginationResponse(invoices, invoice -#62; { final AccountAuditLog… · AccountResource.java 775–783"]
    n4 -->|"后续到达该返回时"| n5
    n6["拟议改动 · 增加兼容的分页与继续读取机制"]
    n2 -.->|"设计推导"| n6
    n7["拟议验收 T1 · 后续页维持既定边界，范围不匹配的游标被拒绝。"]
    n6 --> n7
    end
```

- `repo.qa.679868ebc1199cd1d922` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（rule 759、entry 750）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java`（入口声明 750、实际调用 759、同方法后续返回 775–783）。`invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（静态目标声明 168）。
  拟议改动。从 `AccountResource.getInvoicesForAccountPaginated` 调用 getInvoicesByAccount 的边界接入。游标签入作用域、查询指纹和快照边界，在数据访问层用唯一键补齐排序。校验游标后继续已有查询。
  - T1。通过 `AccountResource.getInvoicesForAccountPaginated` 覆盖 `accountId`, `offset`, `limit`，执行以下用例。第一页后插入同一范围的新记录，再使用改过范围的游标。 预期。后续页维持既定边界，范围不匹配的游标被拒绝。

### 订阅与服务包

#### F049

**`SubscriptionResource.createSubscriptionWithAddOns`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → SubscriptionResource.createSubscriptionWithAddOns · SubscriptionResource.java 255"]
    n2["先执行 List.of(new BulkSubscriptionsBundleJson(entitlements))，将结果绑定到 entitlementsWithAddOns。 · SubscriptionResource.java 269"]
    n1 --> n2
    n3["createSubscriptionsWithAddOnsInternal() · SubscriptionResource.java 270"]
    n2 --> n3
    n4["证据边界 到调用点 · argument_or_parameter_type_unknown"]
    n3 -.-> n4
    n5["直接返回调用结果 · SubscriptionResource.java 270"]
    n3 --> n5
    end
    subgraph d ["设计题的现状与提议"]
    n6["已有行为 · POST 请求 → SubscriptionResource.createSubscriptionWithAddOns · SubscriptionResource.java 255"]
    n7["已有调用 · createSubscriptionsWithAddOnsInternal() · SubscriptionResource.java 270"]
    n6 --> n7
    n8["证据边界 到调用点 · argument_or_parameter_type_unknown"]
    n7 -.-> n8
    n9["直接返回调用结果 · SubscriptionResource.java 270"]
    n7 --> n9
    n10["拟议改动 · 记录首次结果以处理重试"]
    n7 -.->|"设计推导"| n10
    n11["拟议验收 T1 · 并发重试只产生一次副作用，内容冲突被拒绝。"]
    n10 --> n11
    end
```

- `repo.qa.eace141f46a534d6cfbf` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java`（rule 270、entry 255、context-1 269）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java`（入口声明 255、实际调用 270、直接返回 270）。
- `repo.qa.356938b8cce294bc82a8` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java`（rule 270、entry 255）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java`（入口声明 255、实际调用 270、直接返回 270）。
  拟议改动。从 `SubscriptionResource.createSubscriptionWithAddOns` 调用 createSubscriptionsWithAddOnsInternal 的边界接入。规定业务去重键与租户作用域，在写入层用唯一记录绑定请求摘要和结果。同键同内容重放结果，内容冲突返回明确错误。
  - T1。通过 `SubscriptionResource.createSubscriptionWithAddOns` 覆盖 `entitlementsWithAddOns`, `entitlementDate`, `billingDate`, `isMigrated`，执行以下用例。并发重试同一键，再以不同内容重用该键。 预期。并发重试只产生一次副作用，内容冲突被拒绝。

#### F050

**`BundleResource.addBundleBlockingState`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → BundleResource.addBundleBlockingState · BundleResource.java 313"]
    n2["先执行 subscriptionApi.getSubscriptionBundle(id, tenantContext)，将结果绑定到 bundle。 · BundleResource.java 323"]
    n1 --> n2
    n3["addBlockingState() · BundleResource.java 324"]
    n2 --> n3
    n4["证据边界 到调用点 · argument_or_parameter_type_unknown"]
    n3 -.-> n4
    n5["直接返回调用结果 · BundleResource.java 324"]
    n3 --> n5
    end
    subgraph d ["设计题的现状与提议"]
    n6["已有行为 · POST 请求 → BundleResource.addBundleBlockingState · BundleResource.java 313"]
    n7["已有调用 · addBlockingState() · BundleResource.java 324"]
    n6 --> n7
    n8["证据边界 到调用点 · argument_or_parameter_type_unknown"]
    n7 -.-> n8
    n9["直接返回调用结果 · BundleResource.java 324"]
    n7 --> n9
    n10["拟议改动 · 记录首次结果以处理重试"]
    n7 -.->|"设计推导"| n10
    n11["拟议验收 T1 · 并发重试只产生一次副作用，内容冲突被拒绝。"]
    n10 --> n11
    end
```

- `repo.qa.de71401386eb2a4401c8` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（rule 324、entry 313、context-1 323）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（入口声明 313、实际调用 324、直接返回 324）。
- `repo.qa.2f86c80ce232d9f3eca1` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（rule 324、entry 313）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（入口声明 313、实际调用 324、直接返回 324）。
  拟议改动。从 `BundleResource.addBundleBlockingState` 调用 addBlockingState 的边界接入。规定业务去重键与租户作用域，在写入层用唯一记录绑定请求摘要和结果。同键同内容重放结果，内容冲突返回明确错误。
  - T1。通过 `BundleResource.addBundleBlockingState` 覆盖 `json`, `accountId`, `id`, `requestedDate`，执行以下用例。并发重试同一键，再以不同内容重用该键。 预期。并发重试只产生一次副作用，内容冲突被拒绝。

#### F051

**`SubscriptionResource.undoChangeSubscriptionPlan`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["PUT 请求 → SubscriptionResource.undoChangeSubscriptionPlan · SubscriptionResource.java 481"]
    n2["先执行 extractPluginProperties(pluginPropertiesString)，将结果绑定到 pluginProperties。 · SubscriptionResource.java 487"]
    n1 --> n2
    n3["先执行 entitlementApi.getEntitlementForId(subscriptionId, false, context.createCallContextNoA… · SubscriptionResource.java 488"]
    n2 --> n3
    n4["current.undoChangePlan() · SubscriptionResource.java 489"]
    n3 --> n4
    n5["证据边界 到调用点 · receiver_source_missing"]
    n4 -.-> n5
    n6["HTTP 204 NO_CONTENT · SubscriptionResource.java 490"]
    n4 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.5ff613bda99bd1b926e8` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java`（rule 489、entry 481、context-1 487、context-2 488）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java`（入口声明 481、实际调用 489、同方法后续返回 490）。

#### F052

**`BundleResource.pauseBundle`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["PUT 请求 → BundleResource.pauseBundle · BundleResource.java 268"]
    n2["先执行 extractPluginProperties(pluginPropertiesString)，将结果绑定到 pluginProperties。 · BundleResource.java 275"]
    n1 --> n2
    n3["先执行 context.createCallContextNoAccountId(createdBy, reason, comment, request)，将结果绑定到 callC… · BundleResource.java 276"]
    n2 --> n3
    n4["先执行 toLocalDate(requestedDate)，将结果绑定到 inputLocalDate。 · BundleResource.java 277"]
    n3 --> n4
    n5["entitlementApi.pause() · BundleResource.java 278"]
    n4 --> n5
    n6["静态目标 DefaultEntitlementApi.pause · DefaultEntitlementApi.java 251"]
    n5 -.-> n6
    n7["HTTP 204 NO_CONTENT · BundleResource.java 279"]
    n5 -->|"后续到达该返回时"| n7
    end
```

- `repo.qa.88083210814819ebb88b` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（rule 278、entry 268、context-1 275、context-2 276、context-3 277）。`entitlement/src/main/java/org/killbill/billing/entitlement/api/DefaultEntitlementApi.java`（call-target 251）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（入口声明 268、实际调用 278、同方法后续返回 279）。`entitlement/src/main/java/org/killbill/billing/entitlement/api/DefaultEntitlementApi.java`（静态目标声明 251）。

#### F053

**`SubscriptionResource.addSubscriptionBlockingState`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → SubscriptionResource.addSubscriptionBlockingState · SubscriptionResource.java 578"]
    n2["先执行 entitlementApi.getEntitlementForId(id, false, tenantContext)，将结果绑定到 entitlement。 · SubscriptionResource.java 588"]
    n1 --> n2
    n3["addBlockingState() · SubscriptionResource.java 589"]
    n2 --> n3
    n4["证据边界 到调用点 · argument_or_parameter_type_unknown"]
    n3 -.-> n4
    n5["直接返回调用结果 · SubscriptionResource.java 589"]
    n3 --> n5
    end
```

- `repo.qa.515e6f0aff5737ad312a` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java`（rule 589、entry 578、context-1 588）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java`（入口声明 578、实际调用 589、直接返回 589）。

#### F054

**`BundleResource.resumeBundle`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["PUT 请求 → BundleResource.resumeBundle · BundleResource.java 291"]
    n2["先执行 extractPluginProperties(pluginPropertiesString)，将结果绑定到 pluginProperties。 · BundleResource.java 298"]
    n1 --> n2
    n3["先执行 context.createCallContextNoAccountId(createdBy, reason, comment, request)，将结果绑定到 callC… · BundleResource.java 299"]
    n2 --> n3
    n4["先执行 toLocalDate(requestedDate)，将结果绑定到 inputLocalDate。 · BundleResource.java 300"]
    n3 --> n4
    n5["entitlementApi.resume() · BundleResource.java 301"]
    n4 --> n5
    n6["静态目标 DefaultEntitlementApi.resume · DefaultEntitlementApi.java 260"]
    n5 -.-> n6
    n7["HTTP 204 NO_CONTENT · BundleResource.java 302"]
    n5 -->|"后续到达该返回时"| n7
    end
    subgraph d ["设计题的现状与提议"]
    n8["已有行为 · PUT 请求 → BundleResource.resumeBundle · BundleResource.java 291"]
    n9["已有调用 · entitlementApi.resume() · BundleResource.java 301"]
    n8 --> n9
    n10["静态目标 DefaultEntitlementApi.resume · DefaultEntitlementApi.java 260"]
    n9 -.-> n10
    n11["HTTP 204 NO_CONTENT · BundleResource.java 302"]
    n9 -->|"后续到达该返回时"| n11
    n12["拟议改动 · 引入显式执行时间与排程状态"]
    n9 -.->|"设计推导"| n12
    n13["拟议验收 T1 · 只发生一次有效状态转换，返回状态与实际执行或取消一致。"]
    n12 --> n13
    end
```

- `repo.qa.db8e986130d707680bae` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（rule 301、entry 291、context-1 298、context-2 299、context-3 300）。`entitlement/src/main/java/org/killbill/billing/entitlement/api/DefaultEntitlementApi.java`（call-target 260）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（入口声明 291、实际调用 301、同方法后续返回 302）。`entitlement/src/main/java/org/killbill/billing/entitlement/api/DefaultEntitlementApi.java`（静态目标声明 260）。
- `repo.qa.94d30d6c7c5af361c92a` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（rule 301、entry 291）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（入口声明 291、实际调用 301、同方法后续返回 302）。`entitlement/src/main/java/org/killbill/billing/entitlement/api/DefaultEntitlementApi.java`（静态目标声明 260）。
  拟议改动。从 `BundleResource.resumeBundle` 调用 resume 的边界接入。在持久调度层记录业务标识、目标时刻及状态。执行和取消通过状态比较抢占同一记录，结果可查询。
  - T1。通过 `BundleResource.resumeBundle` 覆盖 `bundleId`, `inputLocalDate`，执行以下用例。在调度执行边界并发请求两次执行并测试取消。 预期。只发生一次有效状态转换，返回状态与实际执行或取消一致。

#### F055

**`SubscriptionResource.uncancelSubscriptionPlan`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["PUT 请求 → SubscriptionResource.uncancelSubscriptionPlan · SubscriptionResource.java 461"]
    n2["先执行 extractPluginProperties(pluginPropertiesString)，将结果绑定到 pluginProperties。 · SubscriptionResource.java 467"]
    n1 --> n2
    n3["先执行 entitlementApi.getEntitlementForId(subscriptionId, false, context.createCallContextNoA… · SubscriptionResource.java 468"]
    n2 --> n3
    n4["current.uncancelEntitlement() · SubscriptionResource.java 469"]
    n3 --> n4
    n5["证据边界 到调用点 · receiver_source_missing"]
    n4 -.-> n5
    n6["HTTP 204 NO_CONTENT · SubscriptionResource.java 470"]
    n4 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.4a0ee34c98b5a6b84b29` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java`（rule 469、entry 461、context-1 467、context-2 468）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java`（入口声明 461、实际调用 469、同方法后续返回 470）。

#### F056

**`BundleResource.transferBundle`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → BundleResource.transferBundle · BundleResource.java 426"]
    n2["先执行 context.createCallContextNoAccountId(createdBy, reason, comment, request)，将结果绑定到 callC… · BundleResource.java 455"]
    n1 --> n2
    n3["先执行 subscriptionApi.getSubscriptionBundle(bundleId, callContext)，将结果绑定到 bundle。 · BundleResource.java 456"]
    n2 --> n3
    n4["先执行 toLocalDate(requestedDate)，将结果绑定到 inputLocalDate。 · BundleResource.java 457"]
    n3 --> n4
    n5["entitlementApi.transferEntitlementsOverrideBillingPolicy() · BundleResource.java 459"]
    n4 --> n5
    n6["证据边界 到调用点 · receiver_source_missing"]
    n5 -.-> n6
    n7["调用结果保存到 newBundleId"]
    n5 --> n7
    n8["返回 uriBuilder.buildResponse(uriInfo, BundleResource.class, #34;getBundle#34;, newBundl… · BundleResource.java 460"]
    n7 -->|"后续到达该返回时"| n8
    end
    subgraph d ["设计题的现状与提议"]
    n9["已有行为 · POST 请求 → BundleResource.transferBundle · BundleResource.java 426"]
    n10["已有调用 · entitlementApi.transferEntitlementsOverrideBillingPolicy() · BundleResource.java 459"]
    n9 --> n10
    n11["证据边界 到调用点 · receiver_source_missing"]
    n10 -.-> n11
    n12["调用结果保存到 newBundleId"]
    n10 --> n12
    n13["返回 uriBuilder.buildResponse(uriInfo, BundleResource.class, #34;getBundle#34;, newBundl… · BundleResource.java 460"]
    n12 -->|"后续到达该返回时"| n13
    n14["拟议改动 · 以关联标识记录业务审计"]
    n10 -.->|"设计推导"| n14
    n15["拟议验收 T1 · 成功操作可通过业务标识查到相关审计字段，失败操作没有成功记录。"]
    n14 --> n15
    end
```

- `repo.qa.fd45a34917bb09785fed` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（rule 459、entry 426、context-1 455、context-2 456、context-3 457）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（入口声明 426、实际调用 459、同方法后续返回 460）。
- `repo.qa.f73fbd2f647accf76131` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（rule 459、entry 426）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（入口声明 426、实际调用 459、同方法后续返回 460）。
  拟议改动。从 `BundleResource.transferBundle` 调用 transferEntitlementsOverrideBillingPolicy 的边界接入。为变更生成关联标识，在业务变更提交处由已核验的实体写入最少必要审计字段。按原实体权限提供查询。
  - T1。通过 `BundleResource.transferBundle` 覆盖 `accountId`, `externalKey`, `inputLocalDate`, `subExtKeys`，执行以下用例。提交一次成功操作并让另一次操作在提交前失败。 预期。成功操作可通过业务标识查到相关审计字段，失败操作没有成功记录。

#### F057

**`SubscriptionResource.getSubscriptionEventAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → SubscriptionResource.getSubscriptionEventAuditLogsWithHistory · SubscriptionResource.java 217"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · SubscriptionResource.java 219"]
    n1 --> n2
    n3["subscriptionApi.getSubscriptionEventAuditLogsWithHistoryForId() · SubscriptionResource.java 220"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · SubscriptionResource.java 221"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.5a4b4738eed414d2e41d` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java`（rule 220、entry 217、context-1 219）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java`（入口声明 217、实际调用 220、同方法后续返回 221）。

#### F058

**`BundleResource.getBundleAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → BundleResource.getBundleAuditLogsWithHistory · BundleResource.java 186"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · BundleResource.java 188"]
    n1 --> n2
    n3["subscriptionApi.getSubscriptionBundleAuditLogsWithHistoryForId() · BundleResource.java 189"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · BundleResource.java 190"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.5308efe761fc7049ddb9` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（rule 189、entry 186、context-1 188）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（入口声明 186、实际调用 189、同方法后续返回 190）。

#### F059

**`SubscriptionResource.getSubscriptionAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → SubscriptionResource.getSubscriptionAuditLogsWithHistory · SubscriptionResource.java 203"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · SubscriptionResource.java 205"]
    n1 --> n2
    n3["subscriptionApi.getSubscriptionAuditLogsWithHistoryForId() · SubscriptionResource.java 206"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · SubscriptionResource.java 207"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.f77631dd7e7df261798c` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java`（rule 206、entry 203、context-1 205）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java`（入口声明 203、实际调用 206、同方法后续返回 207）。

#### F060

**`BundleResource.getCustomFields`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → BundleResource.getCustomFields · BundleResource.java 336"]
    n2["super.getCustomFields() · BundleResource.java 339"]
    n1 --> n2
    n3["静态目标 JaxRsResourceBase.getCustomFields · JaxRsResourceBase.java 245"]
    n2 -.-> n3
    n4["已引用的下游语句 final List#60;CustomField#62; fields = customFieldUserApi.getCustomFieldsFo… · JaxRsResourceBase.java 246"]
    n3 -.-> n4
    n5["直接返回调用结果 · BundleResource.java 339"]
    n2 --> n5
    end
    subgraph d ["设计题的现状与提议"]
    n6["已有行为 · GET 请求 → BundleResource.getCustomFields · BundleResource.java 336"]
    n7["已有调用 · super.getCustomFields() · BundleResource.java 339"]
    n6 --> n7
    n8["静态目标 JaxRsResourceBase.getCustomFields · JaxRsResourceBase.java 245"]
    n7 -.-> n8
    n9["直接返回调用结果 · BundleResource.java 339"]
    n7 --> n9
    n10["拟议改动 · 成功命中时追加可选查询元数据"]
    n7 -.->|"设计推导"| n10
    n11["拟议验收 T1 · 默认响应保留原结构。启用后，命中时返回原数据及 FOUND。依赖失败的状态码和错误体沿用原响应。"]
    n10 --> n11
    end
```

- `repo.qa.97e344898484e3ea4cde` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（rule 339、entry 336、object-scope-1 528–531）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 245、downstream 246）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（入口声明 336、实际调用 339、直接返回 339）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（静态目标声明 245）。
- `repo.qa.6a134b5baaa0e508604f` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（rule 339、entry 336、object-scope-1 528–531、lookup-flow 339）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 245、downstream 246）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（入口声明 336、实际调用 339、直接返回 339）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（静态目标声明 245）。
  拟议改动。从 `BundleResource.getCustomFields` 调用 getCustomFields 的边界接入。在成功响应组装处保留原响应数据，以 `super.getCustomFields(bundleId, auditMode, context.createTenantContextNoAccountId(request))` 的命中结果生成元数据。`includeLookupMeta=true` 时返回原数据和 `lookupMeta.matchState=FOUND`。缺省响应保持原表示，原有异常和错误状态照常返回。
  - T1。通过 `BundleResource.getCustomFields` 覆盖 `bundleId`, `auditMode`，执行以下用例。分别在默认请求与 `includeLookupMeta=true` 下查询已有数据，再模拟依赖失败。 预期。默认响应保留原结构。启用后，命中时返回原数据及 `FOUND`。依赖失败的状态码和错误体沿用原响应。

#### F061

**`SubscriptionResource.getCustomFields`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → SubscriptionResource.getCustomFields · SubscriptionResource.java 931"]
    n2["super.getCustomFields() · SubscriptionResource.java 934"]
    n1 --> n2
    n3["静态目标 JaxRsResourceBase.getCustomFields · JaxRsResourceBase.java 245"]
    n2 -.-> n3
    n4["已引用的下游语句 final List#60;CustomField#62; fields = customFieldUserApi.getCustomFieldsFo… · JaxRsResourceBase.java 246"]
    n3 -.-> n4
    n5["直接返回调用结果 · SubscriptionResource.java 934"]
    n2 --> n5
    end
```

- `repo.qa.ea131f35eea12f92b313` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java`（rule 934、entry 931、object-scope-1 1040–1043）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 245、downstream 246）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java`（入口声明 931、实际调用 934、直接返回 934）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（静态目标声明 245）。

#### F062

**`BundleResource.getTags`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → BundleResource.getTags · BundleResource.java 408"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · BundleResource.java 412"]
    n1 --> n2
    n3["先执行 subscriptionApi.getSubscriptionBundle(bundleId, tenantContext)，将结果绑定到 bundle。 · BundleResource.java 413"]
    n2 --> n3
    n4["super.getTags() · BundleResource.java 414"]
    n3 --> n4
    n5["静态目标 JaxRsResourceBase.getTags · JaxRsResourceBase.java 201"]
    n4 -.-> n5
    n6["已引用的下游语句 final List#60;Tag#62; tags = tagUserApi.getTagsForObject(taggedObjectId, ge… · JaxRsResourceBase.java 202"]
    n5 -.-> n6
    n7["直接返回调用结果 · BundleResource.java 414"]
    n4 --> n7
    end
```

- `repo.qa.7bfe14c4a1190c60ff05` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（rule 414、entry 408、context-1 412、context-2 413、object-scope-1 528–531）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 201、downstream 202）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（入口声明 408、实际调用 414、直接返回 414）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（静态目标声明 201）。

#### F063

**`BundleResource.createBundleTags`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → BundleResource.createBundleTags · BundleResource.java 499"]
    n2["super.createTags() · BundleResource.java 506–507"]
    n1 --> n2
    n3["静态目标 JaxRsResourceBase.createTags · JaxRsResourceBase.java 224"]
    n2 -.-> n3
    n4["已引用的下游语句 tagUserApi.addTags() · JaxRsResourceBase.java 229"]
    n3 -.-> n4
    n5["直接返回调用结果 · BundleResource.java 506–507"]
    n2 --> n5
    end
```

- `repo.qa.6d0d1e389572c87ec880` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（rule 506–507、entry 499、object-scope-1 528–531）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 224、downstream 229）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（入口声明 499、实际调用 506–507、直接返回 506–507）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（静态目标声明 224）。

#### F064

**`SubscriptionResource.getTags`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → SubscriptionResource.getTags · SubscriptionResource.java 997"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · SubscriptionResource.java 1001"]
    n1 --> n2
    n3["先执行 subscriptionApi.getSubscriptionForEntitlementId(subscriptionId, false, tenantContext)，… · SubscriptionResource.java 1002"]
    n2 --> n3
    n4["super.getTags() · SubscriptionResource.java 1003"]
    n3 --> n4
    n5["静态目标 JaxRsResourceBase.getTags · JaxRsResourceBase.java 201"]
    n4 -.-> n5
    n6["已引用的下游语句 final List#60;Tag#62; tags = tagUserApi.getTagsForObject(taggedObjectId, ge… · JaxRsResourceBase.java 202"]
    n5 -.-> n6
    n7["直接返回调用结果 · SubscriptionResource.java 1003"]
    n4 --> n7
    end
```

- `repo.qa.10490e2885ac0c44a32c` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java`（rule 1003、entry 997、context-1 1001、context-2 1002、object-scope-1 1040–1043）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 201、downstream 202）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/SubscriptionResource.java`（入口声明 997、实际调用 1003、直接返回 1003）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（静态目标声明 201）。

#### F065

**`BundleResource.deleteBundleTags`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["DELETE 请求 → BundleResource.deleteBundleTags · BundleResource.java 518"]
    n2["super.deleteTags() · BundleResource.java 524–525"]
    n1 --> n2
    n3["静态目标 JaxRsResourceBase.deleteTags · JaxRsResourceBase.java 238"]
    n2 -.-> n3
    n4["已引用的下游语句 tagUserApi.removeTags() · JaxRsResourceBase.java 241"]
    n3 -.-> n4
    n5["直接返回调用结果 · BundleResource.java 524–525"]
    n2 --> n5
    end
```

- `repo.qa.67cb65ec2624c0d03513` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（rule 524–525、entry 518、object-scope-1 528–531）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 238、downstream 241）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/BundleResource.java`（入口声明 518、实际调用 524–525、直接返回 524–525）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（静态目标声明 238）。

### 目录与计费用量

#### F066

**`UsageResource.recordUsage`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → UsageResource.recordUsage · UsageResource.java 111"]
    n2["先执行 json.toSubscriptionUsageRecord()，将结果绑定到 record。 · UsageResource.java 143"]
    n1 --> n2
    n3["先执行 context.createCallContextWithAccountId(entitlement.getAccountId(), createdBy, reason,… · UsageResource.java 145"]
    n2 --> n3
    n4["usageUserApi.recordRolledUpUsage() · UsageResource.java 146"]
    n3 --> n4
    n5["静态目标 DefaultUsageUserApi.recordRolledUpUsage · DefaultUsageUserApi.java 71"]
    n4 -.-> n5
    n6["HTTP 201 CREATED · UsageResource.java 147"]
    n4 -->|"后续到达该返回时"| n6
    end
    subgraph d ["设计题的现状与提议"]
    n7["已有行为 · POST 请求 → UsageResource.recordUsage · UsageResource.java 111"]
    n8["已有调用 · usageUserApi.recordRolledUpUsage() · UsageResource.java 146"]
    n7 --> n8
    n9["静态目标 DefaultUsageUserApi.recordRolledUpUsage · DefaultUsageUserApi.java 71"]
    n8 -.-> n9
    n10["HTTP 201 CREATED · UsageResource.java 147"]
    n8 -->|"后续到达该返回时"| n10
    n11["拟议改动 · 稳定业务顺序与重放规则"]
    n8 -.->|"设计推导"| n11
    n12["拟议验收 T1 · 同对象按规则合并或去重，另一对象独立处理。"]
    n11 --> n12
    end
```

- `repo.qa.940f4c1eeec42394b63b` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/UsageResource.java`（rule 146、entry 111、context-1 136–140、context-2 143、context-3 145）。`usage/src/main/java/org/killbill/billing/usage/api/user/DefaultUsageUserApi.java`（call-target 71）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/UsageResource.java`（入口声明 111、实际调用 146、同方法后续返回 147）。`usage/src/main/java/org/killbill/billing/usage/api/user/DefaultUsageUserApi.java`（静态目标声明 71）。
- `repo.qa.393273b7e06e5949cd54` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/UsageResource.java`（rule 146、entry 111）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/UsageResource.java`（入口声明 111、实际调用 146、同方法后续返回 147）。`usage/src/main/java/org/killbill/billing/usage/api/user/DefaultUsageUserApi.java`（静态目标声明 71）。
  拟议改动。从 `UsageResource.recordUsage` 调用 recordRolledUpUsage 的边界接入。在事件接收与业务调用之间以业务键保存已处理序号或窗口记录，再在同一一致性边界决定忽略、合并或调用。
  - T1。通过 `UsageResource.recordUsage` 覆盖 `record`，执行以下用例。对同一对象交错发送新旧事件并重放一条，同时发送另一对象的事件。 预期。同对象按规则合并或去重，另一对象独立处理。

#### F067

**`CatalogResource.addSimplePlan`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → CatalogResource.addSimplePlan · CatalogResource.java 515"]
    n2["先执行 context.createCallContextNoAccountId(createdBy, reason, comment, request)，将结果绑定到 callC… · CatalogResource.java 521"]
    n1 --> n2
    n3["catalogUserApi.addSimplePlan() · CatalogResource.java 575"]
    n2 --> n3
    n4["静态目标 DefaultCatalogUserApi.addSimplePlan · DefaultCatalogUserApi.java 157"]
    n3 -.-> n4
    n5["返回 uriBuilder.buildResponse(uriInfo, CatalogResource.class, null, null, request) · CatalogResource.java 576"]
    n3 -->|"后续到达该返回时"| n5
    end
    subgraph d ["设计题的现状与提议"]
    n6["已有行为 · POST 请求 → CatalogResource.addSimplePlan · CatalogResource.java 515"]
    n7["已有调用 · catalogUserApi.addSimplePlan() · CatalogResource.java 575"]
    n6 --> n7
    n8["静态目标 DefaultCatalogUserApi.addSimplePlan · DefaultCatalogUserApi.java 157"]
    n7 -.-> n8
    n9["返回 uriBuilder.buildResponse(uriInfo, CatalogResource.class, null, null, request) · CatalogResource.java 576"]
    n7 -->|"后续到达该返回时"| n9
    n10["拟议改动 · 记录首次结果以处理重试"]
    n7 -.->|"设计推导"| n10
    n11["拟议验收 T1 · 并发重试只产生一次副作用，内容冲突被拒绝。"]
    n10 --> n11
    end
```

- `repo.qa.7779f822319d8679c179` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（rule 575、entry 515、context-1 521）。`catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java`（call-target 157）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（入口声明 515、实际调用 575、同方法后续返回 576）。`catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java`（静态目标声明 157）。
- `repo.qa.a7650db798deb7dec579` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（rule 575、entry 515）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（入口声明 515、实际调用 575、同方法后续返回 576）。`catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java`（静态目标声明 157）。
  拟议改动。从 `CatalogResource.addSimplePlan` 调用 addSimplePlan 的边界接入。规定业务去重键与租户作用域，在写入层用唯一记录绑定请求摘要和结果。同键同内容重放结果，内容冲突返回明确错误。
  - T1。通过 `CatalogResource.addSimplePlan` 覆盖 `desc`，执行以下用例。并发重试同一键，再以不同内容重用该键。 预期。并发重试只产生一次副作用，内容冲突被拒绝。

#### F068

**`CatalogResource.uploadCatalog`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → CatalogResource.uploadCatalogXmlOriginal · CatalogResource.java 215"]
    n2["先执行 context.createCallContextNoAccountId(createdBy, reason, comment, request)，将结果绑定到 callC… · CatalogResource.java 221"]
    n1 --> n2
    n3["catalogUserApi.uploadCatalog() · CatalogResource.java 222"]
    n2 --> n3
    n4["静态目标 DefaultCatalogUserApi.uploadCatalog · DefaultCatalogUserApi.java 108"]
    n3 -.-> n4
    n5["返回 uriBuilder.buildResponse(uriInfo, CatalogResource.class, null, null, request) · CatalogResource.java 223"]
    n3 -->|"后续到达该返回时"| n5
    end
    subgraph d ["设计题的现状与提议"]
    n6["已有行为 · POST 请求 → CatalogResource.uploadCatalogXmlOriginal · CatalogResource.java 215"]
    n7["已有调用 · catalogUserApi.uploadCatalog() · CatalogResource.java 222"]
    n6 --> n7
    n8["静态目标 DefaultCatalogUserApi.uploadCatalog · DefaultCatalogUserApi.java 108"]
    n7 -.-> n8
    n9["返回 uriBuilder.buildResponse(uriInfo, CatalogResource.class, null, null, request) · CatalogResource.java 223"]
    n7 -->|"后续到达该返回时"| n9
    n10["拟议改动 · 先比对预期版本或状态"]
    n7 -.->|"设计推导"| n10
    n11["拟议验收 T1 · 第一个成功修改使另一个请求的前置条件过期，过期请求没有写入。"]
    n10 --> n11
    end
```

- `repo.qa.af560c964e852514a36e` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（rule 222、entry 215、context-1 221）。`catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java`（call-target 108）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（入口声明 215、实际调用 222、同方法后续返回 223）。`catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java`（静态目标声明 108）。
- `repo.qa.89e02d2533f2e9e3df11` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（rule 222、entry 215）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（入口声明 215、实际调用 222、同方法后续返回 223）。`catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java`（静态目标声明 108）。
  拟议改动。从 `CatalogResource.uploadCatalogXmlOriginal` 调用 uploadCatalog 的边界接入。把预期状态作为显式前置条件，在拥有变更权限的服务事务中原子比较后再写入。冲突返回当前版本和稳定错误码。
  - T1。通过 `CatalogResource.uploadCatalogXmlOriginal` 覆盖 `catalogXML`，执行以下用例。两个客户端读取同一状态后并发修改。 预期。第一个成功修改使另一个请求的前置条件过期，过期请求没有写入。

#### F069

**`CatalogResource.validateCatalog`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → CatalogResource.validateCatalogXml · CatalogResource.java 253"]
    n2["先执行 context.createCallContextNoAccountId(createdBy, reason, comment, request)，将结果绑定到 callC… · CatalogResource.java 259"]
    n1 --> n2
    n3["catalogUserApi.validateCatalog() · CatalogResource.java 260"]
    n2 --> n3
    n4["静态目标 DefaultCatalogUserApi.validateCatalog · DefaultCatalogUserApi.java 130"]
    n3 -.-> n4
    n5["已引用的下游语句 final ValidationErrors errors = validateCatalogInternal(catalogXML, i… · DefaultCatalogUserApi.java 132"]
    n4 -.-> n5
    n6["调用结果保存到 catalogValidation"]
    n3 --> n6
    n7["HTTP 200 OK · CatalogResource.java 262"]
    n6 -->|"后续到达该返回时"| n7
    end
    subgraph d ["设计题的现状与提议"]
    n8["已有行为 · POST 请求 → CatalogResource.validateCatalogXml · CatalogResource.java 253"]
    n9["已有调用 · catalogUserApi.validateCatalog() · CatalogResource.java 260"]
    n8 --> n9
    n10["静态目标 DefaultCatalogUserApi.validateCatalog · DefaultCatalogUserApi.java 130"]
    n9 -.-> n10
    n11["调用结果保存到 catalogValidation"]
    n9 --> n11
    n12["HTTP 200 OK · CatalogResource.java 262"]
    n11 -->|"后续到达该返回时"| n12
    n13["拟议改动 · 为拒绝路径增加可选诊断"]
    n9 -.->|"设计推导"| n13
    n14["拟议验收 T1 · 诊断可区分根因，默认客户端仍获得当前契约下的状态码和格式。"]
    n13 --> n14
    end
```

- `repo.qa.7e388f74b0c7a20a58ca` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（rule 260、entry 253、context-1 259）。`catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java`（call-target 130、downstream 132）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（入口声明 253、实际调用 260、同方法后续返回 262）。`catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java`（静态目标声明 130）。
- `repo.qa.0309744014a0ba281f55` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（rule 260、entry 253）。`catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java`（call-target 130、downstream 132）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（入口声明 253、实际调用 260、同方法后续返回 262）。`catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java`（静态目标声明 130）。
  拟议改动。从 `CatalogResource.validateCatalogXml` 调用 validateCatalog 的边界接入。在现有校验和依赖调用边界保留结构化失败类型，在响应映射处协商输出稳定字段和规则码。
  - T1。通过 `CatalogResource.validateCatalogXml` 覆盖 `catalogXML`，执行以下用例。分别触发两种失败并用默认表示和诊断表示请求。 预期。诊断可区分根因，默认客户端仍获得当前契约下的状态码和格式。

#### F070

**`CatalogResource.deleteCatalog`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["DELETE 请求 → CatalogResource.deleteCatalog · CatalogResource.java 582"]
    n2["先执行 context.createCallContextNoAccountId(createdBy, reason, comment, request)，将结果绑定到 callC… · CatalogResource.java 587"]
    n1 --> n2
    n3["catalogUserApi.deleteCatalog() · CatalogResource.java 588"]
    n2 --> n3
    n4["静态目标 DefaultCatalogUserApi.deleteCatalog · DefaultCatalogUserApi.java 175"]
    n3 -.-> n4
    n5["HTTP 204 NO_CONTENT · CatalogResource.java 589"]
    n3 -->|"后续到达该返回时"| n5
    end
```

- `repo.qa.fc9ef734d65cfe0af795` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（rule 588、entry 582、context-1 587）。`catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java`（call-target 175）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（入口声明 582、实际调用 588、同方法后续返回 589）。`catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java`（静态目标声明 175）。

#### F071

**`CatalogResource.getPriceListForSubscriptionAndDate`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → CatalogResource.getPriceListForSubscriptionAndDate · CatalogResource.java 463"]
    n2["先执行 getLastEventBeforeDate(subscriptionId, requestedDateString, request)，将结果绑定到 lastEventB… · CatalogResource.java 468"]
    n1 --> n2
    n3{"(lastEventBeforeRequestedDate == null) · CatalogResource.java 469"}
    n2 --> n3
    n4["HTTP 400 BAD_REQUEST · CatalogResource.java 470"]
    n3 -->|"成立"| n4
    n5["lastEventBeforeRequestedDate.getNextPriceList() · CatalogResource.java 473"]
    n3 -->|"不成立"| n5
    n6["证据边界 到调用点 · receiver_source_missing"]
    n5 -.-> n6
    n7["调用结果保存到 priceList"]
    n5 --> n7
    n8["HTTP 200 OK · CatalogResource.java 480"]
    n7 -->|"后续到达该返回时"| n8
    end
```

- `repo.qa.a179cfe41dda6978aa87` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（rule 473、entry 463、context-1 468、context-2 469–471）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（入口声明 463、判断 469、提前结束 470、实际调用 473、同方法后续返回 480）。

#### F072

**`UsageResource.getAllUsage`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → UsageResource.getAllUsage · UsageResource.java 194"]
    n2{"(startDate == null #124;#124; endDate == null) · UsageResource.java 200"}
    n1 --> n2
    n3["HTTP 400 BAD_REQUEST · UsageResource.java 201"]
    n2 -->|"成立"| n3
    n4["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · UsageResource.java 203"]
    n2 -->|"不成立"| n4
    n5["先执行 extractPluginProperties(pluginPropertiesString)，将结果绑定到 pluginProperties。 · UsageResource.java 204"]
    n4 --> n5
    n6["先执行 List.of(usageStartDate, usageEndDate)，将结果绑定到 startEndDate。 · UsageResource.java 210"]
    n5 --> n6
    n7["usageUserApi.getAllUsageForSubscription() · UsageResource.java 211"]
    n6 --> n7
    n8["静态目标 DefaultUsageUserApi.getAllUsageForSubscription · DefaultUsageUserApi.java 111"]
    n7 -.-> n8
    n9["调用结果保存到 usage"]
    n7 --> n9
    n10["HTTP 200 OK · UsageResource.java 213"]
    n9 -->|"后续到达该返回时"| n10
    end
    subgraph d ["设计题的现状与提议"]
    n11["已有行为 · GET 请求 → UsageResource.getAllUsage · UsageResource.java 194"]
    n12["已有调用 · usageUserApi.getAllUsageForSubscription() · UsageResource.java 211"]
    n11 --> n12
    n13["静态目标 DefaultUsageUserApi.getAllUsageForSubscription · DefaultUsageUserApi.java 111"]
    n12 -.-> n13
    n14["调用结果保存到 usage"]
    n12 --> n14
    n15["HTTP 200 OK · UsageResource.java 213"]
    n14 -->|"后续到达该返回时"| n15
    n16["拟议改动 · 生成可比对的对账结果"]
    n12 -.->|"设计推导"| n16
    n17["拟议验收 T1 · 结果区分正常总计、允许的差额与缺失明细，保留输入值。"]
    n16 --> n17
    end
```

- `repo.qa.6a5b3a28f091dc477e0d` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/UsageResource.java`（rule 211、entry 194、context-1 203、context-2 204、context-3 210）。`usage/src/main/java/org/killbill/billing/usage/api/user/DefaultUsageUserApi.java`（call-target 111）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/UsageResource.java`（入口声明 194、判断 200、提前结束 201、实际调用 211、同方法后续返回 213）。`usage/src/main/java/org/killbill/billing/usage/api/user/DefaultUsageUserApi.java`（静态目标声明 111）。
- `repo.qa.57a18fef6a2e48bea45e` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/UsageResource.java`（rule 211、entry 194）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/UsageResource.java`（入口声明 194、实际调用 211、同方法后续返回 213）。`usage/src/main/java/org/killbill/billing/usage/api/user/DefaultUsageUserApi.java`（静态目标声明 111）。
  拟议改动。从 `UsageResource.getAllUsage` 调用 getAllUsageForSubscription 的边界接入。按稳定业务维度归集明细，从同一版本计算总计与差额。在写入或响应前报告不一致，缺失明细和零值分别记录。
  - T1。通过 `UsageResource.getAllUsage` 覆盖 `subscriptionId`, `startEndDate`，执行以下用例。分别构造明细相符、舍入边界和缺失明细的样例。 预期。结果区分正常总计、允许的差额与缺失明细，保留输入值。

#### F073

**`CatalogResource.getAvailableBasePlans`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → CatalogResource.getAvailableBasePlans · CatalogResource.java 361"]
    n2["先执行 catalogUserApi.getCurrentCatalog(catalogName, tenantContext)，将结果绑定到 catalog。 · CatalogResource.java 367"]
    n1 --> n2
    n3{"(catalog == null #124;#124; catalog.getAvailableBasePlanListings() == null) · CatalogResource.java 368"}
    n2 --> n3
    n4["HTTP 200，空列表 · CatalogResource.java 369"]
    n3 -->|"成立"| n4
    n5["catalog.getAvailableBasePlanListings() · CatalogResource.java 371"]
    n3 -->|"不成立"| n5
    n6["证据边界 到调用点 · receiver_source_missing"]
    n5 -.-> n6
    n7["调用结果保存到 listings"]
    n5 --> n7
    n8["HTTP 200 OK · CatalogResource.java 376"]
    n7 -->|"后续到达该返回时"| n8
    end
    subgraph d ["设计题的现状与提议"]
    n9["已有行为 · GET 请求 → CatalogResource.getAvailableBasePlans · CatalogResource.java 361"]
    n10{"已有判断 · (catalog == null #124;#124; catalog.getAvailableBasePlanListings() == null) · CatalogResource.java 368–370"}
    n9 --> n10
    n11["已有结果 · HTTP 200，空列表 · CatalogResource.java 369"]
    n10 -->|"成立"| n11
    n12["已有后续 · final List#60;Listing#62; listings = catalog.getAvailableBasePlanListings(); · CatalogResource.java 371"]
    n10 -->|"不成立"| n12
    n13["拟议改动 · 可选返回 items 和结果计数"]
    n10 -.->|"设计推导"| n13
    n14["拟议验收 T1 · 两次都返回 200，响应体分别为 [] 和 {#34;items#34;:[],#34;returnedCount#34;:0}。"]
    n13 --> n14
    n15["拟议验收 T2 · 启用封装时数量等于 items 的长度且条目顺序一致。异常继续沿原错误路径传播。"]
    n13 --> n15
    end
```

- `repo.qa.ec0264a61a85a959b184` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（rule 371、entry 361、context-1 367）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（入口声明 361、判断 368、提前结束 369、实际调用 371、同方法后续返回 376）。
- `repo.qa.0a9c4b8fe5df66559d14` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（rule 368–370、entry-context 361–376）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（入口声明 361、原有规则分支 368–370、原分支结果 369、原分支后的语句 371）。
  拟议改动。在 `CatalogResource.getAvailableBasePlans` 完成查询及列表转换后统一构造成功响应，让提前返回的空结果也经过此响应构造。`includeCount=true` 时以最终列表的长度填充 `returnedCount`。缺省或为 `false` 时直接序列化列表。
  - T1。分别用缺省参数和 `includeCount=true` 请求空结果。 预期。两次都返回 200，响应体分别为 `[]` 和 `{"items":[],"returnedCount":0}`。
  - T2。查询至少一条结果，再模拟查询依赖抛出异常。 预期。启用封装时数量等于 `items` 的长度且条目顺序一致。异常继续沿原错误路径传播。

#### F074

**`UsageResource.getUsage`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → UsageResource.getUsage · UsageResource.java 167"]
    n2{"(startDate == null #124;#124; endDate == null) · UsageResource.java 173"}
    n1 --> n2
    n3["HTTP 400 BAD_REQUEST · UsageResource.java 174"]
    n2 -->|"成立"| n3
    n4["先执行 extractPluginProperties(pluginPropertiesString)，将结果绑定到 pluginProperties。 · UsageResource.java 177"]
    n2 -->|"不成立"| n4
    n5["先执行 DATE_TIME_FORMATTER.parseDateTime(startDate)，将结果绑定到 usageStartDate。 · UsageResource.java 179"]
    n4 --> n5
    n6["先执行 DATE_TIME_FORMATTER.parseDateTime(endDate)，将结果绑定到 usageEndDate。 · UsageResource.java 180"]
    n5 --> n6
    n7["usageUserApi.getUsageForSubscription() · UsageResource.java 182"]
    n6 --> n7
    n8["静态目标 DefaultUsageUserApi.getUsageForSubscription · DefaultUsageUserApi.java 95"]
    n7 -.-> n8
    n9["调用结果保存到 usage"]
    n7 --> n9
    n10["HTTP 200 OK · UsageResource.java 184"]
    n9 -->|"后续到达该返回时"| n10
    end
```

- `repo.qa.d2614aba39af913c8d8a` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/UsageResource.java`（rule 182、entry 167、context-1 177、context-2 179、context-3 180）。`usage/src/main/java/org/killbill/billing/usage/api/user/DefaultUsageUserApi.java`（call-target 95）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/UsageResource.java`（入口声明 167、判断 173、提前结束 174、实际调用 182、同方法后续返回 184）。`usage/src/main/java/org/killbill/billing/usage/api/user/DefaultUsageUserApi.java`（静态目标声明 95）。

#### F075

**`CatalogResource.getCatalog`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → CatalogResource.getCatalogXmlOriginal · CatalogResource.java 148"]
    n2["catalogUserApi.getCatalog() · CatalogResource.java 159"]
    n1 --> n2
    n3["静态目标 DefaultCatalogUserApi.getCatalog · DefaultCatalogUserApi.java 90"]
    n2 -.-> n3
    n4["调用结果保存到 versionedcatalog"]
    n2 --> n4
    n5["HTTP 200 OK · CatalogResource.java 193–195"]
    n4 -->|"后续到达该返回时"| n5
    end
    subgraph d ["设计题的现状与提议"]
    n6["已有行为 · GET 请求 → CatalogResource.getCatalogXmlOriginal · CatalogResource.java 148"]
    n7["已有调用 · catalogUserApi.getCatalog() · CatalogResource.java 159"]
    n6 --> n7
    n8["静态目标 DefaultCatalogUserApi.getCatalog · DefaultCatalogUserApi.java 90"]
    n7 -.-> n8
    n9["调用结果保存到 versionedcatalog"]
    n7 --> n9
    n10["HTTP 200 OK · CatalogResource.java 193–195"]
    n9 -->|"后续到达该返回时"| n10
    n11["已有变体 · CatalogResource.getCatalogJson → getCatalog() · CatalogResource.java 281–293"]
    n11 -.->|"同一规则的变体"| n7
    n12["拟议改动 · 成功命中时追加可选查询元数据"]
    n7 -.->|"设计推导"| n12
    n13["拟议验收 T1 · 默认响应保留原结构。启用后，命中时返回原数据及 FOUND。依赖失败的状态码和错误体沿用原响应。"]
    n12 --> n13
    n14["拟议验收 T2 · 默认响应保留原结构。启用后，命中时返回原数据及 FOUND。依赖失败的状态码和错误体沿用原响应。"]
    n12 --> n14
    end
```

- `repo.qa.44b7c0171fdfbfa1de93` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（rule 159、entry 148）。`catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java`（call-target 90）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（入口声明 148、实际调用 159、同方法后续返回 193–195）。`catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java`（静态目标声明 90）。
- `repo.qa.3a784ab8c298c94e8491` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（rule 159、entry 148、variant-1 281–293）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（入口声明 148、实际调用 159、同方法后续返回 193–195）。`catalog/src/main/java/org/killbill/billing/catalog/api/user/DefaultCatalogUserApi.java`（静态目标声明 90）。
  拟议改动。从 `CatalogResource.getCatalogXmlOriginal` 调用 getCatalog 的边界接入。在成功响应组装处保留原响应数据，以 `versionedcatalog` 的命中结果生成元数据。`includeLookupMeta=true` 时返回原数据和 `lookupMeta.matchState=FOUND`。缺省响应保持原表示，原有异常和错误状态照常返回。
  - T1。通过 `CatalogResource.getCatalogXmlOriginal` 覆盖 `catalogName`，执行以下用例。分别在默认请求与 `includeLookupMeta=true` 下查询已有数据，再模拟依赖失败。 预期。默认响应保留原结构。启用后，命中时返回原数据及 `FOUND`。依赖失败的状态码和错误体沿用原响应。
  - T2。对同一个业务对象，先用 `CatalogResource.getCatalogXmlOriginal` 的 `catalogName`，再用 `CatalogResource.getCatalogJson` 的 `catalogName` 重跑上述用例。 预期。默认响应保留原结构。启用后，命中时返回原数据及 `FOUND`。依赖失败的状态码和错误体沿用原响应。

#### F076

**`CatalogResource.getPlanForSubscriptionAndDate`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → CatalogResource.getPlanForSubscriptionAndDate · CatalogResource.java 385"]
    n2["先执行 getLastEventBeforeDate(subscriptionId, requestedDateString, request)，将结果绑定到 lastEventB… · CatalogResource.java 390"]
    n1 --> n2
    n3{"(lastEventBeforeRequestedDate == null) · CatalogResource.java 391"}
    n2 --> n3
    n4["HTTP 400 BAD_REQUEST · CatalogResource.java 392"]
    n3 -->|"成立"| n4
    n5["lastEventBeforeRequestedDate.getNextPlan() · CatalogResource.java 395"]
    n3 -->|"不成立"| n5
    n6["证据边界 到调用点 · receiver_source_missing"]
    n5 -.-> n6
    n7["调用结果保存到 plan"]
    n5 --> n7
    n8["HTTP 200 OK · CatalogResource.java 402"]
    n7 -->|"后续到达该返回时"| n8
    end
    subgraph d ["设计题的现状与提议"]
    n9["已有行为 · GET 请求 → CatalogResource.getPlanForSubscriptionAndDate · CatalogResource.java 385"]
    n10{"已有判断 · (lastEventBeforeRequestedDate == null) · CatalogResource.java 391–393"}
    n9 --> n10
    n11["已有结果 · HTTP 400 BAD_REQUEST · CatalogResource.java 392"]
    n10 -->|"成立"| n11
    n12["已有后续 · final Plan plan = lastEventBeforeRequestedDate.getNextPlan(); · CatalogResource.java 395"]
    n10 -->|"不成立"| n12
    n13["拟议改动 · 原 400 分支按 Accept 选择诊断表示"]
    n10 -.->|"设计推导"| n13
    n14["拟议验收 T1 · 两次都返回 400。默认请求使用原响应，协商请求收到错误码和字段名。"]
    n13 --> n14
    n15["拟议验收 T2 · 请求继续走原业务路径。"]
    n13 --> n15
    end
```

- `repo.qa.c4048c062df572bae099` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（rule 395、entry 385、context-1 390、context-2 391–393）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（入口声明 385、判断 391、提前结束 392、实际调用 395、同方法后续返回 402）。
- `repo.qa.a733a0e0bba432581097` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（rule 391–393、entry-context 385–393）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（入口声明 385、原有规则分支 391–393、原分支结果 392、原分支后的语句 395）。
  拟议改动。在 `CatalogResource.getPlanForSubscriptionAndDate` 的原 400 分支检查 `Accept`。客户端显式接受 `application/problem+json` 时构造带稳定错误码的诊断，其余请求返回原响应。
  - T1。分别用默认表示和 `Accept: application/problem+json` 触发拒绝。 预期。两次都返回 400。默认请求使用原响应，协商请求收到错误码和字段名。
  - T2。发送未命中拒绝条件的有效请求。 预期。请求继续走原业务路径。

#### F077

**`CatalogResource.getPhaseForSubscriptionAndDate`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → CatalogResource.getPhaseForSubscriptionAndDate · CatalogResource.java 411"]
    n2["先执行 getLastEventBeforeDate(subscriptionId, requestedDateString, request)，将结果绑定到 lastEventB… · CatalogResource.java 416"]
    n1 --> n2
    n3{"(lastEventBeforeRequestedDate == null) · CatalogResource.java 417"}
    n2 --> n3
    n4["HTTP 400 BAD_REQUEST · CatalogResource.java 418"]
    n3 -->|"成立"| n4
    n5["lastEventBeforeRequestedDate.getNextPhase() · CatalogResource.java 421"]
    n3 -->|"不成立"| n5
    n6["证据边界 到调用点 · receiver_source_missing"]
    n5 -.-> n6
    n7["调用结果保存到 phase"]
    n5 --> n7
    n8["HTTP 200 OK · CatalogResource.java 428"]
    n7 -->|"后续到达该返回时"| n8
    end
```

- `repo.qa.4930a6542d8998c807e8` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（rule 421、entry 411、context-1 416、context-2 417–419）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（入口声明 411、判断 417、提前结束 418、实际调用 421、同方法后续返回 428）。

#### F078

**`CatalogResource.getProductForSubscriptionAndDate`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → CatalogResource.getProductForSubscriptionAndDate · CatalogResource.java 437"]
    n2["先执行 getLastEventBeforeDate(subscriptionId, requestedDateString, request)，将结果绑定到 lastEventB… · CatalogResource.java 442"]
    n1 --> n2
    n3{"(lastEventBeforeRequestedDate == null) · CatalogResource.java 443"}
    n2 --> n3
    n4["HTTP 400 BAD_REQUEST · CatalogResource.java 444"]
    n3 -->|"成立"| n4
    n5["lastEventBeforeRequestedDate.getNextProduct() · CatalogResource.java 447"]
    n3 -->|"不成立"| n5
    n6["证据边界 到调用点 · receiver_source_missing"]
    n5 -.-> n6
    n7["调用结果保存到 product"]
    n5 --> n7
    n8["HTTP 200 OK · CatalogResource.java 454"]
    n7 -->|"后续到达该返回时"| n8
    end
```

- `repo.qa.2377c36293e37c32ebf8` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（rule 447、entry 437、context-1 442、context-2 443–445）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CatalogResource.java`（入口声明 437、判断 443、提前结束 444、实际调用 447、同方法后续返回 454）。

### 发票付款与贷记

#### F079

**`InvoiceResource.createMigrationInvoice`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → InvoiceResource.createMigrationInvoice · InvoiceResource.java 425"]
    n2["先执行 context.createCallContextWithAccountId(accountId, createdBy, reason, comment, request)… · InvoiceResource.java 433"]
    n1 --> n2
    n3["先执行 validateSanitizeAndTranformInputItems(account.getCurrency(), items)，将结果绑定到 sanitizedIn… · InvoiceResource.java 436"]
    n2 --> n3
    n4["先执行 toLocalDateDefaultToday(account, targetDate, callContext)，将结果绑定到 resolvedTargetDate。 · InvoiceResource.java 437"]
    n3 --> n4
    n5["invoiceApi.createMigrationInvoice() · InvoiceResource.java 438"]
    n4 --> n5
    n6["静态目标 DefaultInvoiceUserApi.createMigrationInvoice · DefaultInvoiceUserApi.java 503"]
    n5 -.-> n6
    n7["调用结果保存到 invoiceId"]
    n5 --> n7
    n8["返回 uriBuilder.buildResponse(uriInfo, InvoiceResource.class, #34;getInvoice#34;, invoic… · InvoiceResource.java 439"]
    n7 -->|"后续到达该返回时"| n8
    end
    subgraph d ["设计题的现状与提议"]
    n9["已有行为 · POST 请求 → InvoiceResource.createMigrationInvoice · InvoiceResource.java 425"]
    n10["已有调用 · invoiceApi.createMigrationInvoice() · InvoiceResource.java 438"]
    n9 --> n10
    n11["静态目标 DefaultInvoiceUserApi.createMigrationInvoice · DefaultInvoiceUserApi.java 503"]
    n10 -.-> n11
    n12["调用结果保存到 invoiceId"]
    n10 --> n12
    n13["返回 uriBuilder.buildResponse(uriInfo, InvoiceResource.class, #34;getInvoice#34;, invoic… · InvoiceResource.java 439"]
    n12 -->|"后续到达该返回时"| n13
    n14["拟议改动 · 记录首次结果以处理重试"]
    n10 -.->|"设计推导"| n14
    n15["拟议验收 T1 · 并发重试只产生一次副作用，内容冲突被拒绝。"]
    n14 --> n15
    end
```

- `repo.qa.9faa7d57cc7b8f14811e` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（rule 438、entry 425、context-1 433、context-2 436、context-3 437）。`invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（call-target 503）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（入口声明 425、实际调用 438、同方法后续返回 439）。`invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（静态目标声明 503）。
- `repo.qa.d24cd7ffd7bac3e4078c` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（rule 438、entry 425）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（入口声明 425、实际调用 438、同方法后续返回 439）。`invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（静态目标声明 503）。
  拟议改动。从 `InvoiceResource.createMigrationInvoice` 调用 createMigrationInvoice 的边界接入。规定业务去重键与租户作用域，在写入层用唯一记录绑定请求摘要和结果。同键同内容重放结果，内容冲突返回明确错误。
  - T1。通过 `InvoiceResource.createMigrationInvoice` 覆盖 `accountId`, `resolvedTargetDate`, `sanitizedInvoiceItems`，执行以下用例。并发重试同一键，再以不同内容重用该键。 预期。并发重试只产生一次副作用，内容冲突被拒绝。

#### F080

**`InvoicePaymentResource.createChargebackReversal`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → InvoicePaymentResource.createChargebackReversal · InvoicePaymentResource.java 299"]
    n2["先执行 paymentApi.getPayment(paymentId, false, false, Collections.emptyList(), callContextNoA… · InvoicePaymentResource.java 311"]
    n1 --> n2
    n3["先执行 accountUserApi.getAccountById(payment.getAccountId(), callContextNoAccountId)，将结果绑定到 a… · InvoicePaymentResource.java 312"]
    n2 --> n3
    n4["先执行 context.createCallContextWithAccountId(account.getId(), createdBy, reason, comment, re… · InvoicePaymentResource.java 313"]
    n3 --> n4
    n5["invoicePaymentApi.createChargebackReversalForInvoicePayment() · InvoicePaymentResource.java 315–321"]
    n4 --> n5
    n6["证据边界 到调用点 · receiver_source_missing"]
    n5 -.-> n6
    n7["返回 uriBuilder.buildResponse(uriInfo, InvoicePaymentResource.class, #34;getInvoicePa… · InvoicePaymentResource.java 322"]
    n5 -->|"后续到达该返回时"| n7
    end
```

- `repo.qa.888121d85adcc792e3cd` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java`（rule 315–321、entry 299、context-1 311、context-2 312、context-3 313）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java`（入口声明 299、实际调用 315–321、同方法后续返回 322）。

#### F081

**`CreditResource.createCredits`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → CreditResource.createCredits · CreditResource.java 120"]
    n2["先执行 accountUserApi.getAccountById(json.get(0).getAccountId(), callContext)，将结果绑定到 account。 · CreditResource.java 136"]
    n1 --> n2
    n3["先执行 Objects.requireNonNullElse(toLocalDate(requestedDateTimeString), new LocalDate(callCon… · CreditResource.java 137"]
    n2 --> n3
    n4["先执行 validateSanitizeAndTranformInputItems(account.getCurrency(), json)，将结果绑定到 inputItems。 · CreditResource.java 139"]
    n3 --> n4
    n5["invoiceUserApi.insertCredits() · CreditResource.java 141"]
    n4 --> n5
    n6["证据边界 到调用点 · receiver_source_missing"]
    n5 -.-> n6
    n7["调用结果保存到 createdCredits"]
    n5 --> n7
    n8["HTTP 200 OK · CreditResource.java 146"]
    n7 -->|"后续到达该返回时"| n8
    end
```

- `repo.qa.1323b2d5349828052e51` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CreditResource.java`（rule 141、entry 120、context-1 136、context-2 137、context-3 139）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CreditResource.java`（入口声明 120、实际调用 141、同方法后续返回 146）。

#### F082

**`InvoiceResource.createExternalCharges`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → InvoiceResource.createExternalCharges · InvoiceResource.java 595"]
    n2["先执行 accountUserApi.getAccountById(accountId, callContext)，将结果绑定到 account。 · InvoiceResource.java 608"]
    n1 --> n2
    n3["先执行 validateSanitizeAndTranformInputItems(account.getCurrency(), externalChargesJson)，将结果绑… · InvoiceResource.java 609"]
    n2 --> n3
    n4["先执行 toLocalDateDefaultToday(account, requestedDateTimeString, callContext)，将结果绑定到 requeste… · InvoiceResource.java 612"]
    n3 --> n4
    n5["invoiceApi.insertExternalCharges() · InvoiceResource.java 613"]
    n4 --> n5
    n6["证据边界 到调用点 · receiver_source_missing"]
    n5 -.-> n6
    n7["调用结果保存到 createdExternalCharges"]
    n5 --> n7
    n8["HTTP 200 OK · InvoiceResource.java 619"]
    n7 -->|"后续到达该返回时"| n8
    end
```

- `repo.qa.ee7f94d8c9e4f09e5e11` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（rule 613、entry 595、context-1 608、context-2 609、context-3 612）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（入口声明 595、实际调用 613、同方法后续返回 619）。

#### F083

**`InvoicePaymentResource.createChargeback`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → InvoicePaymentResource.createChargeback · InvoicePaymentResource.java 261"]
    n2["先执行 paymentApi.getPayment(paymentId, false, false, Collections.emptyList(), callContextNoA… · InvoicePaymentResource.java 273"]
    n1 --> n2
    n3["先执行 accountUserApi.getAccountById(payment.getAccountId(), callContextNoAccountId)，将结果绑定到 a… · InvoicePaymentResource.java 274"]
    n2 --> n3
    n4["先执行 context.createCallContextWithAccountId(account.getId(), createdBy, reason, comment, re… · InvoicePaymentResource.java 275"]
    n3 --> n4
    n5["invoicePaymentApi.createChargebackForInvoicePayment() · InvoicePaymentResource.java 278–286"]
    n4 --> n5
    n6["证据边界 到调用点 · receiver_source_missing"]
    n5 -.-> n6
    n7["返回 uriBuilder.buildResponse(uriInfo, InvoicePaymentResource.class, #34;getInvoicePa… · InvoicePaymentResource.java 287"]
    n5 -->|"后续到达该返回时"| n7
    end
```

- `repo.qa.00380e59616928ff2b3e` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java`（rule 278–286、entry 261、context-1 273、context-2 274、context-3 275）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java`（入口声明 261、实际调用 278–286、同方法后续返回 287）。

#### F084

**`InvoiceResource.createTaxItems`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → InvoiceResource.createTaxItems · InvoiceResource.java 630"]
    n2["先执行 accountUserApi.getAccountById(accountId, callContext)，将结果绑定到 account。 · InvoiceResource.java 646"]
    n1 --> n2
    n3["先执行 validateSanitizeAndTranformInputItems(account.getCurrency(), taxItemJson)，将结果绑定到 sanit… · InvoiceResource.java 647"]
    n2 --> n3
    n4["先执行 toLocalDateDefaultToday(account, requestedDateTimeString, callContext)，将结果绑定到 requeste… · InvoiceResource.java 649"]
    n3 --> n4
    n5["invoiceApi.insertTaxItems() · InvoiceResource.java 650"]
    n4 --> n5
    n6["证据边界 到调用点 · receiver_source_missing"]
    n5 -.-> n6
    n7["调用结果保存到 createdTaxItems"]
    n5 --> n7
    n8["HTTP 200 OK · InvoiceResource.java 656"]
    n7 -->|"后续到达该返回时"| n8
    end
    subgraph d ["设计题的现状与提议"]
    n9["已有行为 · POST 请求 → InvoiceResource.createTaxItems · InvoiceResource.java 630"]
    n10["已有调用 · invoiceApi.insertTaxItems() · InvoiceResource.java 650"]
    n9 --> n10
    n11["证据边界 到调用点 · receiver_source_missing"]
    n10 -.-> n11
    n12["调用结果保存到 createdTaxItems"]
    n10 --> n12
    n13["HTTP 200 OK · InvoiceResource.java 656"]
    n12 -->|"后续到达该返回时"| n13
    n14["拟议改动 · 生成可比对的对账结果"]
    n10 -.->|"设计推导"| n14
    n15["拟议验收 T1 · 结果区分正常总计、允许的差额与缺失明细，保留输入值。"]
    n14 --> n15
    end
```

- `repo.qa.f3e716df687b4fbabcbd` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（rule 650、entry 630、context-1 646、context-2 647、context-3 649）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（入口声明 630、实际调用 650、同方法后续返回 656）。
- `repo.qa.54d3b8de26215b2008b0` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（rule 650、entry 630）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（入口声明 630、实际调用 650、同方法后续返回 656）。
  拟议改动。从 `InvoiceResource.createTaxItems` 调用 insertTaxItems 的边界接入。按稳定业务维度归集明细，从同一版本计算总计与差额。在写入或响应前报告不一致，缺失明细和零值分别记录。
  - T1。通过 `InvoiceResource.createTaxItems` 覆盖 `id`, `requestedDate`, `sanitizedTaxItemsJson`, `autoCommit`，执行以下用例。分别构造明细相符、舍入边界和缺失明细的样例。 预期。结果区分正常总计、允许的差额与缺失明细，保留输入值。

#### F085

**`InvoiceResource.deleteCBA`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["DELETE 请求 → InvoiceResource.deleteCBA · InvoiceResource.java 513"]
    n2["先执行 context.createCallContextWithAccountId(accountId, createdBy, reason, comment, request)… · InvoiceResource.java 520"]
    n1 --> n2
    n3["先执行 accountUserApi.getAccountById(accountId, callContext)，将结果绑定到 account。 · InvoiceResource.java 522"]
    n2 --> n3
    n4["invoiceApi.deleteCBA() · InvoiceResource.java 524"]
    n3 --> n4
    n5["证据边界 到调用点 · receiver_source_missing"]
    n4 -.-> n5
    n6["HTTP 204 NO_CONTENT · InvoiceResource.java 526"]
    n4 -->|"后续到达该返回时"| n6
    end
    subgraph d ["设计题的现状与提议"]
    n7["已有行为 · DELETE 请求 → InvoiceResource.deleteCBA · InvoiceResource.java 513"]
    n8["已有调用 · invoiceApi.deleteCBA() · InvoiceResource.java 524"]
    n7 --> n8
    n9["证据边界 到调用点 · receiver_source_missing"]
    n8 -.-> n9
    n10["HTTP 204 NO_CONTENT · InvoiceResource.java 526"]
    n8 -->|"后续到达该返回时"| n10
    n11["拟议改动 · 先比对预期版本或状态"]
    n8 -.->|"设计推导"| n11
    n12["拟议验收 T1 · 第一个成功修改使另一个请求的前置条件过期，过期请求没有写入。"]
    n11 --> n12
    end
```

- `repo.qa.478ca0b6c8417d5ea3b5` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（rule 524、entry 513、context-1 520、context-2 522）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（入口声明 513、实际调用 524、同方法后续返回 526）。
- `repo.qa.65befe6568f28cc8f90a` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（rule 524、entry 513）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（入口声明 513、实际调用 524、同方法后续返回 526）。
  拟议改动。从 `InvoiceResource.deleteCBA` 调用 deleteCBA 的边界接入。把预期状态作为显式前置条件，在拥有变更权限的服务事务中原子比较后再写入。冲突返回当前版本和稳定错误码。
  - T1。通过 `InvoiceResource.deleteCBA` 覆盖 `id`, `invoiceId`, `invoiceItemId`，执行以下用例。两个客户端读取同一状态后并发修改。 预期。第一个成功修改使另一个请求的前置条件过期，过期请求没有写入。

#### F086

**`InvoiceResource.commitInvoice`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["PUT 请求 → InvoiceResource.commitInvoice · InvoiceResource.java 1079"]
    n2["先执行 context.createCallContextNoAccountId(createdBy, reason, comment, request)，将结果绑定到 callC… · InvoiceResource.java 1086"]
    n1 --> n2
    n3["invoiceApi.commitInvoice() · InvoiceResource.java 1087"]
    n2 --> n3
    n4["静态目标 DefaultInvoiceUserApi.commitInvoice · DefaultInvoiceUserApi.java 691"]
    n3 -.-> n4
    n5["HTTP 204 NO_CONTENT · InvoiceResource.java 1088"]
    n3 -->|"后续到达该返回时"| n5
    end
    subgraph d ["设计题的现状与提议"]
    n6["已有行为 · PUT 请求 → InvoiceResource.commitInvoice · InvoiceResource.java 1079"]
    n7["已有调用 · invoiceApi.commitInvoice() · InvoiceResource.java 1087"]
    n6 --> n7
    n8["静态目标 DefaultInvoiceUserApi.commitInvoice · DefaultInvoiceUserApi.java 691"]
    n7 -.-> n8
    n9["HTTP 204 NO_CONTENT · InvoiceResource.java 1088"]
    n7 -->|"后续到达该返回时"| n9
    n10["拟议改动 · 以关联标识记录业务审计"]
    n7 -.->|"设计推导"| n10
    n11["拟议验收 T1 · 成功操作可通过业务标识查到相关审计字段，失败操作没有成功记录。"]
    n10 --> n11
    end
```

- `repo.qa.92642fcb4415305997d9` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（rule 1087、entry 1079、context-1 1086）。`invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（call-target 691）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（入口声明 1079、实际调用 1087、同方法后续返回 1088）。`invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（静态目标声明 691）。
- `repo.qa.b66c19938b3e1907ee51` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（rule 1087、entry 1079）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（入口声明 1079、实际调用 1087、同方法后续返回 1088）。`invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（静态目标声明 691）。
  拟议改动。从 `InvoiceResource.commitInvoice` 调用 commitInvoice 的边界接入。为变更生成关联标识，在业务变更提交处由已核验的实体写入最少必要审计字段。按原实体权限提供查询。
  - T1。通过 `InvoiceResource.commitInvoice` 覆盖 `invoiceId`，执行以下用例。提交一次成功操作并让另一次操作在提交前失败。 预期。成功操作可通过业务标识查到相关审计字段，失败操作没有成功记录。

#### F087

**`InvoiceResource.voidInvoice`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["PUT 请求 → InvoiceResource.voidInvoice · InvoiceResource.java 1100"]
    n2["先执行 context.createCallContextNoAccountId(createdBy, reason, comment, request)，将结果绑定到 callC… · InvoiceResource.java 1107"]
    n1 --> n2
    n3["invoiceApi.voidInvoice() · InvoiceResource.java 1108"]
    n2 --> n3
    n4["静态目标 DefaultInvoiceUserApi.voidInvoice · DefaultInvoiceUserApi.java 774"]
    n3 -.-> n4
    n5["HTTP 204 NO_CONTENT · InvoiceResource.java 1109"]
    n3 -->|"后续到达该返回时"| n5
    end
```

- `repo.qa.a6baacb4fb283e37caec` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（rule 1108、entry 1100、context-1 1107）。`invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（call-target 774）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（入口声明 1100、实际调用 1108、同方法后续返回 1109）。`invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（静态目标声明 774）。

#### F088

**`InvoiceResource.createInstantPayment`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → InvoiceResource.createInstantPayment · InvoiceResource.java 716"]
    n2["先执行 context.createCallContextNoAccountId(createdBy, reason, comment, request)，将结果绑定到 callC… · InvoiceResource.java 731"]
    n1 --> n2
    n3["先执行 accountUserApi.getAccountById(payment.getAccountId(), callContext)，将结果绑定到 account。 · InvoiceResource.java 733"]
    n2 --> n3
    n4["先执行 createControlPluginApiPaymentOptions(externalPayment, paymentControlPluginNames)，将结果绑定… · InvoiceResource.java 737"]
    n3 --> n4
    n5["createPurchaseForInvoice() · InvoiceResource.java 738–739"]
    n4 --> n5
    n6["静态目标 JaxRsResourceBase.createPurchaseForInvoice · JaxRsResourceBase.java 562"]
    n5 -.-> n6
    n7["已引用的下游语句 invoicePaymentApi.createPurchaseForInvoicePayment() · JaxRsResourceBase.java 572"]
    n6 -.-> n7
    n8["调用结果保存到 result"]
    n5 --> n8
    n9["HTTP 204 NO_CONTENT · InvoiceResource.java 740–742"]
    n8 -->|"后续到达该返回时"| n9
    end
```

- `repo.qa.2fe517730646721589c6` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（rule 738–739、entry 716、context-1 731、context-2 733、context-3 737）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 562、downstream 572）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（入口声明 716、实际调用 738–739、同方法后续返回 740–742）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（静态目标声明 562）。

#### F089

**`InvoiceItemResource.getInvoiceItemAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → InvoiceItemResource.getInvoiceItemAuditLogsWithHistory · InvoiceItemResource.java 101"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · InvoiceItemResource.java 103"]
    n1 --> n2
    n3["invoiceApi.getInvoiceItemAuditLogsWithHistoryForId() · InvoiceItemResource.java 104"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · InvoiceItemResource.java 105"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.8982b85031a952dbcd61` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java`（rule 104、entry 101、context-1 103）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java`（入口声明 101、实际调用 104、同方法后续返回 105）。

#### F090

**`InvoicePaymentResource.getInvoicePaymentAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → InvoicePaymentResource.getInvoicePaymentAuditLogsWithHistory · InvoicePaymentResource.java 161"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · InvoicePaymentResource.java 163"]
    n1 --> n2
    n3["invoiceApi.getInvoicePaymentAuditLogsWithHistoryForId() · InvoicePaymentResource.java 164"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · InvoicePaymentResource.java 165"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.f63793b3e9b6bc52fb1e` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java`（rule 164、entry 161、context-1 163）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java`（入口声明 161、实际调用 164、同方法后续返回 165）。

#### F091

**`InvoiceResource.getInvoiceAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → InvoiceResource.getInvoiceAuditLogsWithHistory · InvoiceResource.java 239"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · InvoiceResource.java 241"]
    n1 --> n2
    n3["invoiceApi.getInvoiceAuditLogsWithHistoryForId() · InvoiceResource.java 242"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · InvoiceResource.java 243"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.6508a9a4656b781abc24` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（rule 242、entry 239、context-1 241）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（入口声明 239、实际调用 242、同方法后续返回 243）。

#### F092

**`InvoiceListener.handleChildrenInvoiceCreationEvent`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["InvoiceCreationInternalEvent 事件 → InvoiceListener.handleChildrenInvoiceCreationEvent · InvoiceListener.java 311"]
    n2["handleEvent() · InvoiceListener.java 312"]
    n1 --> n2
    n3["静态目标 InvoiceListener.handleEvent · InvoiceListener.java 260"]
    n2 -.-> n3
    n4["处理器完成该调用 · 返回类型 void"]
    n2 --> n4
    end
    subgraph d ["设计题的现状与提议"]
    n5["已有行为 · InvoiceCreationInternalEvent 事件 → InvoiceListener.handleChildrenInvoiceCreationEvent · InvoiceListener.java 311"]
    n6["已有调用 · handleEvent() · InvoiceListener.java 312"]
    n5 --> n6
    n7["静态目标 InvoiceListener.handleEvent · InvoiceListener.java 260"]
    n6 -.-> n7
    n8["处理器完成该调用 · 返回类型 void"]
    n6 --> n8
    n9["拟议改动 · 稳定业务顺序与重放规则"]
    n6 -.->|"设计推导"| n9
    n10["拟议验收 T1 · 同对象按规则合并或去重，另一对象独立处理。"]
    n9 --> n10
    end
```

- `repo.qa.8be797803d62364d8a12` · **业务问答**。原记录源码位置 `invoice/src/main/java/org/killbill/billing/invoice/InvoiceListener.java`（rule 312、entry 311、call-target 260）。
  图中核对位置 `invoice/src/main/java/org/killbill/billing/invoice/InvoiceListener.java`（入口声明 311、实际调用 312、静态目标声明 260）。
- `repo.qa.946e33f1ba346e3f004e` · **架构设计**。原记录源码位置 `invoice/src/main/java/org/killbill/billing/invoice/InvoiceListener.java`（rule 312、entry 311）。
  图中核对位置 `invoice/src/main/java/org/killbill/billing/invoice/InvoiceListener.java`（入口声明 311、实际调用 312、静态目标声明 260）。
  拟议改动。从 `InvoiceListener.handleChildrenInvoiceCreationEvent` 调用 handleEvent 的边界接入。在事件接收与业务调用之间以业务键保存已处理序号或窗口记录，再在同一一致性边界决定忽略、合并或调用。
  - T1。通过 `InvoiceListener.handleChildrenInvoiceCreationEvent` 覆盖 `event`，执行以下用例。对同一对象交错发送新旧事件并重放一条，同时发送另一对象的事件。 预期。同对象按规则合并或去重，另一对象独立处理。

#### F093

**`CreditResource.getCredit`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → CreditResource.getCredit · CreditResource.java 105"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · CreditResource.java 107"]
    n1 --> n2
    n3["invoiceUserApi.getCreditById() · CreditResource.java 108"]
    n2 --> n3
    n4["静态目标 DefaultInvoiceUserApi.getCreditById · DefaultInvoiceUserApi.java 379"]
    n3 -.-> n4
    n5["调用结果保存到 credit"]
    n3 --> n5
    n6["HTTP 200 OK · CreditResource.java 110"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.1d5e311b25a33add3a67` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CreditResource.java`（rule 108、entry 105、context-1 107）。`invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（call-target 379）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CreditResource.java`（入口声明 105、实际调用 108、同方法后续返回 110）。`invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（静态目标声明 379）。

#### F094

**`InvoiceItemResource.getCustomFields`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → InvoiceItemResource.getCustomFields · InvoiceItemResource.java 116"]
    n2["super.getCustomFields() · InvoiceItemResource.java 119"]
    n1 --> n2
    n3["静态目标 JaxRsResourceBase.getCustomFields · JaxRsResourceBase.java 245"]
    n2 -.-> n3
    n4["已引用的下游语句 final List#60;CustomField#62; fields = customFieldUserApi.getCustomFieldsFo… · JaxRsResourceBase.java 246"]
    n3 -.-> n4
    n5["直接返回调用结果 · InvoiceItemResource.java 119"]
    n2 --> n5
    end
```

- `repo.qa.93c5e1a7f57fe937685b` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java`（rule 119、entry 116、object-scope-1 235–238）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 245、downstream 246）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java`（入口声明 116、实际调用 119、直接返回 119）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（静态目标声明 245）。

#### F095

**`InvoicePaymentResource.getCustomFields`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → InvoicePaymentResource.getCustomFields · InvoicePaymentResource.java 393"]
    n2["super.getCustomFields() · InvoicePaymentResource.java 396"]
    n1 --> n2
    n3["静态目标 JaxRsResourceBase.getCustomFields · JaxRsResourceBase.java 245"]
    n2 -.-> n3
    n4["已引用的下游语句 final List#60;CustomField#62; fields = customFieldUserApi.getCustomFieldsFo… · JaxRsResourceBase.java 246"]
    n3 -.-> n4
    n5["直接返回调用结果 · InvoicePaymentResource.java 396"]
    n2 --> n5
    end
```

- `repo.qa.4ae3bd4bcab9bf47d869` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java`（rule 396、entry 393、object-scope-1 510–513）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 245、downstream 246）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java`（入口声明 393、实际调用 396、直接返回 396）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（静态目标声明 245）。

#### F096

**`InvoiceResource.getInvoiceByNumber`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → InvoiceResource.getInvoiceByNumber · InvoiceResource.java 254"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · InvoiceResource.java 258"]
    n1 --> n2
    n3["invoiceApi.getInvoiceByNumber() · InvoiceResource.java 259"]
    n2 --> n3
    n4["静态目标 DefaultInvoiceUserApi.getInvoiceByNumber · DefaultInvoiceUserApi.java 252"]
    n3 -.-> n4
    n5["调用结果保存到 invoice"]
    n3 --> n5
    n6["返回 buildGetInvoiceWithItemResponse(invoice, withChildrenItems, auditMode, tenant… · InvoiceResource.java 261"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.5b7e3b355e3910ec5339` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（rule 259、entry 254、context-1 258）。`invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（call-target 252）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（入口声明 254、实际调用 259、同方法后续返回 261）。`invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（静态目标声明 252）。

#### F097

**`InvoiceItemResource.createInvoiceItemCustomFields`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → InvoiceItemResource.createInvoiceItemCustomFields · InvoiceItemResource.java 130"]
    n2["super.createCustomFields() · InvoiceItemResource.java 137–138"]
    n1 --> n2
    n3["静态目标 JaxRsResourceBase.createCustomFields · JaxRsResourceBase.java 261"]
    n2 -.-> n3
    n4["已引用的下游语句 customFieldUserApi.addCustomFields() · JaxRsResourceBase.java 273"]
    n3 -.-> n4
    n5["直接返回调用结果 · InvoiceItemResource.java 137–138"]
    n2 --> n5
    end
```

- `repo.qa.def648ef1ce9b326dd19` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java`（rule 137–138、entry 130）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 261、downstream 273）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java`（入口声明 130、实际调用 137–138、直接返回 137–138）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（静态目标声明 261）。

#### F098

**`InvoiceResource.getInvoiceByItemId`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → InvoiceResource.getInvoiceByItemId · InvoiceResource.java 272"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · InvoiceResource.java 276"]
    n1 --> n2
    n3["invoiceApi.getInvoiceByInvoiceItem() · InvoiceResource.java 277"]
    n2 --> n3
    n4["静态目标 DefaultInvoiceUserApi.getInvoiceByInvoiceItem · DefaultInvoiceUserApi.java 262"]
    n3 -.-> n4
    n5["调用结果保存到 invoice"]
    n3 --> n5
    n6["返回 buildGetInvoiceWithItemResponse(invoice, withChildrenItems, auditMode, tenant… · InvoiceResource.java 279"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.2cb12d91f01626852e3f` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（rule 277、entry 272、context-1 276）。`invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（call-target 262）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（入口声明 272、实际调用 277、同方法后续返回 279）。`invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（静态目标声明 262）。

#### F099

**`InvoiceItemResource.deleteInvoiceItemCustomFields`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["DELETE 请求 → InvoiceItemResource.deleteInvoiceItemCustomFields · InvoiceItemResource.java 169"]
    n2["super.deleteCustomFields() · InvoiceItemResource.java 175–176"]
    n1 --> n2
    n3["静态目标 JaxRsResourceBase.deleteCustomFields · JaxRsResourceBase.java 298"]
    n2 -.-> n3
    n4["已引用的下游语句 customFieldUserApi.removeCustomFields() · JaxRsResourceBase.java 317"]
    n3 -.-> n4
    n5["直接返回调用结果 · InvoiceItemResource.java 175–176"]
    n2 --> n5
    end
```

- `repo.qa.3df649b7dad561d3330e` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java`（rule 175–176、entry 169）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 298、downstream 317）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java`（入口声明 169、实际调用 175–176、直接返回 175–176）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（静态目标声明 298）。

#### F100

**`InvoiceResource.getInvoiceAsHTML`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → InvoiceResource.getInvoiceAsHTML · InvoiceResource.java 290"]
    n2["invoiceApi.getInvoiceAsHTML() · InvoiceResource.java 292"]
    n1 --> n2
    n3["证据边界 到调用点 · receiver_source_missing"]
    n2 -.-> n3
    n4["直接返回调用结果 · InvoiceResource.java 292"]
    n2 --> n4
    end
```

- `repo.qa.dc03f4beaaf7d5787976` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（rule 292、entry 290）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（入口声明 290、实际调用 292、直接返回 292）。

#### F101

**`InvoiceItemResource.getTags`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → InvoiceItemResource.getTags · InvoiceItemResource.java 187"]
    n2["先执行 context.createTenantContextWithAccountId(accountId, request)，将结果绑定到 tenantContext。 · InvoiceItemResource.java 192"]
    n1 --> n2
    n3["先执行 accountUserApi.getAccountById(accountId, tenantContext)，将结果绑定到 account。 · InvoiceItemResource.java 193"]
    n2 --> n3
    n4["super.getTags() · InvoiceItemResource.java 195"]
    n3 --> n4
    n5["静态目标 JaxRsResourceBase.getTags · JaxRsResourceBase.java 201"]
    n4 -.-> n5
    n6["已引用的下游语句 final List#60;Tag#62; tags = tagUserApi.getTagsForObject(taggedObjectId, ge… · JaxRsResourceBase.java 202"]
    n5 -.-> n6
    n7["直接返回调用结果 · InvoiceItemResource.java 195"]
    n4 --> n7
    end
```

- `repo.qa.abd0279bf397f1f02f36` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java`（rule 195、entry 187、context-1 192、context-2 193、object-scope-1 235–238）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 201、downstream 202）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java`（入口声明 187、实际调用 195、直接返回 195）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（静态目标声明 201）。

#### F102

**`InvoicePaymentResource.getInvoicePayment`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → InvoicePaymentResource.getInvoicePayment · InvoicePaymentResource.java 132"]
    n2["先执行 extractPluginProperties(pluginPropertiesString)，将结果绑定到 pluginProperties。 · InvoicePaymentResource.java 139"]
    n1 --> n2
    n3["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · InvoicePaymentResource.java 140"]
    n2 --> n3
    n4["paymentApi.getPayment() · InvoicePaymentResource.java 141"]
    n3 --> n4
    n5["证据边界 到调用点 · receiver_source_missing"]
    n4 -.-> n5
    n6["调用结果保存到 payment"]
    n4 --> n6
    n7["HTTP 200 OK · InvoicePaymentResource.java 151"]
    n6 -->|"后续到达该返回时"| n7
    end
```

- `repo.qa.5e03fee6b26df65846e8` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java`（rule 141、entry 132、context-1 139、context-2 140）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java`（入口声明 132、实际调用 141、同方法后续返回 151）。

#### F103

**`InvoiceResource.getCustomFields`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → InvoiceResource.getCustomFields · InvoiceResource.java 954"]
    n2["super.getCustomFields() · InvoiceResource.java 957"]
    n1 --> n2
    n3["静态目标 JaxRsResourceBase.getCustomFields · JaxRsResourceBase.java 245"]
    n2 -.-> n3
    n4["已引用的下游语句 final List#60;CustomField#62; fields = customFieldUserApi.getCustomFieldsFo… · JaxRsResourceBase.java 246"]
    n3 -.-> n4
    n5["直接返回调用结果 · InvoiceResource.java 957"]
    n2 --> n5
    end
```

- `repo.qa.35c356ee5906ed87125b` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（rule 957、entry 954、object-scope-1 1112–1115）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 245、downstream 246）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（入口声明 954、实际调用 957、直接返回 957）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（静态目标声明 245）。

#### F104

**`InvoiceItemResource.createInvoiceItemTags`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → InvoiceItemResource.createInvoiceItemTags · InvoiceItemResource.java 206"]
    n2["super.createTags() · InvoiceItemResource.java 213–214"]
    n1 --> n2
    n3["静态目标 JaxRsResourceBase.createTags · JaxRsResourceBase.java 224"]
    n2 -.-> n3
    n4["已引用的下游语句 tagUserApi.addTags() · JaxRsResourceBase.java 229"]
    n3 -.-> n4
    n5["直接返回调用结果 · InvoiceItemResource.java 213–214"]
    n2 --> n5
    end
```

- `repo.qa.ed0572051d832cb94557` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java`（rule 213–214、entry 206、object-scope-1 235–238）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 224、downstream 229）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java`（入口声明 206、实际调用 213–214、直接返回 213–214）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（静态目标声明 224）。

#### F105

**`InvoicePaymentResource.getTags`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → InvoicePaymentResource.getTags · InvoicePaymentResource.java 462"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · InvoicePaymentResource.java 468"]
    n1 --> n2
    n3["先执行 paymentApi.getPayment(paymentId, false, false, pluginProperties, tenantContext)，将结果绑定到… · InvoicePaymentResource.java 469"]
    n2 --> n3
    n4["super.getTags() · InvoicePaymentResource.java 470"]
    n3 --> n4
    n5["静态目标 JaxRsResourceBase.getTags · JaxRsResourceBase.java 201"]
    n4 -.-> n5
    n6["已引用的下游语句 final List#60;Tag#62; tags = tagUserApi.getTagsForObject(taggedObjectId, ge… · JaxRsResourceBase.java 202"]
    n5 -.-> n6
    n7["直接返回调用结果 · InvoicePaymentResource.java 470"]
    n4 --> n7
    end
```

- `repo.qa.1cc59106a3cd3f94f4c6` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java`（rule 470、entry 462、context-1 468、context-2 469、object-scope-1 510–513）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 201、downstream 202）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java`（入口声明 462、实际调用 470、直接返回 470）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（静态目标声明 201）。

#### F106

**`InvoiceItemResource.deleteInvoiceItemTags`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["DELETE 请求 → InvoiceItemResource.deleteInvoiceItemTags · InvoiceItemResource.java 225"]
    n2["super.deleteTags() · InvoiceItemResource.java 231–232"]
    n1 --> n2
    n3["静态目标 JaxRsResourceBase.deleteTags · JaxRsResourceBase.java 238"]
    n2 -.-> n3
    n4["已引用的下游语句 tagUserApi.removeTags() · JaxRsResourceBase.java 241"]
    n3 -.-> n4
    n5["直接返回调用结果 · InvoiceItemResource.java 231–232"]
    n2 --> n5
    end
```

- `repo.qa.67b3a246c5765b989c89` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java`（rule 231–232、entry 225、object-scope-1 235–238）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 238、downstream 241）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceItemResource.java`（入口声明 225、实际调用 231–232、直接返回 231–232）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（静态目标声明 238）。

#### F107

**`InvoicePaymentResource.createInvoicePaymentTags`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → InvoicePaymentResource.createInvoicePaymentTags · InvoicePaymentResource.java 481"]
    n2["super.createTags() · InvoicePaymentResource.java 488–489"]
    n1 --> n2
    n3["静态目标 JaxRsResourceBase.createTags · JaxRsResourceBase.java 224"]
    n2 -.-> n3
    n4["已引用的下游语句 tagUserApi.addTags() · JaxRsResourceBase.java 229"]
    n3 -.-> n4
    n5["直接返回调用结果 · InvoicePaymentResource.java 488–489"]
    n2 --> n5
    end
```

- `repo.qa.b270faf2836efbfae78f` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java`（rule 488–489、entry 481、object-scope-1 510–513）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（call-target 224、downstream 229）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoicePaymentResource.java`（入口声明 481、实际调用 488–489、直接返回 488–489）。`jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/JaxRsResourceBase.java`（静态目标声明 224）。

#### F108

**`InvoiceResource.getInvoice`**

```mermaid
flowchart TD
    subgraph d ["设计题的现状与提议"]
    n1["已有行为 · GET 请求 → InvoiceResource.getInvoiceByNumber · InvoiceResource.java 254"]
    n2["已有调用 · invoiceApi.getInvoiceByNumber() · InvoiceResource.java 259"]
    n1 --> n2
    n3["静态目标 DefaultInvoiceUserApi.getInvoiceByNumber · DefaultInvoiceUserApi.java 252"]
    n2 -.-> n3
    n4["调用结果保存到 invoice"]
    n2 --> n4
    n5["返回 buildGetInvoiceWithItemResponse(invoice, withChildrenItems, auditMode, tenant… · InvoiceResource.java 261"]
    n4 -->|"后续到达该返回时"| n5
    n6["已有声明 · HTTP 404 · InvoiceResource.java 252–253"]
    n1 -.->|"接口公开错误契约"| n6
    n7["已有变体 · InvoiceResource.getInvoice → getInvoice() · InvoiceResource.java 194–199"]
    n7 -.->|"同一规则的变体"| n2
    n8["拟议改动 · 成功命中时追加可选查询元数据"]
    n2 -.->|"设计推导"| n8
    n9["拟议验收 T1 · 默认响应保留原结构。启用后，命中时返回原数据及 FOUND。依赖失败的状态码和错误体沿用原响应。"]
    n8 --> n9
    n10["拟议验收 T2 · 沿用原未找到错误的状态码和错误体。"]
    n8 --> n10
    n11["拟议验收 T3 · 默认响应保留原结构。启用后，命中时返回原数据及 FOUND。依赖失败的状态码和错误体沿用原响应。"]
    n8 --> n11
    n12["拟议验收 T4 · 沿用原未找到错误的状态码和错误体。"]
    n8 --> n12
    end
```

- `repo.qa.ec6f77158e525dd1e494` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（rule 259、entry 254、lookup-flow 259–261、lookup-error-contract 252–253、variant-1 194–199）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（入口声明 254、实际调用 259、同方法后续返回 261）。`invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（静态目标声明 252）。
  拟议改动。从 `InvoiceResource.getInvoiceByNumber` 调用 getInvoiceByNumber 的边界接入。在成功响应组装处保留原响应数据，以 `invoice` 的命中结果生成元数据。`includeLookupMeta=true` 时返回原数据和 `lookupMeta.matchState=FOUND`。缺省响应保持原表示，原有异常和错误状态照常返回。
  - T1。通过 `InvoiceResource.getInvoiceByNumber` 覆盖 `invoiceNumber`，执行以下用例。分别在默认请求与 `includeLookupMeta=true` 下查询已有数据，再模拟依赖失败。 预期。默认响应保留原结构。启用后，命中时返回原数据及 `FOUND`。依赖失败的状态码和错误体沿用原响应。
  - T2。启用 `includeLookupMeta=true`，用一个不存在的标识执行查询。 预期。沿用原未找到错误的状态码和错误体。
  - T3。对同一个业务对象，先用 `InvoiceResource.getInvoiceByNumber` 的 `invoiceNumber`，再用 `InvoiceResource.getInvoice` 的 `invoiceId` 重跑上述用例。 预期。默认响应保留原结构。启用后，命中时返回原数据及 `FOUND`。依赖失败的状态码和错误体沿用原响应。
  - T4。`InvoiceResource.getInvoice` · 启用 `includeLookupMeta=true`，用一个不存在的标识执行查询。 预期。沿用原未找到错误的状态码和错误体。

#### F109

**`InvoiceResource.getPaymentsForInvoice`**

```mermaid
flowchart TD
    subgraph d ["设计题的现状与提议"]
    n1["已有行为 · GET 请求 → InvoiceResource.getPaymentsForInvoice · InvoiceResource.java 670"]
    n2{"已有判断 · (invoicePaymentIds.isEmpty()) · InvoiceResource.java 686–688"}
    n1 --> n2
    n3["已有结果 · HTTP 200，空列表 · InvoiceResource.java 687"]
    n2 -->|"成立"| n3
    n4["已有后续 · final List#60;Payment#62; payments = new ArrayList#60;#62;(); · InvoiceResource.java 690"]
    n2 -->|"不成立"| n4
    n5["拟议改动 · 可选返回 items 和结果计数"]
    n2 -.->|"设计推导"| n5
    n6["拟议验收 T1 · 两次都返回 200，响应体分别为 [] 和 {#34;items#34;:[],#34;returnedCount#34;:0}。"]
    n5 --> n6
    n7["拟议验收 T2 · 启用封装时数量等于 items 的长度且条目顺序一致。异常继续沿原错误路径传播。"]
    n5 --> n7
    end
```

- `repo.qa.d010baec8edb432b05e7` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（rule 686–688、entry-context 670–694）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（入口声明 670、原有规则分支 686–688、原分支结果 687、原分支后的语句 690）。
  拟议改动。在 `InvoiceResource.getPaymentsForInvoice` 完成查询及列表转换后统一构造成功响应，让提前返回的空结果也经过此响应构造。`includeCount=true` 时以最终列表的长度填充 `returnedCount`。缺省或为 `false` 时直接序列化列表。
  - T1。分别用缺省参数和 `includeCount=true` 请求空结果。 预期。两次都返回 200，响应体分别为 `[]` 和 `{"items":[],"returnedCount":0}`。
  - T2。查询至少一条结果，再模拟查询依赖抛出异常。 预期。启用封装时数量等于 `items` 的长度且条目顺序一致。异常继续沿原错误路径传播。

#### F110

**`InvoiceResource.getInvoices`**

```mermaid
flowchart TD
    subgraph d ["设计题的现状与提议"]
    n1["已有行为 · GET 请求 → InvoiceResource.getInvoices · InvoiceResource.java 323"]
    n2["已有调用 · invoiceApi.getInvoices() · InvoiceResource.java 328"]
    n1 --> n2
    n3["静态目标 DefaultInvoiceUserApi.getInvoices · DefaultInvoiceUserApi.java 202"]
    n2 -.-> n3
    n4["调用结果保存到 invoices"]
    n2 --> n4
    n5["返回 buildInvoicesStreamingPaginationResponse(invoices, nextPageUri, auditMode, te… · InvoiceResource.java 331"]
    n4 -->|"后续到达该返回时"| n5
    n6["拟议改动 · 增加兼容的分页与继续读取机制"]
    n2 -.->|"设计推导"| n6
    n7["拟议验收 T1 · 后续页维持既定边界，范围不匹配的游标被拒绝。"]
    n6 --> n7
    end
```

- `repo.qa.ffc1d6673d27e9a71117` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（rule 328、entry 323）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/InvoiceResource.java`（入口声明 323、实际调用 328、同方法后续返回 331）。`invoice/src/main/java/org/killbill/billing/invoice/api/user/DefaultInvoiceUserApi.java`（静态目标声明 202）。
  拟议改动。从 `InvoiceResource.getInvoices` 调用 getInvoices 的边界接入。游标签入作用域、查询指纹和快照边界，在数据访问层用唯一键补齐排序。校验游标后继续已有查询。
  - T1。通过 `InvoiceResource.getInvoices` 覆盖 `offset`, `limit`，执行以下用例。第一页后插入同一范围的新记录，再使用改过范围的游标。 预期。后续页维持既定边界，范围不匹配的游标被拒绝。

### 标签与自定义字段

#### F111

**`CustomFieldResource.getCustomFieldAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → CustomFieldResource.getCustomFieldAuditLogsWithHistory · CustomFieldResource.java 200"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · CustomFieldResource.java 202"]
    n1 --> n2
    n3["customFieldUserApi.getCustomFieldAuditLogsWithHistoryForId() · CustomFieldResource.java 203"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · CustomFieldResource.java 204"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.77b35d463a8548b62f8c` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CustomFieldResource.java`（rule 203、entry 200、context-1 202）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CustomFieldResource.java`（入口声明 200、实际调用 203、同方法后续返回 204）。

#### F112

**`TagDefinitionResource.getTagDefinitionAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → TagDefinitionResource.getTagDefinitionAuditLogsWithHistory · TagDefinitionResource.java 177"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · TagDefinitionResource.java 179"]
    n1 --> n2
    n3["tagUserApi.getTagDefinitionAuditLogsWithHistoryForId() · TagDefinitionResource.java 180"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · TagDefinitionResource.java 181"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.3248bbf1b969316260be` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagDefinitionResource.java`（rule 180、entry 177、context-1 179）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagDefinitionResource.java`（入口声明 177、实际调用 180、同方法后续返回 181）。

#### F113

**`TagResource.getTagAuditLogsWithHistory`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → TagResource.getTagAuditLogsWithHistory · TagResource.java 156"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · TagResource.java 158"]
    n1 --> n2
    n3["tagUserApi.getTagAuditLogsWithHistoryForId() · TagResource.java 159"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 auditLogWithHistory"]
    n3 --> n5
    n6["HTTP 200 OK · TagResource.java 160"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.da4b156f3fbba20b664b` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagResource.java`（rule 159、entry 156、context-1 158）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagResource.java`（入口声明 156、实际调用 159、同方法后续返回 160）。

#### F114

**`CustomFieldResource.getCustomFields`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → CustomFieldResource.getCustomFields · CustomFieldResource.java 98"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · CustomFieldResource.java 102"]
    n1 --> n2
    n3["customFieldUserApi.getCustomFields() · CustomFieldResource.java 103"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 customFields"]
    n3 --> n5
    n6["返回 buildStreamingPaginationResponse(customFields, customField -#62; { // TODO Reall… · CustomFieldResource.java 111–117"]
    n5 -->|"后续到达该返回时"| n6
    end
    subgraph d ["设计题的现状与提议"]
    n7["已有行为 · GET 请求 → CustomFieldResource.getCustomFields · CustomFieldResource.java 98"]
    n8["已有调用 · customFieldUserApi.getCustomFields() · CustomFieldResource.java 103"]
    n7 --> n8
    n9["证据边界 到调用点 · receiver_source_missing"]
    n8 -.-> n9
    n10["调用结果保存到 customFields"]
    n8 --> n10
    n11["返回 buildStreamingPaginationResponse(customFields, customField -#62; { // TODO Reall… · CustomFieldResource.java 111–117"]
    n10 -->|"后续到达该返回时"| n11
    n12["拟议改动 · 增加兼容的分页与继续读取机制"]
    n8 -.->|"设计推导"| n12
    n13["拟议验收 T1 · 后续页维持既定边界，范围不匹配的游标被拒绝。"]
    n12 --> n13
    end
```

- `repo.qa.d8e95a334b836d297fbb` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CustomFieldResource.java`（rule 103、entry 98、context-1 102）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CustomFieldResource.java`（入口声明 98、实际调用 103、同方法后续返回 111–117）。
- `repo.qa.85b0754f79559b4e472c` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CustomFieldResource.java`（rule 103、entry 98）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CustomFieldResource.java`（入口声明 98、实际调用 103、同方法后续返回 111–117）。
  拟议改动。从 `CustomFieldResource.getCustomFields` 调用 getCustomFields 的边界接入。游标签入作用域、查询指纹和快照边界，在数据访问层用唯一键补齐排序。校验游标后继续已有查询。
  - T1。通过 `CustomFieldResource.getCustomFields` 覆盖 `offset`, `limit`，执行以下用例。第一页后插入同一范围的新记录，再使用改过范围的游标。 预期。后续页维持既定边界，范围不匹配的游标被拒绝。

#### F115

**`TagDefinitionResource.getTagDefinitions`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → TagDefinitionResource.getTagDefinitions · TagDefinitionResource.java 98"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · TagDefinitionResource.java 100"]
    n1 --> n2
    n3["tagUserApi.getTagDefinitions() · TagDefinitionResource.java 101"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 tagDefinitions"]
    n3 --> n5
    n6["HTTP 200 OK · TagDefinitionResource.java 109"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.1370621d9ced35b9f4d6` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagDefinitionResource.java`（rule 101、entry 98、context-1 100）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagDefinitionResource.java`（入口声明 98、实际调用 101、同方法后续返回 109）。

#### F116

**`TagResource.getTags`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → TagResource.getTags · TagResource.java 96"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · TagResource.java 100"]
    n1 --> n2
    n3["tagUserApi.getTags() · TagResource.java 101"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 tags"]
    n3 --> n5
    n6["返回 buildTagsStreamingPaginationResponse(tags, nextPageUri, auditMode, tenantCont… · TagResource.java 108"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.49eacab8f2dc1b0cb4bf` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagResource.java`（rule 101、entry 96、context-1 100）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagResource.java`（入口声明 96、实际调用 101、同方法后续返回 108）。

#### F117

**`CustomFieldResource.searchCustomFields`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → CustomFieldResource.searchCustomFields · CustomFieldResource.java 169"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · CustomFieldResource.java 174"]
    n1 --> n2
    n3["customFieldUserApi.searchCustomFields() · CustomFieldResource.java 175"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 customFields"]
    n3 --> n5
    n6["返回 buildStreamingPaginationResponse(customFields, customField -#62; { // TODO Reall… · CustomFieldResource.java 182–188"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.88fce8b16725263d92dd` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CustomFieldResource.java`（rule 175、entry 169、context-1 174）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/CustomFieldResource.java`（入口声明 169、实际调用 175、同方法后续返回 182–188）。

#### F118

**`TagDefinitionResource.getTagDefinition`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → TagDefinitionResource.getTagDefinition · TagDefinitionResource.java 119"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · TagDefinitionResource.java 122"]
    n1 --> n2
    n3["tagUserApi.getTagDefinition() · TagDefinitionResource.java 123"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 tagDefinition"]
    n3 --> n5
    n6["HTTP 200 OK · TagDefinitionResource.java 126"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.4026e796acd309961d46` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagDefinitionResource.java`（rule 123、entry 119、context-1 122）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagDefinitionResource.java`（入口声明 119、实际调用 123、同方法后续返回 126）。

#### F119

**`TagResource.searchTags`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → TagResource.searchTags · TagResource.java 117"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · TagResource.java 122"]
    n1 --> n2
    n3["tagUserApi.searchTags() · TagResource.java 123"]
    n2 --> n3
    n4["证据边界 到调用点 · receiver_source_missing"]
    n3 -.-> n4
    n5["调用结果保存到 tags"]
    n3 --> n5
    n6["返回 buildTagsStreamingPaginationResponse(tags, nextPageUri, auditMode, tenantCont… · TagResource.java 130"]
    n5 -->|"后续到达该返回时"| n6
    end
```

- `repo.qa.4e46599ee64388108815` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagResource.java`（rule 123、entry 117、context-1 122）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagResource.java`（入口声明 117、实际调用 123、同方法后续返回 130）。

#### F120

**`TagDefinitionResource.createTagDefinition`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → TagDefinitionResource.createTagDefinition · TagDefinitionResource.java 136"]
    n2["tagUserApi.createTagDefinition() · TagDefinitionResource.java 150"]
    n1 --> n2
    n3["证据边界 到调用点 · receiver_source_missing"]
    n2 -.-> n3
    n4["调用结果保存到 createdTagDef"]
    n2 --> n4
    n5["返回 uriBuilder.buildResponse(uriInfo, TagDefinitionResource.class, #34;getTagDefinit… · TagDefinitionResource.java 151"]
    n4 -->|"后续到达该返回时"| n5
    end
```

- `repo.qa.f31e5d45877ecfb0c116` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagDefinitionResource.java`（rule 150、entry 136）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagDefinitionResource.java`（入口声明 136、实际调用 150、同方法后续返回 151）。

#### F121

**`TagDefinitionResource.deleteTagDefinition`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["DELETE 请求 → TagDefinitionResource.deleteTagDefinition · TagDefinitionResource.java 161"]
    n2["tagUserApi.deleteTagDefinition() · TagDefinitionResource.java 166"]
    n1 --> n2
    n3["证据边界 到调用点 · receiver_source_missing"]
    n2 -.-> n3
    n4["HTTP 204 NO_CONTENT · TagDefinitionResource.java 167"]
    n2 -->|"后续到达该返回时"| n4
    end
```

- `repo.qa.65f8e635d3bb0fd283cf` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagDefinitionResource.java`（rule 166、entry 161）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/TagDefinitionResource.java`（入口声明 161、实际调用 166、同方法后续返回 167）。

### 逾期配置与插件信息

#### F122

**`OverdueResource.uploadOverdueConfig`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["POST 请求 → OverdueResource.uploadOverdueConfigXmlOriginal · OverdueResource.java 139"]
    n2["先执行 context.createCallContextNoAccountId(createdBy, reason, comment, request)，将结果绑定到 callC… · OverdueResource.java 149"]
    n1 --> n2
    n3["overdueApi.uploadOverdueConfig() · OverdueResource.java 150"]
    n2 --> n3
    n4["静态目标 DefaultOverdueApi.uploadOverdueConfig · DefaultOverdueApi.java 67"]
    n3 -.-> n4
    n5["返回 uriBuilder.buildResponse(uriInfo, OverdueResource.class, null, null, request) · OverdueResource.java 151"]
    n3 -->|"后续到达该返回时"| n5
    end
    subgraph d ["设计题的现状与提议"]
    n6["已有行为 · POST 请求 → OverdueResource.uploadOverdueConfigXmlOriginal · OverdueResource.java 139"]
    n7["已有调用 · overdueApi.uploadOverdueConfig() · OverdueResource.java 150"]
    n6 --> n7
    n8["静态目标 DefaultOverdueApi.uploadOverdueConfig · DefaultOverdueApi.java 67"]
    n7 -.-> n8
    n9["返回 uriBuilder.buildResponse(uriInfo, OverdueResource.class, null, null, request) · OverdueResource.java 151"]
    n7 -->|"后续到达该返回时"| n9
    n10["已有变体 · OverdueResource.uploadOverdueConfigJson → uploadOverdueConfig() · OverdueResource.java 192"]
    n10 -.->|"同一规则的变体"| n7
    n11["拟议改动 · 先比对预期版本或状态"]
    n7 -.->|"设计推导"| n11
    n12["拟议验收 T1 · 第一个成功修改使另一个请求的前置条件过期，过期请求没有写入。"]
    n11 --> n12
    n13["拟议验收 T2 · 第一个成功修改使另一个请求的前置条件过期，过期请求没有写入。"]
    n11 --> n13
    end
```

- `repo.qa.288a3f00de97ba47d60c` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/OverdueResource.java`（rule 150、entry 139、context-1 149）。`overdue/src/main/java/org/killbill/billing/overdue/api/DefaultOverdueApi.java`（call-target 67）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/OverdueResource.java`（入口声明 139、实际调用 150、同方法后续返回 151）。`overdue/src/main/java/org/killbill/billing/overdue/api/DefaultOverdueApi.java`（静态目标声明 67）。
- `repo.qa.5e6e4b8a66cf3cb5de42` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/OverdueResource.java`（rule 150、entry 139、variant-1 192）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/OverdueResource.java`（入口声明 139、实际调用 150、同方法后续返回 151）。`overdue/src/main/java/org/killbill/billing/overdue/api/DefaultOverdueApi.java`（静态目标声明 67）。
  拟议改动。从 `OverdueResource.uploadOverdueConfigXmlOriginal` 调用 uploadOverdueConfig 的边界接入。把预期状态作为显式前置条件，在拥有变更权限的服务事务中原子比较后再写入。冲突返回当前版本和稳定错误码。
  - T1。通过 `OverdueResource.uploadOverdueConfigXmlOriginal` 覆盖 `overdueXML`，执行以下用例。两个客户端读取同一状态后并发修改。 预期。第一个成功修改使另一个请求的前置条件过期，过期请求没有写入。
  - T2。对同一个业务对象，先用 `OverdueResource.uploadOverdueConfigXmlOriginal` 的 `overdueXML`，再用 `OverdueResource.uploadOverdueConfigJson` 的 `overdueConfig` 重跑上述用例。 预期。第一个成功修改使另一个请求的前置条件过期，过期请求没有写入。

#### F123

**`OverdueResource.getOverdueConfig`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → OverdueResource.getOverdueConfigJson · OverdueResource.java 120"]
    n2["先执行 context.createTenantContextNoAccountId(request)，将结果绑定到 tenantContext。 · OverdueResource.java 121"]
    n1 --> n2
    n3["overdueApi.getOverdueConfig() · OverdueResource.java 122"]
    n2 --> n3
    n4["静态目标 DefaultOverdueApi.getOverdueConfig · DefaultOverdueApi.java 61"]
    n3 -.-> n4
    n5["调用结果保存到 overdueConfig"]
    n3 --> n5
    n6["HTTP 200 OK · OverdueResource.java 124"]
    n5 -->|"后续到达该返回时"| n6
    end
    subgraph d ["设计题的现状与提议"]
    n7["已有行为 · GET 请求 → OverdueResource.getOverdueConfigJson · OverdueResource.java 120"]
    n8["已有调用 · overdueApi.getOverdueConfig() · OverdueResource.java 122"]
    n7 --> n8
    n9["静态目标 DefaultOverdueApi.getOverdueConfig · DefaultOverdueApi.java 61"]
    n8 -.-> n9
    n10["调用结果保存到 overdueConfig"]
    n8 --> n10
    n11["HTTP 200 OK · OverdueResource.java 124"]
    n10 -->|"后续到达该返回时"| n11
    n12["已有变体 · OverdueResource.getOverdueConfigXmlOriginal → getOverdueConfig() · OverdueResource.java 100"]
    n12 -.->|"同一规则的变体"| n8
    n13["拟议改动 · 规范化成功数据并返回可选指纹"]
    n8 -.->|"设计推导"| n13
    n14["拟议验收 T1 · 仅重排时摘要相同，业务字段变化后摘要变化。"]
    n13 --> n14
    n15["拟议验收 T2 · 仅重排时摘要相同，业务字段变化后摘要变化。"]
    n13 --> n15
    end
```

- `repo.qa.503a17c2cb4bf179de0e` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/OverdueResource.java`（rule 122、entry 120、context-1 121）。`overdue/src/main/java/org/killbill/billing/overdue/api/DefaultOverdueApi.java`（call-target 61）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/OverdueResource.java`（入口声明 120、实际调用 122、同方法后续返回 124）。`overdue/src/main/java/org/killbill/billing/overdue/api/DefaultOverdueApi.java`（静态目标声明 61）。
- `repo.qa.52c6521c6a8a5c9e32a7` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/OverdueResource.java`（rule 122、entry 120、variant-1 100）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/OverdueResource.java`（入口声明 120、实际调用 122、同方法后续返回 124）。`overdue/src/main/java/org/killbill/billing/overdue/api/DefaultOverdueApi.java`（静态目标声明 61）。
  拟议改动。从 `OverdueResource.getOverdueConfigJson` 调用 getOverdueConfig 的边界接入。在返回对象完成后，用稳定序列化计算摘要并通过可选字段公开。只包含业务字段，排除生成时间等不稳定值。
  - T1。通过 `OverdueResource.getOverdueConfigJson` 覆盖 `getOverdueConfig`，执行以下用例。重排相同输入的字段，再修改一个业务字段。 预期。仅重排时摘要相同，业务字段变化后摘要变化。
  - T2。对同一个业务对象，先用 `OverdueResource.getOverdueConfigJson` 的 `getOverdueConfig`，再用 `OverdueResource.getOverdueConfigXmlOriginal` 的  重跑上述用例。 预期。仅重排时摘要相同，业务字段变化后摘要变化。

#### F124

**`PluginInfoResource.getPluginsInfo`**

```mermaid
flowchart TD
    subgraph b ["业务现状"]
    n1["GET 请求 → PluginInfoResource.getPluginsInfo · PluginInfoResource.java 84"]
    n2["pluginsInfoApi.getPluginsInfo() · PluginInfoResource.java 85"]
    n1 --> n2
    n3["证据边界 到调用点 · receiver_source_missing"]
    n2 -.-> n3
    n4["调用结果保存到 result"]
    n2 --> n4
    n5["HTTP 200 OK · PluginInfoResource.java 88"]
    n4 -->|"后续到达该返回时"| n5
    end
    subgraph d ["设计题的现状与提议"]
    n6["已有行为 · GET 请求 → PluginInfoResource.getPluginsInfo · PluginInfoResource.java 84"]
    n7["已有调用 · pluginsInfoApi.getPluginsInfo() · PluginInfoResource.java 85"]
    n6 --> n7
    n8["证据边界 到调用点 · receiver_source_missing"]
    n7 -.-> n8
    n9["调用结果保存到 result"]
    n7 --> n9
    n10["HTTP 200 OK · PluginInfoResource.java 88"]
    n9 -->|"后续到达该返回时"| n10
    n11["拟议改动 · 规范化成功数据并返回可选指纹"]
    n7 -.->|"设计推导"| n11
    n12["拟议验收 T1 · 仅重排时摘要相同，业务字段变化后摘要变化。"]
    n11 --> n12
    end
```

- `repo.qa.2f55eab10aa3774bc452` · **业务问答**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PluginInfoResource.java`（rule 85–87、entry 84）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PluginInfoResource.java`（入口声明 84、实际调用 85、同方法后续返回 88）。
- `repo.qa.c704f9ed975d6eed48d4` · **架构设计**。原记录源码位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PluginInfoResource.java`（rule 85–87、entry 84）。
  图中核对位置 `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PluginInfoResource.java`（入口声明 84、实际调用 85、同方法后续返回 88）。
  拟议改动。从 `PluginInfoResource.getPluginsInfo` 调用 getPluginsInfo 的边界接入。在返回对象完成后，用稳定序列化计算摘要并通过可选字段公开。只包含业务字段，排除生成时间等不稳定值。
  - T1。通过 `PluginInfoResource.getPluginsInfo` 覆盖 `getPluginsInfo`，执行以下用例。重排相同输入的字段，再修改一个业务字段。 预期。仅重排时摘要相同，业务字段变化后摘要变化。

## 全量题目索引

以下各表每行对应一个 `question_id`。产物链接定位到该题的中文行，括号列出三语的实际行号，顺序是简中／英文／印地语。若本地预览器忽略行锚点，下载 JSONL 后按 ID 或行号检索。场景 2 的 `rule_id` 可在 [design-rules.json](../outputs/20261202-200009-889082/design-rules.json) 查询。

### 业务问答索引（110 题）

| 题目 ID | 业务域 | 规则与入口 | 流程小节 | 产物与行号 |
|---|---|---|---|---|
| `repo.qa.509d700084a978c65b0b` | 支付与网关 | `switch-dispatch` · `PaymentResource.createComboPayment` | [F001](#f001) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L1)（1/2/3） |
| `repo.qa.de12a15433fc51fd267d` | 账户与权限 | `workflow-call` · `AccountResource.createPaymentMethod` | [F031](#f031) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L4)（4/5/6） |
| `repo.qa.940f4c1eeec42394b63b` | 目录与计费用量 | `workflow-call` · `UsageResource.recordUsage` | [F066](#f066) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L7)（7/8/9） |
| `repo.qa.eace141f46a534d6cfbf` | 订阅与服务包 | `workflow-call` · `SubscriptionResource.createSubscriptionWithAddOns` | [F049](#f049) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L10)（10/11/12） |
| `repo.qa.de71401386eb2a4401c8` | 订阅与服务包 | `workflow-call` · `BundleResource.addBundleBlockingState` | [F050](#f050) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L13)（13/14/15） |
| `repo.qa.7779f822319d8679c179` | 目录与计费用量 | `workflow-call` · `CatalogResource.addSimplePlan` | [F067](#f067) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L16)（16/17/18） |
| `repo.qa.9faa7d57cc7b8f14811e` | 发票付款与贷记 | `workflow-call` · `InvoiceResource.createMigrationInvoice` | [F079](#f079) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L19)（19/20/21） |
| `repo.qa.288a3f00de97ba47d60c` | 逾期配置与插件信息 | `workflow-call` · `OverdueResource.uploadOverdueConfigXmlOriginal` | [F122](#f122) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L22)（22/23/24） |
| `repo.qa.af156fec83ccd9499811` | 支付与网关 | `workflow-call` · `PaymentMethodResource.deletePaymentMethod` | [F002](#f002) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L25)（25/26/27） |
| `repo.qa.888121d85adcc792e3cd` | 发票付款与贷记 | `workflow-call` · `InvoicePaymentResource.createChargebackReversal` | [F080](#f080) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L28)（28/29/30） |
| `repo.qa.1b329cf9d4d65595d4c2` | 支付与网关 | `workflow-call` · `PaymentGatewayResource.buildComboFormDescriptor` | [F003](#f003) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L31)（31/32/33） |
| `repo.qa.30752a26c1b168240429` | 支付与网关 | `workflow-call` · `TransactionResource.notifyStateChanged` | [F004](#f004) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L34)（34/35/36） |
| `repo.qa.1323b2d5349828052e51` | 发票付款与贷记 | `workflow-call` · `CreditResource.createCredits` | [F081](#f081) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L37)（37/38/39） |
| `repo.qa.a1cd5369c5888442ef61` | 支付与网关 | `workflow-call` · `PaymentResource.cancelScheduledPaymentTransactionById` | [F005](#f005) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L40)（40/41/42） |
| `repo.qa.46316ede56e99c5a8520` | 账户与权限 | `workflow-call` · `AccountResource.deleteAccountTags` | [F032](#f032) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L43)（43/44/45） |
| `repo.qa.5ff613bda99bd1b926e8` | 订阅与服务包 | `workflow-call` · `SubscriptionResource.undoChangeSubscriptionPlan` | [F051](#f051) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L46)（46/47/48） |
| `repo.qa.88083210814819ebb88b` | 订阅与服务包 | `workflow-call` · `BundleResource.pauseBundle` | [F052](#f052) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L49)（49/50/51） |
| `repo.qa.af560c964e852514a36e` | 目录与计费用量 | `workflow-call` · `CatalogResource.uploadCatalogXmlOriginal` | [F068](#f068) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L52)（52/53/54） |
| `repo.qa.ee7f94d8c9e4f09e5e11` | 发票付款与贷记 | `workflow-call` · `InvoiceResource.createExternalCharges` | [F082](#f082) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L55)（55/56/57） |
| `repo.qa.00380e59616928ff2b3e` | 发票付款与贷记 | `workflow-call` · `InvoicePaymentResource.createChargeback` | [F083](#f083) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L58)（58/59/60） |
| `repo.qa.350f564639a6369d21a3` | 账户与权限 | `workflow-call` · `AccountResource.transferChildCreditToParent` | [F033](#f033) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L61)（61/62/63） |
| `repo.qa.515e6f0aff5737ad312a` | 订阅与服务包 | `workflow-call` · `SubscriptionResource.addSubscriptionBlockingState` | [F053](#f053) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L64)（64/65/66） |
| `repo.qa.db8e986130d707680bae` | 订阅与服务包 | `workflow-call` · `BundleResource.resumeBundle` | [F054](#f054) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L67)（67/68/69） |
| `repo.qa.7e388f74b0c7a20a58ca` | 目录与计费用量 | `workflow-call` · `CatalogResource.validateCatalogXml` | [F069](#f069) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L70)（70/71/72） |
| `repo.qa.f3e716df687b4fbabcbd` | 发票付款与贷记 | `workflow-call` · `InvoiceResource.createTaxItems` | [F084](#f084) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L73)（73/74/75） |
| `repo.qa.d6d8f098cb4b57af3270` | 支付与网关 | `workflow-call` · `PaymentGatewayResource.processNotification` | [F006](#f006) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L76)（76/77/78） |
| `repo.qa.418a7f1393f6451852a7` | 账户与权限 | `workflow-call` · `AccountResource.setDefaultPaymentMethod` | [F034](#f034) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L79)（79/80/81） |
| `repo.qa.4a0ee34c98b5a6b84b29` | 订阅与服务包 | `workflow-call` · `SubscriptionResource.uncancelSubscriptionPlan` | [F055](#f055) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L82)（82/83/84） |
| `repo.qa.fd45a34917bb09785fed` | 订阅与服务包 | `workflow-call` · `BundleResource.transferBundle` | [F056](#f056) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L85)（85/86/87） |
| `repo.qa.fc9ef734d65cfe0af795` | 目录与计费用量 | `workflow-call` · `CatalogResource.deleteCatalog` | [F070](#f070) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L88)（88/89/90） |
| `repo.qa.478ca0b6c8417d5ea3b5` | 发票付款与贷记 | `workflow-call` · `InvoiceResource.deleteCBA` | [F085](#f085) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L91)（91/92/93） |
| `repo.qa.515db28ed2c45871bc21` | 账户与权限 | `workflow-call` · `AccountResource.createAccount` | [F035](#f035) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L94)（94/95/96） |
| `repo.qa.92642fcb4415305997d9` | 发票付款与贷记 | `workflow-call` · `InvoiceResource.commitInvoice` | [F086](#f086) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L97)（97/98/99） |
| `repo.qa.569f7ed852be5b39de37` | 账户与权限 | `workflow-call` · `AccountResource.processPaymentByExternalKey` | [F036](#f036) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L100)（100/101/102） |
| `repo.qa.a6baacb4fb283e37caec` | 发票付款与贷记 | `workflow-call` · `InvoiceResource.voidInvoice` | [F087](#f087) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L103)（103/104/105） |
| `repo.qa.2fe517730646721589c6` | 发票付款与贷记 | `workflow-call` · `InvoiceResource.createInstantPayment` | [F088](#f088) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L106)（106/107/108） |
| `repo.qa.faf7e79f921bdbc163e7` | 账户与权限 | `workflow-call` · `AccountResource.getBlockingStateAuditLogsWithHistory` | [F037](#f037) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L109)（109/110/111） |
| `repo.qa.77b35d463a8548b62f8c` | 标签与自定义字段 | `workflow-call` · `CustomFieldResource.getCustomFieldAuditLogsWithHistory` | [F111](#f111) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L112)（112/113/114） |
| `repo.qa.8982b85031a952dbcd61` | 发票付款与贷记 | `workflow-call` · `InvoiceItemResource.getInvoiceItemAuditLogsWithHistory` | [F089](#f089) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L115)（115/116/117） |
| `repo.qa.f63793b3e9b6bc52fb1e` | 发票付款与贷记 | `workflow-call` · `InvoicePaymentResource.getInvoicePaymentAuditLogsWithHistory` | [F090](#f090) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L118)（118/119/120） |
| `repo.qa.a04e26684ce30f086391` | 支付与网关 | `workflow-call` · `PaymentMethodResource.getPaymentMethodAuditLogsWithHistory` | [F007](#f007) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L121)（121/122/123） |
| `repo.qa.7a818dab6a44fc9673d8` | 支付与网关 | `workflow-call` · `PaymentResource.getPaymentAttemptAuditLogsWithHistory` | [F008](#f008) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L124)（124/125/126） |
| `repo.qa.5a4b4738eed414d2e41d` | 订阅与服务包 | `workflow-call` · `SubscriptionResource.getSubscriptionEventAuditLogsWithHistory` | [F057](#f057) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L127)（127/128/129） |
| `repo.qa.3248bbf1b969316260be` | 标签与自定义字段 | `workflow-call` · `TagDefinitionResource.getTagDefinitionAuditLogsWithHistory` | [F112](#f112) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L130)（130/131/132） |
| `repo.qa.06faf76bc3bbcee24fc1` | 支付与网关 | `workflow-call` · `TransactionResource.getPaymentByTransactionExternalKey` | [F009](#f009) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L133)（133/134/135） |
| `repo.qa.6508a9a4656b781abc24` | 发票付款与贷记 | `workflow-call` · `InvoiceResource.getInvoiceAuditLogsWithHistory` | [F091](#f091) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L136)（136/137/138） |
| `repo.qa.da4b156f3fbba20b664b` | 标签与自定义字段 | `workflow-call` · `TagResource.getTagAuditLogsWithHistory` | [F113](#f113) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L139)（139/140/141） |
| `repo.qa.5308efe761fc7049ddb9` | 订阅与服务包 | `workflow-call` · `BundleResource.getBundleAuditLogsWithHistory` | [F058](#f058) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L142)（142/143/144） |
| `repo.qa.503a17c2cb4bf179de0e` | 逾期配置与插件信息 | `workflow-call` · `OverdueResource.getOverdueConfigJson` | [F123](#f123) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L145)（145/146/147） |
| `repo.qa.2f55eab10aa3774bc452` | 逾期配置与插件信息 | `workflow-call` · `PluginInfoResource.getPluginsInfo` | [F124](#f124) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L148)（148/149/150） |
| `repo.qa.b20d4952d3f663c0d8ec` | 支付与网关 | `workflow-call` · `PaymentBusEventHandler.processPaymentEvent` | [F010](#f010) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L151)（151/152/153） |
| `repo.qa.a179cfe41dda6978aa87` | 目录与计费用量 | `workflow-call` · `CatalogResource.getPriceListForSubscriptionAndDate` | [F071](#f071) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L154)（154/155/156） |
| `repo.qa.6a5b3a28f091dc477e0d` | 目录与计费用量 | `workflow-call` · `UsageResource.getAllUsage` | [F072](#f072) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L157)（157/158/159） |
| `repo.qa.8be797803d62364d8a12` | 发票付款与贷记 | `workflow-call` · `InvoiceListener.handleChildrenInvoiceCreationEvent` | [F092](#f092) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L160)（160/161/162） |
| `repo.qa.1d5e311b25a33add3a67` | 发票付款与贷记 | `workflow-call` · `CreditResource.getCredit` | [F093](#f093) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L163)（163/164/165） |
| `repo.qa.993c55fe6ef89e6993ab` | 账户与权限 | `workflow-call` · `AccountResource.getAccountEmailAuditLogsWithHistory` | [F038](#f038) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L166)（166/167/168） |
| `repo.qa.d8e95a334b836d297fbb` | 标签与自定义字段 | `workflow-call` · `CustomFieldResource.getCustomFields` | [F114](#f114) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L169)（169/170/171） |
| `repo.qa.93c5e1a7f57fe937685b` | 发票付款与贷记 | `workflow-call` · `InvoiceItemResource.getCustomFields` | [F094](#f094) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L172)（172/173/174） |
| `repo.qa.4ae3bd4bcab9bf47d869` | 发票付款与贷记 | `workflow-call` · `InvoicePaymentResource.getCustomFields` | [F095](#f095) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L175)（175/176/177） |
| `repo.qa.f2fa48903003819cd599` | 支付与网关 | `workflow-call` · `PaymentMethodResource.getPaymentMethods` | [F011](#f011) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L178)（178/179/180） |
| `repo.qa.fab9e5e9f10d3f548399` | 支付与网关 | `workflow-call` · `PaymentResource.getPaymentAuditLogsWithHistory` | [F012](#f012) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L181)（181/182/183） |
| `repo.qa.f77631dd7e7df261798c` | 订阅与服务包 | `workflow-call` · `SubscriptionResource.getSubscriptionAuditLogsWithHistory` | [F059](#f059) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L184)（184/185/186） |
| `repo.qa.1370621d9ced35b9f4d6` | 标签与自定义字段 | `workflow-call` · `TagDefinitionResource.getTagDefinitions` | [F115](#f115) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L187)（187/188/189） |
| `repo.qa.5e1d292b99b83e0f3ee0` | 支付与网关 | `workflow-call` · `TransactionResource.getTransactionAuditLogsWithHistory` | [F013](#f013) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L190)（190/191/192） |
| `repo.qa.5b7e3b355e3910ec5339` | 发票付款与贷记 | `workflow-call` · `InvoiceResource.getInvoiceByNumber` | [F096](#f096) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L193)（193/194/195） |
| `repo.qa.49eacab8f2dc1b0cb4bf` | 标签与自定义字段 | `workflow-call` · `TagResource.getTags` | [F116](#f116) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L196)（196/197/198） |
| `repo.qa.97e344898484e3ea4cde` | 订阅与服务包 | `workflow-call` · `BundleResource.getCustomFields` | [F060](#f060) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L199)（199/200/201） |
| `repo.qa.ec0264a61a85a959b184` | 目录与计费用量 | `workflow-call` · `CatalogResource.getAvailableBasePlans` | [F073](#f073) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L202)（202/203/204） |
| `repo.qa.d2614aba39af913c8d8a` | 目录与计费用量 | `workflow-call` · `UsageResource.getUsage` | [F074](#f074) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L205)（205/206/207） |
| `repo.qa.cf4f0bef68fda6f2e72d` | 账户与权限 | `workflow-call` · `AccountResource.getAccountAuditLogsWithHistory` | [F039](#f039) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L208)（208/209/210） |
| `repo.qa.88fce8b16725263d92dd` | 标签与自定义字段 | `workflow-call` · `CustomFieldResource.searchCustomFields` | [F117](#f117) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L211)（211/212/213） |
| `repo.qa.def648ef1ce9b326dd19` | 发票付款与贷记 | `workflow-call` · `InvoiceItemResource.createInvoiceItemCustomFields` | [F097](#f097) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L214)（214/215/216） |
| `repo.qa.e2f2531b1e0aca1eebc6` | 支付与网关 | `workflow-call` · `PaymentMethodResource.searchPaymentMethods` | [F014](#f014) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L217)（217/218/219） |
| `repo.qa.7b2b5dc513c40f307976` | 支付与网关 | `workflow-call` · `PaymentResource.getCustomFields` | [F015](#f015) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L220)（220/221/222） |
| `repo.qa.4026e796acd309961d46` | 标签与自定义字段 | `workflow-call` · `TagDefinitionResource.getTagDefinition` | [F118](#f118) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L223)（223/224/225） |
| `repo.qa.eb7f0e98a818c99e75af` | 支付与网关 | `workflow-call` · `TransactionResource.getCustomFields` | [F016](#f016) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L226)（226/227/228） |
| `repo.qa.2cb12d91f01626852e3f` | 发票付款与贷记 | `workflow-call` · `InvoiceResource.getInvoiceByItemId` | [F098](#f098) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L229)（229/230/231） |
| `repo.qa.4e46599ee64388108815` | 标签与自定义字段 | `workflow-call` · `TagResource.searchTags` | [F119](#f119) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L232)（232/233/234） |
| `repo.qa.44b7c0171fdfbfa1de93` | 目录与计费用量 | `workflow-call` · `CatalogResource.getCatalogXmlOriginal` | [F075](#f075) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L235)（235/236/237） |
| `repo.qa.99e1d899709910adfc66` | 账户与权限 | `workflow-call` · `AccountResource.getPaymentMethodsForAccount` | [F040](#f040) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L238)（238/239/240） |
| `repo.qa.3df649b7dad561d3330e` | 发票付款与贷记 | `workflow-call` · `InvoiceItemResource.deleteInvoiceItemCustomFields` | [F099](#f099) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L241)（241/242/243） |
| `repo.qa.1f07195cecd530b0c945` | 支付与网关 | `workflow-call` · `PaymentMethodResource.getCustomFields` | [F017](#f017) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L244)（244/245/246） |
| `repo.qa.553e3f678eb51450ae54` | 支付与网关 | `workflow-call` · `PaymentResource.createPaymentCustomFields` | [F018](#f018) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L247)（247/248/249） |
| `repo.qa.ea131f35eea12f92b313` | 订阅与服务包 | `workflow-call` · `SubscriptionResource.getCustomFields` | [F061](#f061) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L250)（250/251/252） |
| `repo.qa.f31e5d45877ecfb0c116` | 标签与自定义字段 | `workflow-call` · `TagDefinitionResource.createTagDefinition` | [F120](#f120) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L253)（253/254/255） |
| `repo.qa.dc03f4beaaf7d5787976` | 发票付款与贷记 | `workflow-call` · `InvoiceResource.getInvoiceAsHTML` | [F100](#f100) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L256)（256/257/258） |
| `repo.qa.38e40b9a810de37b22e0` | 账户与权限 | `workflow-call` · `AccountResource.getAccountAuditLogs` | [F041](#f041) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L259)（259/260/261） |
| `repo.qa.abd0279bf397f1f02f36` | 发票付款与贷记 | `workflow-call` · `InvoiceItemResource.getTags` | [F101](#f101) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L262)（262/263/264） |
| `repo.qa.5e03fee6b26df65846e8` | 发票付款与贷记 | `workflow-call` · `InvoicePaymentResource.getInvoicePayment` | [F102](#f102) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L265)（265/266/267） |
| `repo.qa.33a71c57dbc2a6a06777` | 支付与网关 | `workflow-call` · `PaymentResource.deletePaymentCustomFields` | [F019](#f019) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L268)（268/269/270） |
| `repo.qa.65f8e635d3bb0fd283cf` | 标签与自定义字段 | `workflow-call` · `TagDefinitionResource.deleteTagDefinition` | [F121](#f121) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L271)（271/272/273） |
| `repo.qa.35c356ee5906ed87125b` | 发票付款与贷记 | `workflow-call` · `InvoiceResource.getCustomFields` | [F103](#f103) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L274)（274/275/276） |
| `repo.qa.7bfe14c4a1190c60ff05` | 订阅与服务包 | `workflow-call` · `BundleResource.getTags` | [F062](#f062) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L277)（277/278/279） |
| `repo.qa.c4048c062df572bae099` | 目录与计费用量 | `workflow-call` · `CatalogResource.getPlanForSubscriptionAndDate` | [F076](#f076) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L280)（280/281/282） |
| `repo.qa.3ce16974e8525c013b88` | 账户与权限 | `workflow-call` · `AccountResource.getPaymentsForAccount` | [F042](#f042) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L283)（283/284/285） |
| `repo.qa.ed0572051d832cb94557` | 发票付款与贷记 | `workflow-call` · `InvoiceItemResource.createInvoiceItemTags` | [F104](#f104) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L286)（286/287/288） |
| `repo.qa.1cc59106a3cd3f94f4c6` | 发票付款与贷记 | `workflow-call` · `InvoicePaymentResource.getTags` | [F105](#f105) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L289)（289/290/291） |
| `repo.qa.a32237904f55e575e54b` | 支付与网关 | `workflow-call` · `PaymentResource.chargebackReversalPayment` | [F020](#f020) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L292)（292/293/294） |
| `repo.qa.a8cbcc6e8d81e0b3c88b` | 支付与网关 | `workflow-call` · `TransactionResource.getTags` | [F021](#f021) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L295)（295/296/297） |
| `repo.qa.6d0d1e389572c87ec880` | 订阅与服务包 | `workflow-call` · `BundleResource.createBundleTags` | [F063](#f063) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L298)（298/299/300） |
| `repo.qa.4930a6542d8998c807e8` | 目录与计费用量 | `workflow-call` · `CatalogResource.getPhaseForSubscriptionAndDate` | [F077](#f077) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L301)（301/302/303） |
| `repo.qa.ac0ccc5664ea82c85fb1` | 账户与权限 | `workflow-call` · `AccountResource.getBlockingStates` | [F043](#f043) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L304)（304/305/306） |
| `repo.qa.67b3a246c5765b989c89` | 发票付款与贷记 | `workflow-call` · `InvoiceItemResource.deleteInvoiceItemTags` | [F106](#f106) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L307)（307/308/309） |
| `repo.qa.b270faf2836efbfae78f` | 发票付款与贷记 | `workflow-call` · `InvoicePaymentResource.createInvoicePaymentTags` | [F107](#f107) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L310)（310/311/312） |
| `repo.qa.7ab025bbe1a39b3bc097` | 支付与网关 | `workflow-call` · `PaymentMethodResource.getPaymentMethod` | [F022](#f022) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L313)（313/314/315） |
| `repo.qa.10490e2885ac0c44a32c` | 订阅与服务包 | `workflow-call` · `SubscriptionResource.getTags` | [F064](#f064) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L316)（316/317/318） |
| `repo.qa.4b2a56ece20fa9271bda` | 支付与网关 | `workflow-call` · `TransactionResource.createTransactionTags` | [F023](#f023) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L319)（319/320/321） |
| `repo.qa.67cb65ec2624c0d03513` | 订阅与服务包 | `workflow-call` · `BundleResource.deleteBundleTags` | [F065](#f065) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L322)（322/323/324） |
| `repo.qa.2377c36293e37c32ebf8` | 目录与计费用量 | `workflow-call` · `CatalogResource.getProductForSubscriptionAndDate` | [F078](#f078) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L325)（325/326/327） |
| `repo.qa.c8f765accd951d6dfae1` | 账户与权限 | `workflow-call` · `AccountResource.addAccountBlockingState` | [F044](#f044) | [business-qa.jsonl](../outputs/20261202-200009-889082/business-qa.jsonl#L328)（328/329/330） |

### 架构设计索引（50 题）

| 题目 ID | 业务域 | 规则与入口 | 流程小节 | 产物与行号 |
|---|---|---|---|---|
| `repo.qa.c1ca16ab2cc6bc3b727c` | 支付与网关 | `schedule-cancel` · `PaymentResource.cancelScheduledPaymentTransactionById` · `design.f26e3790f92b4e69a348` | [F024](#f024) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L1)（1/2/3） |
| `repo.qa.52c6521c6a8a5c9e32a7` | 逾期配置与插件信息 | `fingerprint` · `OverdueResource.getOverdueConfigJson` · `design.e2af924caecc6f0dfd71` | [F123](#f123) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L4)（4/5/6） |
| `repo.qa.883c1f2d79757b092347` | 支付与网关 | `preview` · `PaymentResource.refundPayment` · `design.0343105304aa79e4a657` | [F025](#f025) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L7)（7/8/9） |
| `repo.qa.5e6e4b8a66cf3cb5de42` | 逾期配置与插件信息 | `version` · `OverdueResource.uploadOverdueConfigXmlOriginal` · `design.3bf7f6373cf356833c26` | [F122](#f122) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L10)（10/11/12） |
| `repo.qa.99245affae94687eae4f` | 支付与网关 | `validation` · `PaymentResource.captureAuthorization` · `design.6dc987338ce8d982ebdc` | [F026](#f026) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L13)（13/14/15） |
| `repo.qa.ec6f77158e525dd1e494` | 发票付款与贷记 | `projection` · `InvoiceResource.getInvoiceByNumber` · `design.628ba7f2eaadc3fa90fb` | [F108](#f108) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L16)（16/17/18） |
| `repo.qa.5840a6888fbe82d3c227` | 支付与网关 | `audit` · `PaymentResource.chargebackReversalPayment` · `design.1450c9825d8ed851e767` | [F020](#f020) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L19)（19/20/21） |
| `repo.qa.9cd81f4a8a09843d9974` | 支付与网关 | `validation` · `PaymentResource.completeTransaction` · `design.cc6eb845c856da6f0e7a` | [F027](#f027) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L22)（22/23/24） |
| `repo.qa.e6609c2e6d34f73165d8` | 支付与网关 | `audit` · `PaymentResource.chargebackPayment` · `design.5bc0a5fd97f1fcee33f2` | [F028](#f028) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L25)（25/26/27） |
| `repo.qa.96ed31c22108f9151ffc` | 支付与网关 | `projection` · `PaymentMethodResource.getPaymentMethod` · `design.a52d52217a8822bd20fa` | [F022](#f022) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L28)（28/29/30） |
| `repo.qa.e635b16993db6417eb0a` | 账户与权限 | `retry` · `AccountResource.processPaymentByExternalKey` · `design.9bb52916bbdeb9ceb1fe` | [F036](#f036) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L31)（31/32/33） |
| `repo.qa.b83eb07f5a637b2e3839` | 支付与网关 | `version` · `PaymentResource.voidPayment` · `design.651bc0b0ab68c2876119` | [F029](#f029) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L34)（34/35/36） |
| `repo.qa.3a784ab8c298c94e8491` | 目录与计费用量 | `projection` · `CatalogResource.getCatalogXmlOriginal` · `design.7df44ef8f2e30271736f` | [F075](#f075) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L37)（37/38/39） |
| `repo.qa.3c072531438af21309df` | 账户与权限 | `projection` · `AccountResource.getAccount` · `design.3842832ce6a366b93b25` | [F045](#f045) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L40)（40/41/42） |
| `repo.qa.50e25842cd55f74cd86d` | 账户与权限 | `retry` · `AccountResource.createPaymentMethod` · `design.0fbf20edd0d498af4837` | [F031](#f031) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L43)（43/44/45） |
| `repo.qa.9ce27845206afd1c2533` | 账户与权限 | `version` · `AccountResource.deleteAccountTags` · `design.e1ee76eb48f8ca877cde` | [F032](#f032) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L46)（46/47/48） |
| `repo.qa.393273b7e06e5949cd54` | 目录与计费用量 | `ordering` · `UsageResource.recordUsage` · `design.73dd158f0c6abbae939f` | [F066](#f066) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L49)（49/50/51） |
| `repo.qa.5ac9f1b032f3ef3cf980` | 账户与权限 | `audit` · `AccountResource.transferChildCreditToParent` · `design.3421f7d1ab229a7947a1` | [F033](#f033) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L52)（52/53/54） |
| `repo.qa.54d3b8de26215b2008b0` | 发票付款与贷记 | `reconcile` · `InvoiceResource.createTaxItems` · `design.38ace1bf85ebb011360e` | [F084](#f084) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L55)（55/56/57） |
| `repo.qa.c2f292ffa7a1cab18519` | 支付与网关 | `delivery` · `PaymentGatewayResource.buildComboFormDescriptor` · `design.7f223e409962c5f10db6` | [F003](#f003) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L58)（58/59/60） |
| `repo.qa.0309744014a0ba281f55` | 目录与计费用量 | `diagnostic` · `CatalogResource.validateCatalogXml` · `design.e12a13ca5a1b0185afcb` | [F069](#f069) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L61)（61/62/63） |
| `repo.qa.94d30d6c7c5af361c92a` | 订阅与服务包 | `schedule` · `BundleResource.resumeBundle` · `design.77d4ed66527df043940f` | [F054](#f054) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L64)（64/65/66） |
| `repo.qa.553f34a6749ce69dab42` | 账户与权限 | `history` · `AccountResource.getBlockingStateAuditLogsWithHistory` · `design.e5b2cf3eb92b76574c23` | [F037](#f037) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L67)（67/68/69） |
| `repo.qa.d9a8725adb69861c8e36` | 支付与网关 | `projection` · `TransactionResource.getPaymentByTransactionExternalKey` · `design.c0a9c50312b60ae16a8f` | [F030](#f030) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L70)（70/71/72） |
| `repo.qa.85b0754f79559b4e472c` | 标签与自定义字段 | `page` · `CustomFieldResource.getCustomFields` · `design.33dbadd40f184b152463` | [F114](#f114) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L73)（73/74/75） |
| `repo.qa.ff958c9a66b8b3138fb2` | 账户与权限 | `validation` · `AccountResource.refreshPaymentMethods` · `design.26dfbe121cace0ba10d9` | [F046](#f046) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L76)（76/77/78） |
| `repo.qa.fbd572e52700f2c0acb0` | 账户与权限 | `idempotency` · `AccountResource.addEmail` · `design.5691683568050b8e294d` | [F047](#f047) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L79)（79/80/81） |
| `repo.qa.0a9c4b8fe5df66559d14` | 目录与计费用量 | `empty-envelope` · `CatalogResource.getAvailableBasePlans` · `design.41f221fde385a83eca79` | [F073](#f073) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L82)（82/83/84） |
| `repo.qa.13ddfd99c99e08457fc2` | 支付与网关 | `selection-provenance` · `PaymentMethodResource.getPaymentMethods` · `design.e8b2681176508fa7b80f` | [F011](#f011) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L85)（85/86/87） |
| `repo.qa.356938b8cce294bc82a8` | 订阅与服务包 | `retry` · `SubscriptionResource.createSubscriptionWithAddOns` · `design.ed375e7b2c2441834d81` | [F049](#f049) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L88)（88/89/90） |
| `repo.qa.13666b8e1818b00f1315` | 支付与网关 | `ordering` · `TransactionResource.notifyStateChanged` · `design.71f1b33bab4327d8042e` | [F004](#f004) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L91)（91/92/93） |
| `repo.qa.b66c19938b3e1907ee51` | 发票付款与贷记 | `audit` · `InvoiceResource.commitInvoice` · `design.5e3369ff1f2b7cba3889` | [F086](#f086) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L94)（94/95/96） |
| `repo.qa.57a18fef6a2e48bea45e` | 目录与计费用量 | `reconcile` · `UsageResource.getAllUsage` · `design.db9a71949e06fa922ee5` | [F072](#f072) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L97)（97/98/99） |
| `repo.qa.eaae34227d0abc8cc653` | 账户与权限 | `projection` · `AccountResource.getPaymentMethodsForAccount` · `design.0ce77fbf9f43f3779c55` | [F040](#f040) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L100)（100/101/102） |
| `repo.qa.c704f9ed975d6eed48d4` | 逾期配置与插件信息 | `fingerprint` · `PluginInfoResource.getPluginsInfo` · `design.f77aeef240d0d82459f9` | [F124](#f124) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L103)（103/104/105） |
| `repo.qa.a733a0e0bba432581097` | 目录与计费用量 | `diagnostics` · `CatalogResource.getPlanForSubscriptionAndDate` · `design.82e72d2c4fe66f25b48c` | [F076](#f076) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L106)（106/107/108） |
| `repo.qa.d010baec8edb432b05e7` | 发票付款与贷记 | `empty-envelope` · `InvoiceResource.getPaymentsForInvoice` · `design.c1a681015a859baa393f` | [F109](#f109) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L109)（109/110/111） |
| `repo.qa.2f86c80ce232d9f3eca1` | 订阅与服务包 | `retry` · `BundleResource.addBundleBlockingState` · `design.ab0af94d17d62e6f8622` | [F050](#f050) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L112)（112/113/114） |
| `repo.qa.d88c0ed9fdfc5ccd3fea` | 支付与网关 | `version` · `PaymentMethodResource.deletePaymentMethod` · `design.01f60c3f0e48a73f8ed1` | [F002](#f002) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L115)（115/116/117） |
| `repo.qa.c3a905bb28185391a9fb` | 支付与网关 | `ordering` · `PaymentGatewayResource.processNotification` · `design.243067ec77ecce387471` | [F006](#f006) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L118)（118/119/120） |
| `repo.qa.f73fbd2f647accf76131` | 订阅与服务包 | `audit` · `BundleResource.transferBundle` · `design.9721aaa0866d6c4c56c3` | [F056](#f056) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L121)（121/122/123） |
| `repo.qa.679868ebc1199cd1d922` | 账户与权限 | `page` · `AccountResource.getInvoicesForAccountPaginated` · `design.67dccec506a0dc335035` | [F048](#f048) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L124)（124/125/126） |
| `repo.qa.a7650db798deb7dec579` | 目录与计费用量 | `retry` · `CatalogResource.addSimplePlan` · `design.f69fe5a7f26666d0703e` | [F067](#f067) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L127)（127/128/129） |
| `repo.qa.89e02d2533f2e9e3df11` | 目录与计费用量 | `version` · `CatalogResource.uploadCatalogXmlOriginal` · `design.1d7992d1e87252674174` | [F068](#f068) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L130)（130/131/132） |
| `repo.qa.64566462432b24ef2697` | 支付与网关 | `ordering` · `PaymentBusEventHandler.processPaymentEvent` · `design.41dbab1ff9b1bf4a2876` | [F010](#f010) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L133)（133/134/135） |
| `repo.qa.6a134b5baaa0e508604f` | 订阅与服务包 | `projection` · `BundleResource.getCustomFields` · `design.61b459733719b554fdb2` | [F060](#f060) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L136)（136/137/138） |
| `repo.qa.ffc1d6673d27e9a71117` | 发票付款与贷记 | `page` · `InvoiceResource.getInvoices` · `design.dd7d36508d140e2b9d56` | [F110](#f110) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L139)（139/140/141） |
| `repo.qa.d24cd7ffd7bac3e4078c` | 发票付款与贷记 | `retry` · `InvoiceResource.createMigrationInvoice` · `design.550dce6469a9f8cf6fc2` | [F079](#f079) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L142)（142/143/144） |
| `repo.qa.65befe6568f28cc8f90a` | 发票付款与贷记 | `version` · `InvoiceResource.deleteCBA` · `design.1b9fc6e853654ec4e45d` | [F085](#f085) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L145)（145/146/147） |
| `repo.qa.946e33f1ba346e3f004e` | 发票付款与贷记 | `ordering` · `InvoiceListener.handleChildrenInvoiceCreationEvent` · `design.a9cac37645a7d94dcd00` | [F092](#f092) | [architecture-design.jsonl](../outputs/20261202-200009-889082/architecture-design.jsonl#L148)（148/149/150） |
