#!/usr/bin/env python3
"""Collect monthly-brief.md files into a compact synthesis index."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


REQUIRED_FIELDS = [
    "标题",
    "中文题名",
    "作者",
    "来源年份",
    "一句话主旨",
    "研究主题",
    "核心问题",
    "作者方法",
    "关键技术",
    "主要结果",
    "主要贡献",
    "不足/后续方向",
    "可归入的月报方向",
    "推荐用于月报的一句话",
    "术语标签",
]


def load_manifest(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        return json.loads(text)
    try:
        import yaml  # type: ignore
    except Exception as exc:  # pragma: no cover
        raise SystemExit("YAML manifest requires PyYAML. Use JSON or install PyYAML.") from exc
    data = yaml.safe_load(text)
    if not isinstance(data, dict):
        raise SystemExit("Manifest must be a mapping/object.")
    return data


def paths_from_manifest(manifest_path: Path) -> tuple[list[Path], dict[str, Any]]:
    manifest = load_manifest(manifest_path)
    root = manifest_path.parent
    entries = manifest.get("papers", manifest.get("briefs", manifest.get("article_order", [])))
    if not isinstance(entries, list):
        raise SystemExit("Manifest `papers`, `briefs`, or `article_order` must be a list.")
    paths: list[Path] = []
    for entry in entries:
        if isinstance(entry, str):
            raw = entry
        elif isinstance(entry, dict):
            raw = entry.get("monthly_brief") or entry.get("brief") or entry.get("path")
            if not raw and entry.get("work_dir"):
                raw = str(Path(entry["work_dir"]) / "monthly-brief.md")
        else:
            raw = None
        if raw:
            p = Path(raw)
            paths.append(p if p.is_absolute() else root / p)
    return paths, manifest


def scan_briefs(root: Path) -> list[Path]:
    return sorted(p for p in root.rglob("monthly-brief.md") if ".ctx" not in p.parts)


def parse_brief(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    values: dict[str, str] = {"_path": str(path)}
    for line in text.splitlines():
        if "：" not in line:
            continue
        key, value = line.split("：", 1)
        key = key.strip()
        if key in REQUIRED_FIELDS:
            values[key] = re.sub(r"\s+", " ", value).strip()
    return values


def compact(value: str, max_chars: int = 180) -> str:
    value = re.sub(r"\s+", " ", value or "").strip()
    if len(value) <= max_chars:
        return value
    return value[: max_chars - 1].rstrip() + "…"


def build_index(paths: list[Path], manifest: dict[str, Any]) -> tuple[str, list[str]]:
    warnings: list[str] = []
    rows: list[dict[str, str]] = []
    for path in paths:
        if not path.exists():
            warnings.append(f"missing brief: {path}")
            continue
        row = parse_brief(path)
        missing = [field for field in REQUIRED_FIELDS if not row.get(field)]
        if missing:
            warnings.append(f"{path}: missing fields: {', '.join(missing)}")
        rows.append(row)

    expected = manifest.get("paper_count")
    if expected is not None and int(expected) != len(rows):
        warnings.append(f"manifest paper_count={expected}, collected={len(rows)}")

    lines = [
        "# Monthly Briefs Index",
        "",
        f"Month: {manifest.get('month', '文中未明确说明')}",
        f"Paper count: {len(rows)}",
        "",
    ]
    for idx, row in enumerate(rows, start=1):
        title = row.get("中文题名") or row.get("标题") or "文中未明确说明"
        lines.extend(
            [
                f"## {idx}. {title}",
                f"- 原文题目：{row.get('标题', '文中未明确说明')}",
                f"- 来源年份：{row.get('来源年份', '文中未明确说明')}",
                f"- 研究主题：{compact(row.get('研究主题', '文中未明确说明'))}",
                f"- 核心问题：{compact(row.get('核心问题', '文中未明确说明'))}",
                f"- 作者方法：{compact(row.get('作者方法', '文中未明确说明'))}",
                f"- 关键技术：{compact(row.get('关键技术', '文中未明确说明'), 140)}",
                f"- 主要结果/贡献：{compact((row.get('主要结果', '') + ' ' + row.get('主要贡献', '')).strip() or '文中未明确说明', 220)}",
                f"- 不足/后续方向：{compact(row.get('不足/后续方向', '文中未明确说明'), 160)}",
                f"- 月报方向：{row.get('可归入的月报方向', '文中未明确说明')}",
                f"- 术语标签：{row.get('术语标签', '文中未明确说明')}",
                "",
            ]
        )
    if warnings:
        lines.extend(["## Warnings", *[f"- {warning}" for warning in warnings], ""])
    return "\n".join(lines), warnings


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--out", type=Path, default=Path("monthly-briefs-index.md"))
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()

    manifest: dict[str, Any] = {}
    if args.manifest:
        base = args.manifest.resolve().parent
        paths, manifest = paths_from_manifest(args.manifest.resolve())
    else:
        base = args.root.resolve()
        paths = scan_briefs(base)

    if not paths:
        raise SystemExit("No monthly-brief.md files found.")

    output, warnings = build_index(paths, manifest)
    if args.strict and warnings:
        raise SystemExit("Strict validation failed:\n" + "\n".join(warnings))

    out = args.out if args.out.is_absolute() else base / args.out
    out.write_text(output, encoding="utf-8")
    print(f"Collected {len(paths)} monthly briefs -> {out}")
    if warnings:
        print(f"Warnings: {len(warnings)}")
        for warning in warnings:
            print(f"- {warning}")


if __name__ == "__main__":
    main()
