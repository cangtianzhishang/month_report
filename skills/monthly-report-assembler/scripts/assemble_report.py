#!/usr/bin/env python3
"""Assemble final monthly-report.md from prepared monthly report components."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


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


def resolve(base: Path, raw: str | None) -> Path | None:
    if not raw:
        return None
    path = Path(raw)
    return path if path.is_absolute() else base / path


def read_required(path: Path | None, label: str) -> str:
    if path is None:
        raise SystemExit(f"Missing required path: {label}")
    if not path.exists():
        raise SystemExit(f"{label} does not exist: {path}")
    return path.read_text(encoding="utf-8").strip()


def normalize_article_heading(text: str) -> str:
    text = text.strip()
    text = re.sub(r"^#\s+论文学习总结\s*$", "## 论文学习总结", text, count=1, flags=re.M)
    if not re.search(r"^#{1,6}\s*论文学习总结\s*$", text, flags=re.M):
        text = "## 论文学习总结\n\n" + text
    return text


def count_articles(text: str) -> int:
    return len(re.findall(r"(?m)^\s*\d+\.\s*$", text))


def build_report(
    title: str,
    learning_summary: str,
    articles: str,
    next_plan: str | None,
) -> str:
    chunks = [
        f"# {title}".strip(),
        "## 学生本月思想、学习、工作情况汇报",
        learning_summary.strip(),
        normalize_article_heading(articles),
    ]
    if next_plan and next_plan.strip():
        plan = next_plan.strip()
        if not re.search(r"^#{1,6}\s*下个月主要任务", plan, flags=re.M):
            plan = "## 下个月主要任务\n\n" + plan
        chunks.append(plan)
    return "\n\n".join(chunks).rstrip() + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, help="JSON/YAML manifest")
    parser.add_argument("--learning-summary", type=Path)
    parser.add_argument("--articles", type=Path)
    parser.add_argument("--next-month-plan", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--month")
    parser.add_argument("--title")
    parser.add_argument("--paper-count", type=int)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()

    manifest: dict[str, Any] = {}
    manifest_paths: dict[str, Any] = {}
    base = Path(".").resolve()
    if args.manifest:
        manifest_path = args.manifest.resolve()
        base = manifest_path.parent
        manifest = load_manifest(manifest_path)
        manifest_paths = manifest.get("paths", {}) if isinstance(manifest.get("paths"), dict) else {}

    learning_path = args.learning_summary or resolve(
        base,
        manifest.get("monthly_learning_summary")
        or manifest.get("learning_summary")
        or manifest_paths.get("monthly_learning_summary")
        or manifest_paths.get("learning_summary"),
    )
    articles_path = args.articles or resolve(
        base,
        manifest.get("monthly_paper_articles")
        or manifest.get("articles")
        or manifest_paths.get("monthly_paper_articles")
        or manifest_paths.get("articles"),
    )
    next_plan_path = args.next_month_plan or resolve(
        base, manifest.get("next_month_plan") or manifest_paths.get("next_month_plan")
    )

    month = args.month or manifest.get("month")
    title = args.title or manifest.get("report_title") or (
        f"{month} 论文阅读月报" if month else "论文阅读月报"
    )
    out = (
        args.out
        or resolve(base, manifest.get("output") or manifest.get("monthly_report") or manifest_paths.get("monthly_report"))
        or (base / "monthly-report.md")
    )
    expected_count = args.paper_count if args.paper_count is not None else manifest.get("paper_count")

    learning = read_required(learning_path, "monthly learning summary")
    articles = read_required(articles_path, "monthly paper articles")
    next_plan = next_plan_path.read_text(encoding="utf-8").strip() if next_plan_path and next_plan_path.exists() else None

    warnings: list[str] = []
    if "学习总结附后" not in learning:
        warnings.append("monthly learning summary does not contain `学习总结附后`")
    actual_count = count_articles(articles)
    if actual_count == 0:
        warnings.append("monthly paper articles contains no numbered paper entries")
    if expected_count is not None and int(expected_count) != actual_count:
        warnings.append(f"paper_count={expected_count}, article_entries={actual_count}")

    if args.strict and warnings:
        for warning in warnings:
            print(f"WARNING: {warning}", file=sys.stderr)
        raise SystemExit("Strict validation failed.")

    out = out if out.is_absolute() else base / out
    report = build_report(title, learning, articles, next_plan)
    out.write_text(report, encoding="utf-8")
    print(f"Assembled monthly report -> {out}")
    print(f"Article entries: {actual_count}")
    if warnings:
        print(f"Warnings: {len(warnings)}")
        for warning in warnings:
            print(f"- {warning}")


if __name__ == "__main__":
    main()
