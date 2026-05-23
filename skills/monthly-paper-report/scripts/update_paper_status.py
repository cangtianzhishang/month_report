#!/usr/bin/env python3
"""Infer and write one paper status.json from a monthly-report manifest."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from common import infer_paper_state, load_manifest, now_iso, paper_paths, rel_or_abs


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--paper-id", required=True)
    parser.add_argument("--state", help="Override inferred state")
    parser.add_argument("--error", action="append", default=[])
    args = parser.parse_args()

    manifest_path = args.manifest.resolve()
    base = manifest_path.parent
    manifest = load_manifest(manifest_path)
    papers = manifest.get("papers", [])
    paper = next((p for p in papers if isinstance(p, dict) and p.get("id") == args.paper_id), None)
    if not paper:
        raise SystemExit(f"Paper id not found in manifest: {args.paper_id}")

    paths = paper_paths(base, manifest, paper)
    work_dir = paths["work_dir"]
    assert work_dir is not None
    work_dir.mkdir(parents=True, exist_ok=True)
    state, checks, warnings = infer_paper_state(paths)
    if args.state:
        state = args.state
    errors = list(args.error)
    if state == "failed" and not errors:
        errors.extend(warnings)

    status = {
        "paper_id": args.paper_id,
        "state": state,
        "updated_at": now_iso(),
        "files": {
            key: rel_or_abs(path, work_dir) if path else None
            for key, path in paths.items()
            if key not in {"work_dir", "status"}
        },
        "checks": checks,
        "warnings": warnings,
        "errors": errors,
    }
    status_path = paths["status"]
    assert status_path is not None
    tmp = status_path.with_suffix(status_path.suffix + ".tmp")
    tmp.write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(status_path)
    print(f"Wrote {status_path}: {state}")


if __name__ == "__main__":
    main()
