"""Check indexed source snippets against a fixed Git commit."""

import io
import subprocess
from pathlib import PurePosixPath

from data_pipeline.run_output import read_jsonl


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
