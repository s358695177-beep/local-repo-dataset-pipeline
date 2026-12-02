"""Extract line-addressable evidence from a fixed Git commit."""

import argparse
import hashlib
import json
import re
import subprocess
from contextlib import ExitStack
from pathlib import Path
from tempfile import NamedTemporaryFile


def read_blob(process, oid):
    process.stdin.write(oid + b"\n")
    process.stdin.flush()
    header = process.stdout.readline().split()
    if len(header) != 3 or header[:2] != [oid, b"blob"]:
        raise ValueError(f"Unexpected Git blob header for {oid.decode('ascii')}")
    size = int(header[2])
    data = process.stdout.read(size)
    if len(data) != size or process.stdout.read(1) != b"\n":
        raise ValueError(f"Incomplete Git blob {oid.decode('ascii')}")
    return data


def skip_reason(data):
    if not data:
        return "empty_file"
    if re.search(rb"[\x00-\x08\x0e-\x1f]", data):
        return "binary_control_bytes"
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return "invalid_utf8"
    return None


def write_fragments(index, repository, commit, path, data, window, overlap):
    # Count LF-delimited Git lines and preserve the exact line endings.
    parts = data.decode("utf-8").split("\n")
    lines = [line + "\n" for line in parts[:-1]]
    if parts[-1]:
        lines.append(parts[-1])
    count = 0
    for start in range(0, len(lines), window - overlap):
        end = min(start + window, len(lines))
        identity = json.dumps([commit, path, start + 1, end])
        record = {
            "fragment_id": hashlib.sha256(identity.encode("ascii")).hexdigest(),
            "repository": repository, "commit": commit, "path": path,
            "start_line": start + 1, "end_line": end,
            "text": "".join(lines[start:end]),
        }
        index.write(json.dumps(record) + "\n")
        count += 1
        if end == len(lines):
            break
    return count


def repository_identity(git, root):
    origin = subprocess.run(git + ["config", "--get", "remote.origin.url"],
                            stdout=subprocess.PIPE, check=False)
    return origin.stdout.decode("utf-8").rstrip("\r\n") or root.as_uri()


def scan(repo, revision, output, window, overlap):
    repo = repo.resolve(strict=True)
    git = ["git", "--no-replace-objects", "-c", f"safe.directory={repo.as_posix()}",
           "-C", str(repo)]
    root = Path(subprocess.check_output(git + ["rev-parse", "--show-toplevel"])
                .decode("utf-8").rstrip("\r\n")).resolve()
    output = output.resolve()
    if output.is_relative_to(root):
        raise ValueError("Output must be outside the input repository")
    commit = subprocess.check_output(
        git + ["rev-parse", "--verify", "--end-of-options", f"{revision}^{{commit}}"]
    ).decode("ascii").strip()
    repository = repository_identity(git, root)
    tree = subprocess.check_output(git + ["ls-tree", "-rz", "--full-tree", commit])
    entries = tree.split(b"\0")[:-1]
    report = {
        "repository": repository, "commit": commit,
        "scope": "All nonempty regular UTF-8 text blobs in the commit tree, across all directories",
        "window_lines": window, "overlap_lines": overlap,
        "tracked_entries": len(entries), "scanned_files": 0,
        "fragment_count": 0, "skipped_files": [],
    }
    output.mkdir(parents=True, exist_ok=True)
    # Create files under the final parent so they inherit its Windows ACL.
    with ExitStack() as cleanup:
        with NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                dir=output, prefix=".source-index-", suffix=".jsonl.tmp",
                                delete=False) as index:
            index_file = Path(index.name)
            cleanup.callback(index_file.unlink, missing_ok=True)
            with subprocess.Popen(git + ["cat-file", "--batch"],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE) as blobs:
                for entry in entries:
                    metadata, raw_path = entry.split(b"\t", 1)
                    mode, kind, oid = metadata.split()
                    path = raw_path.decode("utf-8", errors="surrogateescape")
                    if kind == b"commit":
                        reason = "submodule"
                    elif mode == b"120000":
                        reason = "symlink"
                    else:
                        data = read_blob(blobs, oid)
                        reason = skip_reason(data)
                        if reason is None:
                            report["scanned_files"] += 1
                            report["fragment_count"] += write_fragments(
                                index, repository, commit, path, data, window, overlap)
                            continue
                    report["skipped_files"].append({"path": path, "reason": reason})
                blobs.stdin.close()
                if blobs.wait():
                    raise ValueError("git cat-file failed")

        with NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                dir=output, prefix=".source-index-report-", suffix=".json.tmp",
                                delete=False) as report_stream:
            report_file = Path(report_stream.name)
            cleanup.callback(report_file.unlink, missing_ok=True)
            report_stream.write(json.dumps(report, indent=2) + "\n")
        index_file.replace(output / "source-index.jsonl")
        report_file.replace(output / "source-index-report.json")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--window-lines", default=120, type=int)
    parser.add_argument("--overlap-lines", default=20, type=int)
    args = parser.parse_args()
    if not 0 < args.overlap_lines < args.window_lines:
        parser.error("Require 0 < overlap-lines < window-lines")
    try:
        report = scan(args.repo, args.commit, args.output_dir,
                      args.window_lines, args.overlap_lines)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Scan failed: {error}\n")
    print(f"{report['commit']}: {report['scanned_files']} files, "
          f"{report['fragment_count']} fragments, {len(report['skipped_files'])} skipped")


if __name__ == "__main__":
    main()
