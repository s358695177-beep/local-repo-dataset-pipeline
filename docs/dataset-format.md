# 两类代码仓训练样本的数据格式

[English](dataset-format.en.md) · **简体中文** · [हिन्दी](dataset-format.hi.md)

数据使用 UTF-8 JSON Lines（JSONL），每行是一条独立的单语样本。简体中文、英文和印地语各自可评测，共享源码依据的样本归入同一个来源组。

## 系统流程

1. [统一入口](../src/generate_dataset.py)把 `--repo` 和 `--commit` 解析为固定 Git 提交，并创建时间戳目录。[源码扫描](../src/scan_source.py)按文件和重叠行窗构建索引。[流程发现](../src/discover_flows.py)用 Java AST 识别 JAX-RS、Spring MVC 和事件入口，跟踪能够解析的调用并记录未解析目标。
2. [自动出题](../src/automatic_question_generation.py)优先选择主业务调用、明确的条件和结果。[设计规则](../src/design_rules.py)从本次运行的调用和分支推断投影、重试、版本、审计和排序等机制。`design-rules.json` 带仓库、提交、证据和变体，从磁盘读回后重新核对。
3. [外部需求](../src/requirement_design.py)通过[源码检索](../src/design_source_search.py)按业务对象、入口动作、符号和分支寻找候选，再沿图取得下游实现。每个片段从索引定位并与固定提交比对。报告区分已确认调用和源码候选，保留歧义及缺失位置。[本地模型客户端](../src/local_model_client.py)启动[离线模型后端](../finetuning/local_model_backend.py)，读取原需求和证据。
4. [自动问答组装](../src/compose_automatic_qa.py)根据候选中的调用、条件和返回结果组合业务事实，根据规则和证据组合设计决策与逐项验收。三种语言沿用同一组选中的事实和证据。[设计方案生成与呈现](../src/design_plan_content.py)负责外部需求。
5. [发布校验](../src/dataset_validation.py)检查 Schema、证据引用、同题语言一致的标识和证据，以及设计记录到已验规则的对应关系。批处理发布后，[划分器](../src/split_dataset.py)按来源组生成训练和测试 JSONL。外部单题生成保留为独立方案。

## 通用字段

| 字段 | 含义 |
|---|---|
| `schema_version` | `1.2.0` 的业务问答必须包含有序推导。校验器继续接受 `1.1.0` 的三语记录及 `1.0.0` 的中英文记录。 |
| `record_id` | 单条样本的唯一标识。同一问题的三种语言各有一个。 |
| `question_id` | 同一道题的语言版本共享的标识。用于自动出题和外部需求，历史记录可省略。 |
| `group_id` | 数据划分的来源组。共享关键业务规则、相同需求或翻译关系的样本归在同一组。 |
| `workflow_id` | 业务流程标识，例如 `accountresource.payallinvoices`，用于按流程汇总覆盖情况。 |
| `task_type` | `business_qa` 表示已有业务规则问答，`architecture_design` 表示判断如何在现有仓库中实现新需求。 |
| `language` | 简体中文为 `zh-CN`，英文为 `en`，印地语为 `hi`。印地语自 `1.1.0` 起支持。 |
| `usage` | `reference_evaluation` 标记历史人工样例，`generated_candidate` 标记自动生成的候选。 |
| `source` | 源代码仓库地址和完整提交 SHA，便于定位同一版本。 |
| `input` | 给模型的问题或新增需求。 |
| `evidence` | 证据片段。每项保存记录内的证据编号、仓库相对路径、含端点的起止行号及原始片段。当前流水线从索引或调用图取片段，并与 Git 对象的原始字节比对。 |
| `output` | 预期输出，其字段随任务类型变化。 |

## 两类输出

| 任务 | 输出字段 | 使用规则 |
|---|---|---|
| 业务问答 | `answer`、`facts[]`、`reasoning_trace[]` | `answer` 是可直接阅读的答案。每条 `facts` 包含 `statement` 和 `evidence_ids`。自 `1.2.0` 起，`reasoning_trace` 按数组顺序记录推导，每步包含 `condition_or_call`、`conclusion` 和至少一个记录内有效的 `evidence_ids`。 |
| 架构设计 | `summary`、`current_facts[]`、`proposed_changes[]`、`constraints[]`、`acceptance_checks[]`、`design_trace[]` | `current_facts` 和 `proposed_changes` 均由 `statement` 和 `evidence_ids` 组成，分别描述现状和拟议改动。`constraints` 记录业务和架构边界。每条验收项用 `scenario` 给出触发条件，用 `expected` 给出可观察的结果。自 `1.2.0` 起，`design_trace` 用 `observation`、`constraint`、`decision` 和 `evidence_ids` 关联源码事实、取舍及变更位置。 |

设计题可用同一段源码支撑现状和设计依据。例如，目录查询现有的 HTTP 200 空列表属于 `current_facts`，可选的响应封装属于 `proposed_changes`。

### 查询结果的可选元数据

