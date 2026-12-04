"""Resolve the historical identity and shared artifacts of a relocated release."""

import json
from pathlib import Path


def read_layout(run_dir):
    path = run_dir / "release-layout.json"
    if not path.is_file():
        return {"source_batch": run_dir.name}
    layout = json.loads(path.read_text(encoding="utf-8"))
    batch = layout["source_batch"]
    if not isinstance(batch, str) or not batch or Path(batch).name != batch or batch in {".", ".."}:
        raise ValueError(f"Invalid historical batch in {path}")
    return layout


def batch_id(run_dir):
    return read_layout(run_dir)["source_batch"]


def artifact_path(run_dir, relative_path):
    owner = read_layout(run_dir).get("artifact_batches", {}).get(relative_path)
    if owner is None:
        return run_dir / relative_path
    if not isinstance(owner, str) or not owner or Path(owner).name != owner or owner in {".", ".."}:
        raise ValueError(f"Invalid sibling batch for {relative_path}")
    root = run_dir.parent.resolve()
    path = (root / owner / relative_path).resolve(strict=True)
    if not path.is_relative_to(root):
        raise ValueError(f"Shared artifact is outside the outputs directory: {path}")
    return path
