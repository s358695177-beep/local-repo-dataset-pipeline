# Dataset Pipeline

**English** · [简体中文](README.zh-CN.md)

Submission for **2025 Interview Homework D**. The pipeline turns a pinned Java Git checkout into source-grounded business questions and software design tasks in Simplified Chinese, English, and Hindi. Each record includes evidence from the pinned commit.

Start with the [English reviewer guide](docs/reviewer-guide.en.md) for the assignment checklist, PowerShell commands, and examples.

| Release | What to review |
|---|---|
| First-pass generation · `20261203-085409-537854` | 160 questions, 480 records across three languages, and 627 Git evidence spans. [Design JSONL](outputs/20261203-085409-537854/architecture-design.jsonl) · [Independent verification](outputs/20261203-085409-537854/delivery-verification.json) |
| Item-by-item static revision · `20261203-081908-448784` | Review and resolution of 54 findings. [Revision notes](docs/data-quality-revision.md) · [Revision report](outputs/20261203-081908-448784/revision-report.json) |
| Original fine-tuning batch · `20261202-200009-889082` | The data and split used for the recorded LoRA and Astra runs. [Split manifest](outputs/20261202-200009-889082/dataset/split-manifest.json) · [Training and evaluation report](outputs/20261202-200009-889082/finetuning/run-report.json) |

All 57 Python regression tests passed. The item-by-item static review records **0** post-implementation tests for the proposed Kill Bill changes. [Acceptance checklist in Chinese](docs/submission-checklist.md)
