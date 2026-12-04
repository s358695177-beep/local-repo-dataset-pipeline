"""Read and publish run artifacts and handle their output paths."""

import json
import os
from contextlib import ExitStack
from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile


OUTPUT_ROOT = Path(__file__).resolve().parents[2] / "outputs"


def windows_output_path(path):
    """Allow nested output paths when Windows long path support is disabled."""
    value = str(path)
    if os.name != "nt" or value.startswith("\\\\?\\"):
        return path
    if value.startswith("\\\\"):
        return Path("\\\\?\\UNC\\" + value[2:])
    return Path("\\\\?\\" + value)


def display_output_path(path):
    value = str(path)
    if value.startswith("\\\\?\\UNC\\"):
        return "\\\\" + value[8:]
    return value.removeprefix("\\\\?\\")


def read_jsonl(path):
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            yield json.loads(line)


def publish(output, datasets, report):
    output.mkdir(parents=True, exist_ok=True)
    with ExitStack() as cleanup:
        staged = []
        artifacts = [(name, rows, None) for name, rows in datasets.items()]
        artifacts.append(("generation-report.json", [report], 2))
        for name, rows, indent in artifacts:
            with NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=output,
                                    prefix=f".{name}-", suffix=".tmp", delete=False) as stream:
                path = Path(stream.name)
                cleanup.callback(path.unlink, missing_ok=True)
                for row in rows:
                    stream.write(json.dumps(row, ensure_ascii=False, indent=indent) + "\n")
            staged.append((path, output / name))
        for path, target in staged:
            path.replace(target)


def create_run_directory(parent):
    parent.mkdir(parents=True, exist_ok=True)
    while True:
        output = parent / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        try:
            output.mkdir()
        except FileExistsError:
            continue
        return output


def publish_question(output, row, report):
    report.update(status="generated", task_type=row["task_type"],
                  totals={"independent_questions": 1, "record_count": 1, "language_records": {row["language"]: 1}})
    report.setdefault("verification", {}).update(schema_and_references=1, fixed_commit_evidence_spans=len(row["evidence"]))
    publish(output, {"question-answer.jsonl": [row]}, report)
    print(json.dumps({"commit": report["commit"], "output": str(output), "route": report["question_route"],
                      "task_type": row["task_type"], "language": row["language"], "record_id": row["record_id"]},
                     ensure_ascii=True))
