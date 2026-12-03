# Windows Desktop App

From the repository root, launch the app with the same Python environment as the data pipeline.

```powershell
.\.flow-venv\Scripts\python.exe -B src/desktop_app.py
```

Use **Get started**, then **Create workspace** to create `DatasetPipeline` under a parent folder, or **Open workspace** to open a previously created workspace. The app remembers the last workspace.

Use **+ Add local folder** for a Git working tree or **GitHub repository URL** for a public HTTPS repository. The app pins the current commit at addition. Local working trees stay in place. GitHub checkouts go under their project directories. The workspace groups projects by source, so projects with the same name can coexist.

After addition, the app displays the save location and starts a batch of two business questions and two design questions. All three language versions are saved. Valid question banks are reused on reopening. A project's artifacts are under `projects/<name-and-source-id>/commits/<commit>/<timestamp>/` and its adapter directory is `projects/<name-and-source-id>/adapters/`.

Choose a project and enter a question from its generated `business-qa.jsonl` or `architecture-design.jsonl` to check a known match. The app searches the bank in the question's language and shows the matched question and answer in the selected interface language. Select **Source evidence** to see the Git-verified excerpts and line numbers. On a miss it keeps the question and displays a local-bank message.

Use **Language** in the upper right to switch between English, 简体中文, and हिन्दी. English is the first-launch default. Selecting a project with a ready bank fills an example when the editor has no draft. An unedited example changes to the selected language. Editing makes it a draft that stays as entered. **Use an example** fills the editor with a bank question again.

The app remembers the language and keeps the selected project and open result during a switch. Both the example and the result use the same `question_id` across languages and keep the original source evidence. You can enter an English question while the interface is in Hindi and see the Hindi answer on a hit. The native folder picker uses the preferred language when the corresponding Windows language resources are installed.
