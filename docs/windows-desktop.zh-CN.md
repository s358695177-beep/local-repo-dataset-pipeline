# Windows 桌面工具

[English](windows-desktop.md) · **简体中文** · [हिन्दी](windows-desktop.hi.md)

在仓库根目录，使用数据流水线的 Python 环境启动应用。

```powershell
.\.flow-venv\Scripts\python.exe -B src/desktop_app.py
```

点击 **Get started**，再用 **Create workspace** 在选定父目录下创建 `DatasetPipeline`，或用 **Open workspace** 打开以前创建的工作区。应用会记住上次使用的工作区。

用 **+ Add local folder** 添加本地 Git 工作树，或用 **GitHub repository URL** 添加公开 HTTPS 仓库。添加时固定当前提交。本地工作树保留在原路径，GitHub 仓库克隆到各自项目目录。工作区按仓库来源区分项目，同名项目可以并存。

添加后，应用显示保存位置，随后生成两道业务题和两道设计题，并保存全部三语版本。再次打开时复用可用题库。项目生成产物位于 `projects/<name-and-source-id>/commits/<commit>/<timestamp>/`，项目适配器目录为 `projects/<name-and-source-id>/adapters/`。

选择一个项目，从生成的 `business-qa.jsonl` 或 `architecture-design.jsonl` 输入一道已有题以验证命中。应用按提问语言检索，命中后按当前界面语言显示对应题面和答案。点击 **Source evidence** 查看已核对的 Git 原文和行号。

## 模型设置与返回提问

题库首次生成成功后会打开 **Model settings**，可选择 **Download and fine-tune** 或 **Skip for now**。稍后也可在项目中重新打开此页面。题库命中直接作答；未命中时，匹配的 Astra 适配器用当前界面语言作答。若需设置，弹窗会说明缺少模型文件还是需要微调。点击 **Back to question** 可保留草稿并返回，下载和训练均不会启动。

- 共享基础模型位于 `<workspace>/models/Qwen2.5-1.5B-Instruct/`。如果已有本地模型，兼容的磁盘卷上使用硬链接，否则复制文件。没有兼容的本地文件时，经用户同意下载公开 Qwen 权重。
- 项目适配器位于 `projects/<project>/adapters/<timestamp>/astra-training/`。复用前核对仓库、提交、已核验训练集和清单的哈希、基础模型指纹及转换后的适配器权重。可复用桌面导出及符合条件的历史正式适配器。复用历史 Kill Bill 适配器时，将原批次 `20261202-200009-889082` 的数据复制到项目的固定提交目录中，保留批次名和划分文件内容。将原运行报告及本地模型保留在报告记录的位置，便于导入前确认权重来源。
- 用户同意后在后台准备模型，界面显示模型导入或下载、Astra 训练、适配器重载及生成答案的进度。为未命中的问题完成设置后，自动重试一次。失败时保留输入和题库，可点击 **Ask** 或 **Model settings** 重试。训练日志与设置错误保存在该次适配器目录。新生成答案、源码证据和推理报告写入 `projects/<project>/answers/<commit>/<timestamp>/`。

模型推理与训练使用现有 `.train-venv`。Astra 训练需要支持 BF16 的 CUDA GPU。查询本地题库只需数据流水线环境。[训练环境和本地权重准备](../README.zh-CN.md#本地模型与适配器准备)

用右上角 **Language** 在 English、简体中文和 हिन्दी 之间切换。首次启动默认英文。选择有题库的项目时，如果编辑框没有草稿，应用会填入示例。未编辑的示例随界面语言切换，编辑后按草稿原样保留。点击 **Use an example** 可重新填入题库示例。

应用记住语言，切换时保留所选项目与打开的结果。示例和显示结果跨语言沿用同一 `question_id`，并保留原始源码证据。即使在印地语界面输入英文问题，命中时也会展示印地语答案。已安装相应 Windows 语言资源时，原生文件夹选择器使用相应语言。

## Windows 实测

已在 Windows 和 CUDA 环境验证题库命中、未命中后跳过且保留草稿、复用已有基础模型及匹配 Astra 适配器推理、训练后重载并自动重试、再次复用该适配器，以及 Kill Bill 与 Spring Petclinic 的项目隔离。训练记录含 4 次优化器更新，并核验了重载的 112 个适配器张量。首次模型下载由[桌面模型测试](../tests/test_desktop_models.py)模拟验证。完整 Python 回归 65 项通过。本次交付 Python 源码，暂未打包 EXE。使用以上命令启动。
