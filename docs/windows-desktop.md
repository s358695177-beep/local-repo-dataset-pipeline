# Windows Desktop App

From the repository root, launch the app with the same Python environment as the data pipeline.

```powershell
.\.flow-venv\Scripts\python.exe -B src/desktop_app.py
```

Use **Get started**, then **Create workspace** to create `DatasetPipeline` under a parent folder, or **Open workspace** to open a previously created workspace. The app remembers the last workspace.

Use **+ Add local folder** for a Git working tree or **GitHub repository URL** for a public HTTPS repository. The app pins the current commit at addition. Local working trees stay in place. GitHub checkouts go under their project directories. The workspace groups projects by source, so projects with the same name can coexist.

After addition, the app displays the save location and starts a batch of two business questions and two design questions. All three language versions are saved. Valid question banks are reused on reopening. A project's artifacts are under `projects/<name-and-source-id>/commits/<commit>/<timestamp>/` and its adapter directory is `projects/<name-and-source-id>/adapters/`.

Choose a project and enter a question from its generated `business-qa.jsonl` or `architecture-design.jsonl` to check a known match. The app searches the bank in the question's language and shows the matched question and answer in the selected interface language. Select **Source evidence** to see the Git-verified excerpts and line numbers.

## Model setup and returning to a question

The first successful generation opens **Model settings** with **Download and fine-tune** and **Skip for now**. You can reopen the settings from the project later. A local-bank hit answers directly. On a miss, a matching Astra adapter answers in the selected interface language. When setup is needed, the dialog explains whether it needs model files or fine-tuning. Use **Back to question** to keep the draft without starting either operation.

- The shared base model is `<workspace>/models/Qwen2.5-1.5B-Instruct/`. Setup reuses the installed model when available, using hard links on a compatible volume or copying the files otherwise. If no compatible local files are available, approved setup downloads the public Qwen checkpoint.
- Per-project adapters are under `projects/<project>/adapters/<timestamp>/astra-training/`. Reuse checks the repository, commit, verified training split and manifest hashes, base-model fingerprint, and converted adapter weights. Existing desktop exports and eligible historical formal adapters can be reused. For the historical Kill Bill adapter, place a copy of the original `20261202-200009-889082` batch data under that project's pinned commit directory, retaining the batch name and split bytes. Keep the original release report and local model at their recorded paths so the app can verify the original export before importing it.
- Approved setup runs in the background. The app reports model import or download, Astra training, adapter reload, and answer generation. After setup for a missed question, it retries that question once automatically. On failure, the input and bank stay available. Use **Ask** or **Model settings** to retry. Training logs and setup errors are saved with the adapter attempt. Generated answers, source evidence, and inference reports are under `projects/<project>/answers/<commit>/<timestamp>/`.

Model inference and training use the existing `.train-venv`. Astra training requires a CUDA GPU with BF16 support. The local-bank path works with the data pipeline environment on its own. [Training environment and local checkpoint setup](../README.zh-CN.md#本地模型与适配器准备)

Use **Language** in the upper right to switch between English, 简体中文, and हिन्दी. English is the first-launch default. Selecting a project with a ready bank fills an example when the editor has no draft. An unedited example changes to the selected language. Editing makes it a draft that stays as entered. **Use an example** fills the editor with a bank question again.

The app remembers the language and keeps the selected project and open result during a switch. Both the example and the result use the same `question_id` across languages and keep the original source evidence. You can enter an English question while the interface is in Hindi and see the Hindi answer on a hit. The native folder picker uses the preferred language when the corresponding Windows language resources are installed.
