#!/usr/bin/env python3
"""Assemble multiple article-summary.md files into one monthly article body."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


REQUIRED_LABELS = ["原文题目", "原文作者", "文章来源"]
REQUIRED_SECTIONS = [
    "一、文章主要介绍内容",
    "二、文章结构",
    "三、涉及到的技术概念",
    "四、结论",
]


def load_manifest(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        return json.loads(text)
    try:
        import yaml  # type: ignore
    except Exception as exc:  # pragma: no cover - environment dependent
        raise SystemExit(
            "YAML manifest requires PyYAML. Use a JSON manifest or install PyYAML."
        ) from exc
    data = yaml.safe_load(text)
    if not isinstance(data, dict):
        raise SystemExit("Manifest must be a mapping/object.")
    return data


def manifest_article_paths(manifest_path: Path) -> tuple[list[Path], dict[str, Any]]:
    manifest = load_manifest(manifest_path)
    root = manifest_path.parent
    entries = manifest.get("papers", manifest.get("article_order", []))
    if not isinstance(entries, list):
        raise SystemExit("Manifest `papers` or `article_order` must be a list.")
    paths: list[Path] = []
    for entry in entries:
        if isinstance(entry, str):
            raw = entry
        elif isinstance(entry, dict):
            raw = entry.get("article_summary") or entry.get("article") or entry.get("path")
            if not raw and entry.get("work_dir"):
                raw = str(Path(entry["work_dir"]) / "article-summary.md")
        else:
            raw = None
        if not raw:
            raise SystemExit(f"Paper entry lacks article_summary: {entry!r}")
        p = Path(raw)
        paths.append(p if p.is_absolute() else root / p)
    return paths, manifest


def scan_article_paths(root: Path) -> list[Path]:
    return sorted(p for p in root.rglob("article-summary.md") if ".ctx" not in p.parts)


def validate_article(text: str, path: Path) -> list[str]:
    warnings: list[str] = []
    for label in REQUIRED_LABELS:
        if label not in text:
            warnings.append(f"{path}: missing metadata label `{label}`")
    for section in REQUIRED_SECTIONS:
        if section not in text:
            warnings.append(f"{path}: missing section `{section}`")
    return warnings


def renumber_article(text: str, number: int) -> str:
    text = text.lstrip("\ufeff").strip()
    lines = text.splitlines()
    while lines and not lines[0].strip():
        lines.pop(0)
    if lines and re.fullmatch(r"\d+\.", lines[0].strip()):
        lines[0] = f"{number}."
        return "\n".join(lines).strip()
    return f"{number}.\n" + "\n".join(lines).strip()


def build_output(paths: list[Path], heading: str, no_heading: bool, strict: bool) -> tuple[str, list[str]]:
    chunks: list[str] = []
    warnings: list[str] = []
    if not no_heading:
        chunks.append(f"## {heading}".strip())
    for idx, path in enumerate(paths, start=1):
        if not path.exists():
            warnings.append(f"{path}: file does not exist")
            continue
        text = path.read_text(encoding="utf-8")
        warnings.extend(validate_article(text, path))
        chunks.append(renumber_article(text, idx))
    if strict and warnings:
        for warning in warnings:
            print(f"WARNING: {warning}", file=sys.stderr)
        raise SystemExit("Strict validation failed.")
    return "\n\n".join(chunk for chunk in chunks if chunk).rstrip() + "\n", warnings


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, help="JSON/YAML manifest with ordered papers")
    parser.add_argument("--root", type=Path, default=Path("."), help="Root to scan when no manifest is provided")
    parser.add_argument("--out", type=Path, default=Path("monthly-paper-articles.md"))
    parser.add_argument("--heading", default="论文学习总结")
    parser.add_argument("--no-heading", action="store_true")
    parser.add_argument("--strict", action="store_true", help="Fail on validation warnings")
    args = parser.parse_args()

    manifest: dict[str, Any] = {}
    if args.manifest:
        paths, manifest = manifest_article_paths(args.manifest.resolve())
        base = args.manifest.resolve().parent
    else:
        base = args.root.resolve()
        paths = scan_article_paths(base)

    if not paths:
        raise SystemExit("No article-summary.md files found.")

    out = args.out if args.out.is_absolute() else base / args.out
    output, warnings = build_output(paths, args.heading, args.no_heading, args.strict)
    out.write_text(output, encoding="utf-8")

    expected = manifest.get("paper_count")
    if expected is not None and int(expected) != len(paths):
        warnings.append(f"manifest paper_count={expected}, assembled={len(paths)}")

    print(f"Assembled {len(paths)} article summaries -> {out}")
    if warnings:
        print(f"Warnings: {len(warnings)}")
        for warning in warnings:
            print(f"- {warning}")


if __name__ == "__main__":
    main()
