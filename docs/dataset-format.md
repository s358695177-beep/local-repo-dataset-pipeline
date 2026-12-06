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

<a name="implementation-and-test-map"></a>
## 实现步骤与测试映射

- **自动批量出题。** 按规则生成（3-1）、校验（4-1）、写出（1-2），达到目标题量后划分数据（4-2）。
- **按需求设计。** 先定位相关源码（2-4），再生成方案（3-5、3-6）。
- **题库查答。** 按当前仓库和提交查询（3-7）。命中并核验后直接返回，跳过调用图构建（2-2）。未命中时先准备匹配的 Astra 适配器（5-4），再分析源码（2）并做本地推理（3-8）。

<table>
  <thead>
    <tr>
      <th width="245" scope="col">步⁠骤</th>
      <th scope="col">Python 包或文件</th>
      <th scope="col">用途</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>1 入口与任务分派</strong></td>
      <td><code>src/data_pipeline/</code></td>
      <td>接收输入、分派任务，并管理每次运行的目录和输出文件。</td>
    </tr>
    <tr>
      <td>1-1</td>
      <td><code>src/data_pipeline/generate_dataset.py</code></td>
      <td>读取输入并分派到选定的流程。</td>
    </tr>
    <tr>
      <td>1-2</td>
      <td><code>src/data_pipeline/run_output.py</code></td>
      <td>创建带时间戳的运行目录，处理输出路径，写出记录和生成报告。</td>
    </tr>
    <tr>
      <td><strong>2 分析代码仓</strong></td>
      <td><code>src/source_analysis/</code></td>
      <td>读取固定提交，构建 Java 调用图，定位源码证据。</td>
    </tr>
    <tr>
      <td>2-1</td>
      <td><code>src/source_analysis/git_source.py</code></td>
      <td>识别仓库，读取 Git 中保存的文件原始字节。</td>
    </tr>
    <tr>
      <td>2-2</td>
      <td><code>src/source_analysis/discover_flows.py</code></td>
      <td>解析 Java，索引类和方法，解析调用目标，从业务入口追踪可达代码。</td>
    </tr>
    <tr>
      <td>2-3</td>
      <td><code>src/source_analysis/source_evidence.py</code></td>
      <td>按文件和行号从固定提交提取源码，比对引文与 Git 原文。</td>
    </tr>
    <tr>
      <td>2-4</td>
      <td><code>src/source_analysis/design_source_search.py</code></td>
      <td>按相关程度查找入口并追踪调用，为需求或问题定位实现证据。</td>
    </tr>
    <tr>
      <td><strong>3 生成问答与设计方案</strong></td>
      <td><code>src/qa_generation/</code><br><code>src/model_runtime/</code><br><code>finetuning/</code></td>
      <td>按规则批量出题，根据给定需求拟定设计，从题库查答，并在需要时使用本地推理。</td>
    </tr>
    <tr>
      <td>3-1</td>
      <td><code>src/qa_generation/automatic_question_generation.py</code></td>
      <td>从调用图筛选业务流程和设计案例，去重后按规则组装记录。自动批量出题无需调用本地模型。</td>
    </tr>
    <tr>
      <td>3-2</td>
      <td><code>src/qa_generation/lookup_response.py</code></td>
      <td>识别 Java 查询响应的状态码、媒体类型和响应体结构，为可选元数据设计规则提供依据。</td>
    </tr>
    <tr>
      <td>3-3</td>
      <td><code>src/qa_generation/design_rules.py</code></td>
      <td>根据源码流程中的操作和条件推断设计方案的机制和适用范围。</td>
    </tr>
    <tr>
      <td>3-4</td>
      <td><code>src/qa_generation/compose_automatic_qa.py</code></td>
      <td>用同一组有源码支持的事实、规则和证据，组装三语业务答案和设计方案。</td>
    </tr>
    <tr>
      <td>3-5</td>
      <td><code>src/qa_generation/requirement_design.py</code></td>
      <td>读取需求，调用 2-4 定位相关源码，再把证据交给 3-6 生成设计。需要推理时，通过 3-8 调用 3-9。</td>
    </tr>
    <tr>
      <td>3-6</td>
      <td><code>src/qa_generation/design_plan_content.py</code></td>
      <td>生成并校验一份共用的设计方案，再按请求的语言写出方案及源码引用。</td>
    </tr>
    <tr>
      <td>3-7</td>
      <td><code>src/qa_generation/question_answer.py</code></td>
      <td>在当前仓库和 Git 提交对应的题库中查答，并核验匹配答案的源码证据。命中时由 1-1 返回已有答案，跳过调用图构建（2-2）。未命中时，1-1 先通过 5-4 准备适配器，再完成源码分析（2），然后由本步骤通过 3-8 生成回答。</td>
    </tr>
    <tr>
      <td>3-8</td>
      <td><code>src/model_runtime/local_model_client.py</code></td>
      <td>启动 3-9 本地子进程，按行用 JSON 发送模型请求和接收结果。</td>
    </tr>
    <tr>
      <td>3-9</td>
      <td><code>finetuning/local_model_backend.py</code></td>
      <td>加载本地基础模型以及传入的 Astra 适配器，执行推理并返回生成文本。</td>
    </tr>
    <tr>
      <td><strong>4 数据交付</strong></td>
      <td><code>src/data_pipeline/</code></td>
      <td>负责数据校验、划分、导出、复验和修订，复用 1-2 写出运行产物。</td>
    </tr>
    <tr>
      <td>4-1</td>
      <td><code>src/data_pipeline/dataset_validation.py</code></td>
      <td>校验记录 Schema、源码证据引用和各语言版本之间的一致性。</td>
    </tr>
    <tr>
      <td>4-2</td>
      <td><code>src/data_pipeline/split_dataset.py</code></td>
      <td>确保同一来源组只进入一侧，写出训练集和测试集 JSONL、划分清单以及 Alpaca 文件。</td>
    </tr>
    <tr>
      <td>4-3</td>
      <td><code>src/data_pipeline/release_layout.py</code></td>
      <td>交付目录移动后，仍能找到历史批次标识和共用文件。</td>
    </tr>
    <tr>
      <td>4-4</td>
      <td><code>src/data_pipeline/verify_release.py</code></td>
      <td>提供独立复验入口，用固定源码复核记录和证据，如有划分则一并核对。</td>
    </tr>
    <tr>
      <td>4-5</td>
      <td><code>src/data_pipeline/revise_dataset.py</code></td>
      <td>提供独立修订入口，应用人工复核后的修正，重新核对数据并写出新批次。</td>
    </tr>
    <tr>
      <td><strong>5 可选微调与评估</strong></td>
      <td><code>finetuning/</code><br><code>src/model_runtime/</code></td>
      <td>训练和评估模型适配器，并为本地查答准备匹配的 Astra 适配器。</td>
    </tr>
    <tr>
      <td>5-1</td>
      <td><code>finetuning/train_and_evaluate.py</code></td>
      <td>用 LoRA 和 Astra 微调 Qwen，并组织基础模型和两个适配器的评估。</td>
    </tr>
    <tr>
      <td>5-2</td>
      <td><code>finetuning/smoke_test.py</code></td>
      <td>运行小规模 CUDA 训练和重载检查，并提供数据编码、Astra 校准和适配器导出的共用函数。</td>
    </tr>
    <tr>
      <td>5-3</td>
      <td><code>finetuning/evaluation.py</code></td>
      <td>在测试集生成答案，执行确定性检查，并导出供人工评审的材料。</td>
    </tr>
    <tr>
      <td>5-4</td>
      <td><code>src/model_runtime/astra_adapter_manager.py</code></td>
      <td>核对训练批次和适配器兼容性。复用匹配的适配器，或在需要训练且前提满足时调用 5-5。</td>
    </tr>
    <tr>
      <td>5-5</td>
      <td><code>finetuning/train_question_astra.py</code></td>
      <td>用匹配数据为离线问答训练 Astra，导出适配器并验证可以重载。</td>
    </tr>
  </tbody>
</table>

### 配套测试

| 对&#8288;应&#8288;步&#8288;骤 | Python 文件 | 覆盖内容 |
| --- | --- | --- |
| 1-1 | `tests/test_generate_dataset.py` | 生成入口，包括先校验再写出和划分。 |
| 2-2 | `tests/test_discover_flows.py` | 调用目标解析、回调和未确认的候选。 |
| 3-1 | `tests/test_automatic_question_generation.py` | 业务和设计规则、去重和三语证据对齐。 |
| 3-5 | `tests/test_requirement_design.py` | 需求输入、源码检索和设计约定。 |
| 3-7 | `tests/test_question_answer.py` | 题库命中、证据核验和未命中后的适配器准备。 |
| 4-1 | `tests/test_dataset_format.py` | 记录 Schema、语言覆盖和引用校验。 |
| 4-2 | `tests/test_split_dataset.py` | 来源组划分、划分可复现性和 Alpaca 导出。 |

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

[首次运行命令](../README.zh-CN.md#first-run-setup) · [Alpaca 导出命令](../README.zh-CN.md#题库查询和-alpaca-导出)
