"""Generate source-verified dataset candidates from a local checkout."""

import argparse
import io
import json
import os
import subprocess
import sys
from contextlib import ExitStack
from datetime import datetime
from pathlib import Path, PurePosixPath
from tempfile import NamedTemporaryFile

from jsonschema import ValidationError

from astra_adapter_manager import matching_batches, resolve_adapter
from automatic_question_generation import design_rules, gather, generate_pilot
from dataset_validation import validate_release
from discover_flows import discover
from question_answer import answer_miss, lookup_question, read_question
from requirement_design import generate_requirement, read_requirement
from scan_source import repository_identity, scan
from split_dataset import split_dataset


OUTPUT_ROOT = Path(__file__).resolve().parents[1] / "outputs"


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


class SourceEvidence:
    def __init__(self, git, repository, index, embedded=None, *, commit):
        self.git = git
        self.repository = repository
        self.commit = commit
        self.index = index
        self.embedded = embedded or {}
        self.index_fragments = None
        self.files = {}
        self.locations = {}

    def fragment(self, ids, start, end):
        def covering(rows):
            for identifier in ids:
                row = rows.get(identifier)
                if (row and row.get("text") and row["start_line"] <= start <= end <= row["end_line"]):
                    if (row["fragment_id"] != identifier or row["repository"] != self.repository
                            or row["commit"] != self.commit):
                        raise ValueError(f"Fragment metadata mismatch: {identifier}")
                    return row
            return None

        row = covering(self.embedded)
        if row:
            return row, "flow_graph"
        if self.index is None:
            raise ValueError(f"Flow graph is missing source text for fragment IDs: {', '.join(ids)}")
        row = covering(self.load_index())
        if row is None:
            raise ValueError(f"Source index lacks original text for fragment IDs: {', '.join(ids)}")
        return row, "source_index"

    def load_index(self):
        if self.index_fragments is None and self.index is not None:
            fragments = {}
            for fragment in read_jsonl(self.index):
                if fragment["repository"] != self.repository or fragment["commit"] != self.commit:
                    raise ValueError("Source index repository or commit mismatch")
                identifier = fragment["fragment_id"]
                if identifier in fragments:
                    raise ValueError(f"Duplicate source fragment: {identifier}")
                fragments[identifier] = fragment
            self.index_fragments = fragments
        return self.index_fragments or {}

    def fragment_ids_for(self, path, start, end):
        return [key for rows in (self.embedded, self.load_index()) for key, row in rows.items()
                if row["path"] == path and row["start_line"] <= start <= end <= row["end_line"]]

    def source_lines(self, path, start, end):
        relative = PurePosixPath(path)
        if relative.is_absolute() or ".." in relative.parts or ":" in path or "\\" in path:
            raise ValueError(f"Invalid Git path: {path}")
        if path not in self.files:
            blob = subprocess.check_output(self.git + ["show", f"{self.commit}:{path}"])
            self.files[path] = io.BytesIO(blob).readlines()
        lines = self.files[path]
        if not 1 <= start <= end <= len(lines):
            raise ValueError(f"Invalid evidence range: {path}:{start}-{end}")
        return lines

    def verify_excerpt(self, excerpt):
        path, start, end = (excerpt[key] for key in ("file_path", "start_line", "end_line"))
        lines = self.source_lines(path, start, end)
        if b"".join(lines[start - 1:end]) != excerpt["code"].encode("utf-8"):
            raise ValueError(f"Stored evidence differs from fixed commit: {path}:{start}-{end}")

    def extract(self, key, path, start, end, ids, provenance, markers=()):
        fragment, code_source = self.fragment(ids, start, end)
        lines = self.source_lines(path, start, end)
        first, last = fragment["start_line"], fragment["end_line"]
        if (fragment["path"] != path or not 1 <= first <= last <= len(lines)
                or fragment["text"].encode("utf-8") != b"".join(lines[first - 1:last])):
            raise ValueError(f"Fragment disagrees with fixed commit: {fragment['fragment_id']}")
        fragment_lines = io.BytesIO(fragment["text"].encode("utf-8")).readlines()
        code = b"".join(fragment_lines[start - first:end - first + 1]).decode("utf-8")
        if not all(marker in code for marker in markers):
            raise ValueError(f"Reviewed rule no longer matches {path}:{start}-{end}")
        evidence = {"evidence_id": key, "file_path": path, "start_line": start,
                    "end_line": end, "code": code}
        self.locations[key] = {"evidence": evidence, "fragment_ids": [fragment["fragment_id"]],
                               "provenance": provenance, "code_source": code_source}
        return evidence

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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--commit", default="HEAD", help="Git revision to resolve in the input repository")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--auto-pilot", nargs=2, type=int, metavar=("QA_COUNT", "DESIGN_COUNT"),
                      help="Automatically generate QA and design candidates in Chinese, English, and Hindi")
    mode.add_argument("--requirement-file", type=Path, help="Ground a natural-language JSON requirement in source")
    mode.add_argument("--question-file", type=Path, help="Answer a local business or design question offline")
    parser.add_argument("--question-data-root", type=Path, help="Directory of published batches (defaults to outputs)")
    parser.add_argument("--output-root", type=Path, help="Parent directory for the timestamped run (defaults to outputs)")
    parser.add_argument("--progress", action="store_true", help="Print pipeline stage names as the run progresses")
    args = parser.parse_args()
    if args.question_data_root is not None and args.question_file is None:
        parser.error("--question-data-root requires --question-file")
    stage, output = "resolve_source", None
    report = {"requested_revision": args.commit}

    def begin(name):
        nonlocal stage
        stage = name
        if args.progress:
            print(f"Progress: {name}", flush=True)

    try:
        repo = args.repo.resolve(strict=True)
        git = ["git", "--no-replace-objects", "-c", f"safe.directory={repo.as_posix()}", "-C", str(repo)]
        root = Path(subprocess.check_output(git + ["rev-parse", "--show-toplevel"])
                    .decode("utf-8").strip()).resolve()
        output_root = Path(display_output_path(args.output_root or OUTPUT_ROOT)).resolve()
        if output_root.is_relative_to(root):
            raise ValueError("The pipeline output root is inside the input repository")
        if args.output_root is not None:
            output_root = windows_output_path(output_root)
        begin("create_run_directory")
        output = create_run_directory(output_root)
        report["output"] = str(output)
        print(f"Run directory: {output}", flush=True)
        begin("resolve_commit")
        commit = subprocess.check_output(git + ["rev-parse", "--verify", "--end-of-options",
                                                f"{args.commit}^{{commit}}"], stderr=subprocess.PIPE).decode("ascii").strip()
        repository = repository_identity(git, root)
        report.update(commit=commit, repository=repository)
        request = None
        question, adapter = None, None
        if args.question_file is not None:
            stage = "question_file"
            report.update(mode="question_file", question_phase="question_input",
                          command=[sys.executable, "-B", *sys.argv])
            question = read_question(args.question_file)
            (output / "question-input.json").write_text(json.dumps(question, ensure_ascii=False, indent=2) + "\n",
                                                       encoding="utf-8")
            source_identity = {"repo_url": repository, "commit_sha": commit}
            data_root = (args.question_data_root or OUTPUT_ROOT).resolve()
            batches = matching_batches(data_root, source_identity)
            report.update(question_phase="corpus_lookup", question_batches=[str(batch) for batch in batches],
                          question_data_root=str(data_root))
            git_source = SourceEvidence(git, repository, None, commit=commit)
            hit = lookup_question(batches, question, source_identity, git_source, report)
            if hit is not None:
                publish_question(output, hit, report)
                return
            report["question_phase"] = "model_startup"
            adapter = resolve_adapter(batches, data_root, source_identity, report)
        if args.requirement_file is not None:
            stage = "requirement_input"
            request = read_requirement(args.requirement_file)
            (output / "requirement-input.json").write_text(
                json.dumps(request, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
            report.update(mode="requirement_file", requirement_input="requirement-input.json")

        begin("source_scan")
        scan_dir = output / "source-scan"
        scan_report = scan(repo, commit, scan_dir, 120, 20)
        index = scan_dir / "source-index.jsonl"
        report["source_scan"] = {key: scan_report[key] for key in ("scanned_files", "fragment_count")}

        begin("flow_discovery")
        graph_dir = output / "flow-discovery"
        flow_report = discover(repo, commit, index, graph_dir)
        graph = json.loads((graph_dir / "flow-discovery.json").read_text(encoding="utf-8"))
        if graph["commit"] != commit or graph["repository"] != repository:
            raise ValueError("Flow graph repository or commit differs from the input Git checkout")
        report["flow_discovery"] = {key: flow_report[key] for key in ("entries", "traced_states")}
        source = SourceEvidence(git, repository, index, commit=commit)

        begin("candidate_discovery")
        topics, scan_rejects = gather(graph, source)
        if question is not None:
            stage = "question_file"
            report["question_phase"] = "model_startup"
            row = answer_miss(graph, source, topics, question, report, adapter)
            if report.get("model_backend", {}).get("adapter_path") != str(adapter):
                raise ValueError("Offline backend did not confirm the selected adapter was loaded")
            if report.get("model_backend", {}).get("adapter_reload", 0) <= 0:
                raise ValueError("Offline backend did not verify reloaded adapter tensors")
            report["question_phase"] = "completed"
            publish_question(output, row, report)
            return
        begin("design_rules")
        rules_path = output / "design-rules.json"
        if request is None:
            designs, rule_rejects = design_rules(graph, source, topics, rules_path)
            begin("question_generation_and_validation")
            datasets, generation = generate_pilot(graph, source, *args.auto_pilot, topics=topics,
                                                   scan_rejects=scan_rejects, designs=designs,
                                                   rule_rejects=rule_rejects)
            report.update(generation)
        else:
            stage = "requirement_matching"
            datasets, designs = generate_requirement(graph, source, topics, request, report)
            rules_path.write_text(json.dumps({
                "schema_version": 1, "source": {"repo_url": repository, "commit_sha": commit},
                "rules": [rule for _, _, rule in designs],
            }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        begin("release_validation")
        languages = {} if request is None else {"languages": request["output_languages"]}
        report["verification"].update(validate_release(datasets, report, designs, **languages))
        shortages = {task: count["shortfall"] for task, count in report["counts"].items() if count["shortfall"]}
        report["status"] = "shortfall" if shortages else "generated"
        begin("publish")
        if shortages:
            report["failure"] = {"stage": "question_generation_and_validation",
                                 "reason": "Candidate pool exhausted after deduplication and evidence validation",
                                 "shortfalls": shortages}
        if request is not None:
            datasets = {"architecture-design.jsonl": datasets["architecture-design.jsonl"]}
        publish(output, datasets, report)
        if not shortages and request is None:
            begin("dataset_split")
            manifest = split_dataset(output)
            report["dataset_split"] = {"manifest": "dataset/split-manifest.json", "seed": manifest["seed"],
                                       **{side: {field: stats[field] for field in ("questions", "records")}
                                          for side, stats in manifest["splits"].items()}}
            stage = "publish_split_report"
            publish(output, {}, report)
    except (OSError, ValueError, KeyError, ValidationError, subprocess.CalledProcessError) as error:
        reason = str(error)
        if stage == "requirement_matching":
            stage = report.get("requirement_phase", stage)
            report["model_called"] = bool(report.get("model_backend", {}).get("calls"))
        if stage == "question_file":
            stage = report.get("requirement_phase", report.get("question_phase", stage))
            report["model_called"] = bool(report.get("model_backend", {}).get("calls"))
        if isinstance(error, subprocess.CalledProcessError) and error.stderr:
            reason = error.stderr.decode("utf-8", errors="replace").strip() or reason
        if output is not None:
            report.update(status="failed", failure={"stage": stage, "reason": reason})
            try:
                publish(output, {}, report)
            except OSError as write_error:
                reason += f" (could not write report: {write_error})"
        parser.exit(1, f"Failed at {stage}: {reason}\nRun directory: {output or 'not created'}\n")
    print(json.dumps({"commit": commit, "output": str(output), **report["totals"]}, ensure_ascii=True))
    if shortages:
        parser.exit(1, f"Failed at question_generation_and_validation: {report['failure']['reason']}. "
                       f"Shortfalls: {shortages}\nRun directory: {output}\n")


if __name__ == "__main__":
    main()
