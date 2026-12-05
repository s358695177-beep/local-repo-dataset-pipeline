"""Manage workspace projects and run the repository pipeline without a model."""

import hashlib
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile

from data_pipeline.dataset_validation import LANGUAGES, validate_record
from data_pipeline.release_layout import batch_id
from data_pipeline.run_output import display_output_path as display_path, read_jsonl, windows_output_path
from data_pipeline.split_dataset import INPUTS
from model_runtime.astra_adapter_manager import digest, matching_batches
from qa_generation.question_answer import lookup_question
from qa_generation.requirement_design import detect_language
from source_analysis.git_source import repository_identity
from source_analysis.source_evidence import SourceEvidence


PIPELINE = "data_pipeline.generate_dataset"
WORKSPACE_FORMAT = {"format": "dataset-pipeline-workspace", "version": 1}
STARTER_COUNTS = (2, 2)
GITHUB_URL = re.compile(r"https://(?:www\.)?github\.com/([A-Za-z0-9-]+)/([A-Za-z0-9_.-]+)/?", re.I)
STAGES = {
    "create_run_directory": "Preparing the output folder...",
    "resolve_commit": "Verifying the pinned Git commit...",
    "flow_discovery": "Building the call graph...",
    "candidate_discovery": "Finding candidate questions...",
    "design_rules": "Building source-backed design rules...",
    "question_generation_and_validation": "Generating questions in three languages...",
    "release_validation": "Checking records and source references...",
    "publish": "Writing the question bank and report...",
    "dataset_split": "Splitting the dataset by source group...",
}


