# 系统设计与数据格式

[English](dataset-format.en.md) · **简体中文** · [हिन्दी](dataset-format.hi.md)

JSONL 每行是一条只用一种语言的记录。同一道题的中文、英文和印地语版本各占一行。

[JSON Schema](../schemas/record.schema.json)

<a name="system-workflow"></a>
## 流水线

CLI 读取 `--repo` 和 `--commit` 后创建带时间戳的运行目录。Tree-sitter 解析固定 Git 提交里的完整 Java 文件，识别 JAX-RS、Spring MVC 路由和事件入口，追踪可解析的调用并报告未解析的边界。取证时按仓库相对路径和精确行号从 Git 读取原文。

`--auto-pilot` 选择业务调用、条件、分支和结果，将基于本次源码的设计规则保存到 `design-rules.json`，再用同一组结构化事实组装三语。`--requirement-file` 按输入需求为相关入口和下游代码排序。本地模型用已核验的证据生成方案。无法可靠定位时，报告给出有歧义的候选和证据缺口。

```mermaid
flowchart LR
  A["本地仓库及固定 Git 提交"] --> C["discover_flows.py"]
  C --> D["--auto-pilot"] --> V["source_evidence.py"] --> E["compose_automatic_qa.py"] --> F["dataset_validation.py"] --> G["split_dataset.py"]
  C --> H["--requirement-file"] --> I["design_source_search.py"] --> W["source_evidence.py"] --> J["local_model_backend.py"] --> K["design_plan_content.py"]
```

[生成入口](../src/data_pipeline/generate_dataset.py) · [Git 原文取证](../src/source_analysis/source_evidence.py) · [调用图](../src/source_analysis/discover_flows.py) · [自动选题](../src/qa_generation/automatic_question_generation.py) · [设计规则](../src/qa_generation/design_rules.py) · [三语组装](../src/qa_generation/compose_automatic_qa.py) · [外部需求](../src/qa_generation/requirement_design.py) · [源码检索](../src/source_analysis/design_source_search.py)

<a name="shared-fields"></a>
## 共享字段

| 字段 | 用途 |
|---|---|
| `schema_version` | `1.2.0` 保存有序推导。校验器兼容三语 `1.1.0` 和中英双语 `1.0.0` 的历史记录。 |
| `record_id` | 每条记录唯一。同一道题的三语版本各有自己的 `record_id`。 |
| `question_id` | 同一道题的所有语言版本共享。历史记录可省略该字段。 |
| `group_id` | 用于避免同源题出现在训练和测试两侧的来源组。 |
| `workflow_id` | `workflow_id` 标记业务流程，用于覆盖统计。 |
| `task_type` | `business_qa` 描述现有行为，`architecture_design` 提议改动。 |
| `language` | `zh-CN`、`en` 或 `hi`。源码符号和证据原样保留。 |
| `usage` | `generated_candidate` 表示生成记录，`reference_evaluation` 表示历史参考样例。 |
| `source` | 仓库地址和固定 Git 提交 SHA。 |
| `input` | 给模型的题目或设计需求。 |
| `evidence` | 每项包含记录内的 `evidence_id`、相对仓库根目录的 `file_path`、包含首尾的 `start_line` 和 `end_line`，以及原始 `code`。 |
| `output` | 预期回答。结构由 `task_type` 决定。 |

<a name="the-two-output-formats"></a>
## 业务题与设计题内容

业务题的 `answer` 直接回答问题，`facts[]` 引用支撑代码。`reasoning_trace[]` 按顺序记录每一步的 `condition_or_call`、`conclusion` 及对应 `evidence_ids`。

设计题的 `summary` 概括方案。`current_facts[]` 描述固定提交已有行为，`proposed_changes[]` 描述拟议改动，两者都使用 `statement` 和 `evidence_ids`。`constraints[]` 保存约束。`acceptance_checks[]` 每项用 `scenario` 写触发条件，用 `expected` 写可观察结果。`design_trace[]` 关联 `observation`、`constraint`、`decision` 和 `evidence_ids`。验收描述的是实施后可执行的测试。

<a name="optional-metadata-on-lookup-results"></a>
### 查询的可选元数据

程序根据响应声明和成功返回，分别分析主入口及每个变体。`lookup_response` 保存证据、响应形状和已知错误或空结果路径。

| 响应形状 | 开启 `includeLookupMeta=true` 时的拟议改动 |
|---|---|
| XML 或 JSON 顶层数组 | 保留状态码、媒体类型和正文，增加 `X-Lookup-Match: FOUND`。 |
| 已确认的 JSON 对象 | 保留状态码、媒体类型和已有字段，增加 `lookupMeta.matchState=FOUND`。 |
| 证据不足 | 记录缺口。能确认是 HTTP 响应时，可提议使用响应头来保留正文。若 HTTP 边界也未确认，先核实返回值和协议再决定元数据位置。 |

每个设计分别覆盖开关省略、显式关闭和开启且命中，以及源码支持的原有错误。只有源码明确成功返回空结果时，才生成 `EMPTY` 验收。

[设计规则示例](../outputs/killbill-regeneration-reference/design-rules.json)

<a name="validation-and-dataset-split"></a>
## 覆盖、校验与数据划分

调用图报告记录了 1,702 个已解析的 Java 文件。入选业务题覆盖 108 个 HTTP 入口和 2 个事件处理入口。设计题覆盖 48 个 HTTP 入口和 2 个事件处理入口。常见业务域包括付款、账户、目录、发票、订阅和服务包。50 道设计题涉及 19 类规则，包括字段投影、版本、重试、审计和顺序。这些数字展示了覆盖范围，也说明数据主要来自 HTTP 接口。

校验器检查 JSON Schema、证据 ID、相对仓库根目录的路径、含首尾的行号范围、源码原文，以及同题的三条语言记录是否一致。Git 复验确认片段和记录的关联，语义解释与方案设计另做评审。程序对等价操作和设计决策去重，把底层操作和核心证据相同的题放进同一来源组。

划分合并两类题，每个 `group_id` 只放一侧。程序用固定种子，以独立题数的 80/20 比例为目标，同时尽量匹配两题型比例。校验 `group_id`、`question_id` 和 `record_id` 无交集。训练和测试文件沿用原 JSONL 行，保持各自的相对顺序。目录改名后，`release-layout.json` 让清单继续使用历史 `source_batch`。

[校验器](../src/data_pipeline/dataset_validation.py) · [划分](../src/data_pipeline/split_dataset.py) · [正式生成报告](../outputs/killbill-formal-release/generation-report.json)

<a name="alpaca-export"></a>
## Alpaca 导出

Alpaca 导出沿用已有划分和行顺序。`instruction` 是原 `input`，Alpaca 的 `input` 是序列化的 `evidence`，Alpaca 的 `output` 是序列化的完整 `output` 对象。注册文件以 `prompt`、`query`、`response` 映射三列。重新划分会更新导出，只执行导出时原 JSONL 和清单不变。正式微调使用原格式。

[查看首次运行和导出命令](../README.zh-CN.md#first-run-setup)
