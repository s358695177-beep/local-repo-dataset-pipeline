"""Generate source-verified dataset candidates from a local checkout."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from jsonschema import ValidationError

from data_pipeline.dataset_validation import validate_release
from data_pipeline.run_output import (
    OUTPUT_ROOT, create_run_directory, display_output_path, publish, publish_question, windows_output_path,
)
from data_pipeline.split_dataset import split_dataset
from model_runtime.astra_adapter_manager import matching_batches, resolve_adapter
from qa_generation.automatic_question_generation import design_rules, gather, generate_pilot
from qa_generation.question_answer import answer_miss, lookup_question, read_question
from qa_generation.requirement_design import generate_requirement, read_requirement
from source_analysis.discover_flows import discover
from source_analysis.scan_source import repository_identity, scan
from source_analysis.source_evidence import SourceEvidence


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
