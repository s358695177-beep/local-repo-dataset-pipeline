"""Read exact source excerpts from a fixed Git commit."""

import io
import subprocess
from collections import defaultdict
from pathlib import PurePosixPath


class SourceEvidence:
    def __init__(self, git, repository, *, commit):
        self.git = git
        self.repository = repository
        self.commit = commit
        self.files = {}
        self.locations = {}
        self._java_paths = None

    def java_paths(self, filename):
        if self._java_paths is None:
            tree = subprocess.check_output(self.git + ["ls-tree", "-rz", "--full-tree", self.commit])
            self._java_paths = defaultdict(list)
            for entry in tree.split(b"\0")[:-1]:
                metadata, raw_path = entry.split(b"\t", 1)
                mode, kind, _ = metadata.split()
                if mode in {b"100644", b"100755"} and kind == b"blob" and raw_path.endswith(b".java"):
                    path = raw_path.decode("utf-8", errors="surrogateescape")
                    self._java_paths[PurePosixPath(path).name].append(path)
        return self._java_paths.get(filename, ())

    def file_lines(self, path):
        relative = PurePosixPath(path)
        if not relative.parts or relative.is_absolute() or ".." in relative.parts or ":" in path or "\\" in path:
            raise ValueError(f"Invalid Git path: {path}")
        if path not in self.files:
            blob = subprocess.check_output(self.git + ["cat-file", "blob", f"{self.commit}:{path}"])
            self.files[path] = io.BytesIO(blob).readlines()
        return self.files[path]

    def source_lines(self, path, start, end):
        lines = self.file_lines(path)
        if not 1 <= start <= end <= len(lines):
            raise ValueError(f"Invalid evidence range: {path}:{start}-{end}")
        return lines

    def verify_excerpt(self, excerpt):
        path, start, end = (excerpt[key] for key in ("file_path", "start_line", "end_line"))
        lines = self.source_lines(path, start, end)
        if b"".join(lines[start - 1:end]) != excerpt["code"].encode("utf-8"):
            raise ValueError(f"Stored evidence differs from fixed commit: {path}:{start}-{end}")

    def extract(self, key, path, start, end, provenance, markers=()):
        lines = self.source_lines(path, start, end)
        code = b"".join(lines[start - 1:end]).decode("utf-8")
        if not all(marker in code for marker in markers):
            raise ValueError(f"Reviewed rule no longer matches {path}:{start}-{end}")
        evidence = {"evidence_id": key, "file_path": path, "start_line": start,
                    "end_line": end, "code": code}
        self.locations[key] = {"evidence": evidence, "provenance": provenance,
                               "code_source": "fixed_git_commit"}
        return evidence