`--auto-pilot` 的 `projection` 规则按每个入口的响应声明和成功返回识别正文形状。主入口及其变体分别在 `design-rules.json` 的 `lookup_response` 下记录形状、HTTP 边界、证据引用、空结果和原错误。证明形状时可引用媒体类型声明、成功返回、返回值类型和响应 Schema。规则读回时重新核对源码和响应契约。[响应分析](../src/lookup_response.py) · [规则实例](../outputs/20261203-085409-537854/design-rules.json)

| 正文形状 | `includeLookupMeta=true` 的拟议契约 |
|---|---|
| XML 文档或 JSON 顶层数组 | 保留原状态、媒体类型和正文，用 `X-Lookup-Match: FOUND` 表示命中。 |
| 已确认的 JSON 对象 | 保留原状态、媒体类型和已有字段，在正文增加 `lookupMeta.matchState=FOUND`。 |
| 形状待确认的 HTTP 响应 | 说明证据缺口。以固定提交为基准记录实际媒体类型和顶层形状，提出保留正文的响应头方案并核对原客户端能继续读取。 |
| HTTP 边界和形状均待确认 | 说明缺口，先核实实际返回和对外协议再决定元数据位置。 |

各入口分别生成省略开关、显式关闭和启用命中验收，并核对已引用的原错误和依赖失败。只有可引用的显式空成功分支才生成 `EMPTY` 验收，按该分支的返回形状选择响应头或正文。三语使用同一份规则和证据。响应变更及验收均为生成的设计建议。[首次自动生成样例](submission-guide.md#xmljson-首次自动生成验证)

## 三语样本

`input` 和 `output` 中面向读者的文本使用 `language` 指定的语言。印地语正文使用天城文。枚举和代码标识符保持源码拼写。同一道题的三语版本保留仓库地址、提交 SHA、证据编号、文件路径、行号和代码片段。问答的适用条件、业务规则，以及设计约束和验收预期应在三种语言中语义一致。

## 校验和数据划分

1. **格式校验。** 通过 `schemas/record.schema.json` 检查必填字段、语言、任务类型和输出结构。该文件采用 JSON Schema Draft 2020-12。
2. **记录内一致性。** 证据编号在记录内唯一，所有引用都能在该记录中找到。文件路径可相对仓库解析。行号范围有效，并与片段行数一致。
3. **证据真实性和相关性。** 生成时用 Git 原文核对片段，以静态分析可见的分支、调用和异常契约构造结论。报告保存所选位置、索引片段 ID 和来源。语义覆盖、译文质量和设计可行性另行评审。
4. **去重与分组。** 按流程和业务或设计语义去除重复候选。等价标识入口可并成同一规则的验收变体。依赖已核验的同一底层操作及核心证据时可以跨题型共享来源组，只共享通用响应工具的流程使用各自来源组。
5. **划分与训练。** 合并两种题型后以 `group_id` 为单位划分。固定种子下优先使测试题数接近 20%，再优先匹配各题型的目标比例。发布时检查两侧 `group_id`、`question_id`、`record_id` 互斥，且合并后覆盖原始数据并保留 JSONL 原行。
6. **覆盖情况。** `generation-report.json` 保存每道题的入口、流程和证据，按题型汇总模块、组件、入口类型、规则和证据模块。实际分布和定点核对见[验收清单](submission-checklist.md)。

## 本步可复跑的检查

[六条历史评测记录](../tests/fixtures/reference-samples.jsonl)由[格式测试](../tests/test_dataset_format.py)用于验证旧版本兼容性和通用格式。订阅取消问答和取消预览设计各有三语版本，共享来源组 `killbill.subscription.cancel.policy-dates`。

- 业务样例核对 `IMMEDIATE` 权益取消和 `END_OF_TERM` 计费取消各自的时点。Kill Bill 固定提交 `5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9` 的 `beatrix/src/test/java/org/killbill/billing/beatrix/integration/TestInvoicePayment.java` 第 110–112 行在取消请求时预期 `BLOCK`，第 126–129 行则预期计费 `CANCEL` 事件并推进测试时钟。这些是静态核对的上游测试断言。
- 设计样例要求冻结参考时刻、账户时区和订阅快照，分别比较预览与实际取消的两个时点。预览前后核对订阅、账单、业务事件和通知队列。若已计费截止时间在预览后改变，实际取消按新状态重新计算。涉及插件修改的路径须单独验证等价性。这些是拟议设计的验收条件。

[自动出题测试](../tests/test_automatic_question_generation.py)验证三语标识和证据一致性，以及业务推导和设计推导的证据引用。运行以下命令复查。

```powershell
.\.flow-venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

## 从项目根目录运行流水线

复跑命令见 [README](../README.zh-CN.md#复跑-kill-bill-全量数据)。生成器在 `outputs/` 下为每次执行创建时间目录，从同一 Git 提交扫描源码和构建调用图。`design-rules.json` 由本次发现的调用和分支生成。调用同一底层操作的不同标识入口可在同一规则中记录为验收变体。发布前校验三语记录共享题目标识、来源组和证据，并对照本次规则检查设计需求和证据。
