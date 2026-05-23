#!/usr/bin/env python3
"""Validate a paper-pdf-to-html reading output directory."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


REQUIRED_SECTION_IDS = ["route", "structure", "problem", "method", "results", "limits", "terms", "monthly"]
REQUIRED_BRIEF_FIELDS = [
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
MONTHLY_REQUIRED_LABELS = [
    "研究主题",
    "核心问题",
    "文章主要介绍内容素材",
    "文章结构素材",
    "作者方法",
    "关键技术",
    "涉及到的技术概念素材",
    "实验/结果",
    "主要贡献",
    "不足",
    "结论素材",
    "可归入的月报方向",
    "推荐用于月报的一句话",
]


def image_sources(html: str) -> set[str]:
    return set(re.findall(r"<img\b[^>]*\bsrc=[\"']([^\"']+)[\"']", html, re.I))


def section_text(html: str, section_id: str) -> str:
    match = re.search(
        rf"<section\b[^>]*\bid=[\"']{re.escape(section_id)}[\"'][^>]*>(.*?)</section>",
        html,
        re.I | re.S,
    )
    return match.group(1) if match else ""


def validate(output_dir: Path) -> list[str]:
    warnings: list[str] = []
    index = output_dir / "index.html"
    brief = output_dir / "monthly-brief.md"
    assets = output_dir / "assets"
    if not index.exists():
        return [f"missing {index}"]

    html = index.read_text(encoding="utf-8")
    if not re.search(r"<header\b", html, re.I):
        warnings.append("missing <header>")
    for section_id in REQUIRED_SECTION_IDS:
        if not re.search(rf"<section\b[^>]*\bid=[\"']{section_id}[\"']", html, re.I):
            warnings.append(f"missing section id `{section_id}`")

    monthly_plain = re.sub(r"<[^>]+>", "\n", section_text(html, "monthly"))
    for label in MONTHLY_REQUIRED_LABELS:
        if f"{label}：" not in monthly_plain:
            warnings.append(f"monthly section missing label `{label}`")

    refs = image_sources(html)
    for src in sorted(refs):
        if src.startswith("assets/") and not (output_dir / src).exists():
            warnings.append(f"missing image asset referenced by HTML: {src}")
    if assets.exists():
        referenced_files = {Path(src).name for src in refs if src.startswith("assets/")}
        for file in assets.iterdir():
            if file.is_file() and file.name not in referenced_files:
                warnings.append(f"unused asset: assets/{file.name}")
    else:
        warnings.append("missing assets directory")

    if not brief.exists():
        warnings.append("missing monthly-brief.md")
    else:
        text = brief.read_text(encoding="utf-8")
        for field in REQUIRED_BRIEF_FIELDS:
            if f"{field}：" not in text:
                warnings.append(f"monthly-brief.md missing field `{field}`")

    return warnings


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()

    warnings = validate(args.output_dir)
    if warnings:
        print(f"Validation warnings: {len(warnings)}")
        for warning in warnings:
            print(f"- {warning}")
        if args.strict:
            raise SystemExit("Strict validation failed.")
    else:
        print("Reading output is valid.")


if __name__ == "__main__":
    main()