class WorkspaceError(ValueError):
    def __init__(self, message, **values):
        super().__init__(message.format(**values))
        self.message = message
        self.values = values


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", dir=path.parent, delete=False, encoding="utf-8", newline="\n") as stream:
        pending = Path(stream.name)
        try:
            json.dump(data, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
            stream.close()
            pending.replace(path)
        finally:
            pending.unlink(missing_ok=True)


def settings_path():
    base = Path(os.environ.get("LOCALAPPDATA") or (Path.home() / "AppData" / "Local"))
    return base / "DatasetPipeline" / "settings.json"


def last_workspace(settings):
    try:
        return Path(preferences(settings)["workspace"])
    except (KeyError, TypeError):
        return None


def preferences(settings):
    try:
        data = read_json(settings)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def git_process_options():
    return {
        "env": dict(os.environ, GIT_TERMINAL_PROMPT="0", LC_ALL="C", PYTHONIOENCODING="utf-8"),
        "encoding": "utf-8", "errors": "replace",
        "creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0),
    }


def git_output(command, description, *, timeout=30):
    result = subprocess.run(command, capture_output=True, timeout=timeout, **git_process_options())
    if result.returncode:
        raise WorkspaceError(description) from subprocess.CalledProcessError(
            result.returncode, command, result.stdout, result.stderr)
    return result.stdout.strip()


def checkout(path, revision="HEAD"):
    selected = path.resolve(strict=True)
    options = ["git", "--no-replace-objects", "-c", f"safe.directory={selected.as_posix()}"]
    main = git_output([*options, "-C", str(selected), "rev-parse", "--show-toplevel"],
                      "The selected folder is not a readable Git working tree.")
    repo = Path(main).resolve(strict=True)
    git = ["git", "--no-replace-objects", "-c", f"safe.directory={repo.as_posix()}", "-C", str(repo)]
    commit = git_output([*git, "rev-parse", "--verify", "--end-of-options", f"{revision}^{{commit}}"],
                        "The pinned Git commit could not be read.")
    return repo, git, commit, repository_identity(git, repo)


def github_url(value):
    match = GITHUB_URL.fullmatch(value.strip())
    if match:
        owner, name = match.groups()
        name = name.removesuffix(".git")
        if name not in {"", ".", ".."}:
            return f"https://github.com/{owner}/{name}.git"
    raise WorkspaceError("Enter a public GitHub repository URL such as https://github.com/owner/repository.")


def source_key(repository, repo):
    candidate = re.sub(r"^(?:git@github\.com:|ssh://git@github\.com/)", "https://github.com/", repository,
                       flags=re.I)
    if GITHUB_URL.fullmatch(candidate):
        return github_url(candidate).casefold()
    return os.path.normcase(str(repo))


@dataclass(frozen=True)
class Project:
    directory: Path
    name: str
    key: str
    repo: Path
    repository: str
    commit: str

    @property
    def output_root(self):
        return self.directory / "commits" / self.commit

    @property
    def source(self):
        return {"repo_url": self.repository, "commit_sha": self.commit}

    @classmethod
    def load(cls, path):
        data = read_json(path)
        directory = path.parent
        repo = Path(data["repo"])
        if ((not repo.is_absolute() and repo != Path("repository"))
                or not re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", data["commit"])):
            raise WorkspaceError("The project settings contain an invalid source path or commit.")
        return cls(directory, data["name"], data["key"], directory / repo, data["repository"], data["commit"])


@dataclass(frozen=True)
class Workspace:
    directory: Path

    @classmethod
    def create(cls, parent):
        directory = parent.resolve(strict=True) / "DatasetPipeline"
        try:
            directory.mkdir()
        except FileExistsError as error:
            raise WorkspaceError("This folder already exists. Choose Open workspace to use it.") from error
        (directory / "projects").mkdir()
        write_json(directory / "workspace.json", WORKSPACE_FORMAT)
        return cls(directory)

    @classmethod
    def open(cls, path):
        directory = path.resolve(strict=True)
        marker = directory / "workspace.json"
        if not marker.is_file() or read_json(marker) != WORKSPACE_FORMAT or not (directory / "projects").is_dir():
            raise WorkspaceError("Select the Dataset Pipeline workspace folder that contains workspace.json and projects.")
        return cls(directory)

    def projects(self):
        return sorted((Project.load(path) for path in self.directory.glob("projects/*/project.json")),
                      key=lambda project: (project.name.casefold(), project.key))

    def find(self, key, repo=None):
        return next((project for project in self.projects() if project.key == key or project.repo == repo), None)

    def project_path(self, name, key):
        slug = re.sub(r"[^a-z0-9]+", "-", name.casefold()).strip("-")[:48] or "repository"
        suffix = hashlib.sha256(key.encode("utf-8")).hexdigest()[:12]
        return self.directory / "projects" / f"{slug}-{suffix}"

    def save_project(self, directory, name, key, checkout_path, repository, commit):
        (directory / "adapters").mkdir(parents=True, exist_ok=True)
        location = checkout_path.relative_to(directory) if checkout_path.is_relative_to(directory) else checkout_path
        path = directory / "project.json"
        write_json(path, {"name": name, "key": key, "repo": str(location),
                          "repository": repository, "commit": commit})
        return Project.load(path)

    def add_local(self, folder):
        repo, _, commit, repository = checkout(folder)
        key = source_key(repository, repo)
        if existing := self.find(key, repo):
            return existing, False
        directory = self.project_path(repo.name, key)
        if directory.is_relative_to(repo):
            raise WorkspaceError("Choose a workspace outside the selected source repository.")
        return self.save_project(directory, repo.name, key, repo, repository, commit), True

    def add_github(self, value, progress):
        url = github_url(value)
        key = url.casefold()
        if existing := self.find(key):
            return existing, False
        name = url.rsplit("/", 1)[1].removesuffix(".git")
        directory = self.project_path(name, key)
        directory.mkdir(parents=True, exist_ok=True)
        clone = directory / "repository"
        progress("Cloning the public repository into {path}...", path=clone)
        if not clone.exists():
            git_output(["git", "-c", "credential.helper=", "-c", "core.askPass=", "clone", "--quiet", "--depth", "1",
                        "--config", "core.longpaths=true", "--", url, str(clone)],
                       "Could not clone the public GitHub repository. Check the URL and network.",
                       timeout=300)
        repo, _, commit, repository = checkout(clone)
        if source_key(repository, repo) != key:
            raise WorkspaceError("The existing checkout has a different source.")
        return self.save_project(directory, name, key, repo, repository, commit), True


def question_bank(project):
    for batch in matching_batches(windows_output_path(project.output_root), project.source):
        try:
            manifest = read_json(batch / "dataset" / "split-manifest.json")
            if (manifest["source_batch"] == batch_id(batch) and manifest["source"] == project.source
                    and set(manifest["input_sha256"]) == set(INPUTS)
                    and all(digest(batch / name) == sha for name, sha in manifest["input_sha256"].items())):
                return batch
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return None


def generate_bank(project, progress):
    if bank := question_bank(project):
        return bank
    command = [sys.executable, "-B", "-m", PIPELINE, "--repo", str(project.repo), "--commit", project.commit,
               "--auto-pilot", *map(str, STARTER_COUNTS), "--output-root", str(project.output_root), "--progress"]
    run_path = project.output_root
    options = git_process_options()
    source_root = str(Path(__file__).resolve().parents[1])
    python_path = options["env"].get("PYTHONPATH")
    options["env"]["PYTHONPATH"] = os.pathsep.join(filter(None, (source_root, python_path)))
    with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **options) as process:
        for raw in process.stdout:
            line = raw.strip()
            if line.startswith("Progress: "):
                progress(STAGES.get(line.removeprefix("Progress: "), "Preparing question bank..."))
            elif line.startswith("Run directory: "):
                run_path = line.removeprefix("Run directory: ")
        if process.wait():
            raise WorkspaceError("Question bank generation failed. Check the report in {path}.",
                                 path=display_path(run_path))
    bank = question_bank(project)
    if bank is None:
        raise WorkspaceError("The pipeline finished, but its verified question bank could not be opened.")
    return bank


def find_answer(project, question):
    bank = question_bank(project)
    if bank is None:
        raise WorkspaceError("Generate a question bank for this project first.")
    _, git, commit, repository = checkout(project.repo, project.commit)
    if repository != project.repository or commit != project.commit:
        raise WorkspaceError("The source checkout no longer matches this project's pinned repository and commit.")
    source = SourceEvidence(git, repository, commit=commit)
    report = {}
    row = lookup_question([bank], {"question": question, "language": detect_language(question)},
                          project.source, source, report)
    if report.get("rejected_corpus"):
        raise WorkspaceError("The local question bank could not be verified against the pinned source.")
    return row


def example_question(project):
    bank = question_bank(project)
    if bank is None:
        return None
    with (bank / "business-qa.jsonl").open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            if row["source"] == project.source and row["language"] == "en":
                validate_record(row)
                return row
    return None


def answer_language(project, record, language):
    if language not in LANGUAGES:
        raise ValueError("Unsupported language.")
    if language == record["language"]:
        return record
    bank = question_bank(project)
    if bank is None:
        raise WorkspaceError("The local question bank could not be verified against the pinned source.")
    filename = next(name for name, task in INPUTS.items() if task == record["task_type"])
    for candidate in read_jsonl(bank / filename):
        if candidate["question_id"] != record["question_id"] or candidate["language"] != language:
            continue
        validate_record(candidate)
        if any(candidate[key] != record[key] for key in ("source", "group_id", "evidence", "task_type")):
            raise WorkspaceError("The translated record does not match the original source evidence.")
        return candidate
    return None
