from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any


HTML_SECTION_IDS = ["route", "structure", "problem", "method", "results", "limits", "terms", "monthly"]
BRIEF_FIELDS = [
    "\u6807\u9898",
    "\u4e2d\u6587\u9898\u540d",
    "\u4f5c\u8005",
    "\u6765\u6e90\u5e74\u4efd",
    "\u4e00\u53e5\u8bdd\u4e3b\u65e8",
    "\u7814\u7a76\u4e3b\u9898",
    "\u6838\u5fc3\u95ee\u9898",
    "\u6280\u672f\u5c42\u7ea7",
    "\u4f5c\u8005\u65b9\u6cd5",
    "\u5173\u952e\u6280\u672f",
    "\u4e3b\u8981\u7ed3\u679c",
    "\u4e3b\u8981\u8d21\u732e",
    "\u4e0d\u8db3/\u540e\u7eed\u65b9\u5411",
    "\u53ef\u5f52\u5165\u7684\u6708\u62a5\u65b9\u5411",
    "\u63a8\u8350\u7528\u4e8e\u6708\u62a5\u7684\u4e00\u53e5\u8bdd",
    "\u672f\u8bed\u6807\u7b7e",
]
ARTICLE_REQUIRED = [
    "\u539f\u6587\u9898\u76ee",
    "\u539f\u6587\u4f5c\u8005",
    "\u6587\u7ae0\u6765\u6e90",
    "\u4e00\u3001\u6587\u7ae0\u4e3b\u8981\u4ecb\u7ecd\u5185\u5bb9",
    "\u4e8c\u3001\u6587\u7ae0\u7ed3\u6784",
    "\u4e09\u3001\u6d89\u53ca\u5230\u7684\u6280\u672f\u6982\u5ff5",
    "\u56db\u3001\u7ed3\u8bba",
]
ARTICLE_MIN_CJK_CHARS = 1200
ARTICLE_SURVEY_MIN_CJK_CHARS = 1800
ARTICLE_MIN_CONCEPT_ENTRIES = 6
FIELD_COLONS = ("\uff1a", ":")
REVIEW_PASS_MARKERS = (
    "Decision: pass",
    "\u7ed3\u8bba\uff1a\u901a\u8fc7",
    "\u51b3\u5b9a\uff1a\u901a\u8fc7",
)


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def load_manifest(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        data = json.loads(text)
    else:
        try:
            import yaml  # type: ignore
        except Exception as exc:  # pragma: no cover
            raise SystemExit("YAML manifest requires PyYAML. Use JSON or install PyYAML.") from exc
        data = yaml.safe_load(text)
    if not isinstance(data, dict):
        raise SystemExit("Manifest must be a mapping/object.")
    return data


def quote_yaml(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    return json.dumps(str(value), ensure_ascii=False)


def write_simple_yaml(data: dict[str, Any], path: Path) -> None:
    lines: list[str] = []
    for key, value in data.items():
        if isinstance(value, dict):
            lines.append(f"{key}:")
            for k2, v2 in value.items():
                lines.append(f"  {k2}: {quote_yaml(v2)}")
        elif isinstance(value, list):
            lines.append(f"{key}:")
            for item in value:
                if isinstance(item, dict):
                    lines.append("  - " + next(iter(item.keys())) + f": {quote_yaml(next(iter(item.values())))}")
                    for k2, v2 in list(item.items())[1:]:
                        lines.append(f"    {k2}: {quote_yaml(v2)}")
                else:
                    lines.append(f"  - {quote_yaml(item)}")
        else:
            lines.append(f"{key}: {quote_yaml(value)}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def resolve(base: Path, raw: str | None) -> Path | None:
    if not raw:
        return None
    path = Path(raw)
    return path if path.is_absolute() else base / path


def rel_or_abs(path: Path, base: Path) -> str:
    try:
        return str(path.resolve().relative_to(base.resolve())).replace("\\", "/")
    except ValueError:
        return str(path)


def slugify(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    text = re.sub(r"-+", "-", text).strip("-")
    return text or "paper"


def paths_config(manifest: dict[str, Any]) -> dict[str, str]:
    paths = manifest.get("paths", {}) if isinstance(manifest.get("paths"), dict) else {}
    return {
        "papers_dir": paths.get("papers_dir", "papers"),
        "monthly_briefs_index": paths.get("monthly_briefs_index", "monthly-briefs-index.md"),
        "monthly_learning_summary": paths.get("monthly_learning_summary", "monthly-learning-summary.md"),
        "monthly_paper_articles": paths.get("monthly_paper_articles", "monthly-paper-articles.md"),
        "monthly_report": paths.get("monthly_report", "monthly-report.md"),
        "next_month_plan": paths.get("next_month_plan", "next-month-plan.md"),
    }


def paper_paths(base: Path, manifest: dict[str, Any], paper: dict[str, Any]) -> dict[str, Path | None]:
    paths = paths_config(manifest)
    work_raw = paper.get("work_dir") or str(Path(paths["papers_dir"]) / paper["id"])
    work_dir = resolve(base, work_raw)
    assert work_dir is not None
    pdf = resolve(base, paper.get("pdf")) if paper.get("pdf") else None
    return {
        "work_dir": work_dir,
        "pdf": pdf,
        "index_html": resolve(base, paper.get("index_html")) or work_dir / "index.html",
        "reading_review": resolve(base, paper.get("reading_review")) or work_dir / "reading-review.md",
        "monthly_brief": resolve(base, paper.get("monthly_brief")) or work_dir / "monthly-brief.md",
        "monthly_brief_review": resolve(base, paper.get("monthly_brief_review")) or work_dir / "monthly-brief-review.md",
        "article_summary_input": resolve(base, paper.get("article_summary_input")) or work_dir / "article-summary-input.md",
        "article_summary_input_review": resolve(base, paper.get("article_summary_input_review"))
        or work_dir / "article-summary-input-review.md",
        "article_summary": resolve(base, paper.get("article_summary")) or work_dir / "article-summary.md",
        "article_summary_review": resolve(base, paper.get("article_summary_review"))
        or work_dir / "article-summary-review.md",
        "status": work_dir / "status.json",
    }


def html_valid(path: Path | None) -> tuple[bool, list[str]]:
    warnings: list[str] = []
    if not path or not path.exists():
        return False, ["index.html missing"]
    text = path.read_text(encoding="utf-8")
    if not re.search(r"<header\b", text, re.I):
        warnings.append("missing header")
    for section_id in HTML_SECTION_IDS:
        if not re.search(rf"<section\b[^>]*\bid=[\"']{section_id}[\"']", text, re.I):
            warnings.append(f"missing section id {section_id}")
    return not warnings, warnings


def brief_valid(path: Path | None) -> tuple[bool, list[str]]:
    warnings: list[str] = []
    if not path or not path.exists():
        return False, ["monthly-brief.md missing"]
    text = path.read_text(encoding="utf-8")
    for field in BRIEF_FIELDS:
        if not any(f"{field}{colon}" in text for colon in FIELD_COLONS):
            warnings.append(f"missing brief field {field}")
    return not warnings, warnings


def article_valid(path: Path | None) -> tuple[bool, list[str]]:
    warnings: list[str] = []
    if not path or not path.exists():
        return False, ["article-summary.md missing"]
    text = path.read_text(encoding="utf-8")
    for marker in ARTICLE_REQUIRED:
        if marker not in text:
            warnings.append(f"missing article marker {marker}")
    cjk_chars = sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")
    title_match = re.search(r"\u539f\u6587\u9898\u76ee[：:]\s*(.+)", text)
    title = title_match.group(1).lower() if title_match else ""
    survey_like = any(
        term in title
        for term in (
            "survey",
            "review",
            "taxonomy",
            "comprehensive",
            "extensive",
            "future directions",
            "challenges",
        )
    )
    min_cjk = ARTICLE_SURVEY_MIN_CJK_CHARS if survey_like else ARTICLE_MIN_CJK_CHARS
    if cjk_chars < min_cjk:
        warnings.append(f"article-summary.md too short: cjk_chars={cjk_chars}, minimum={min_cjk}")

    concepts_match = re.search(
        r"\u4e09\u3001\u6d89\u53ca\u5230\u7684\u6280\u672f\u6982\u5ff5(.*?)(?:\n\u56db\u3001\u7ed3\u8bba|\Z)",
        text,
        re.S,
    )
    if concepts_match:
        concept_lines = [
            line
            for line in concepts_match.group(1).splitlines()
            if re.match(r"\s*(?:[-*]\s*)?[^：:\n]{2,40}[：:]", line)
        ]
        if len(concept_lines) < ARTICLE_MIN_CONCEPT_ENTRIES:
            warnings.append(
                "article-summary.md has too few technical concept entries: "
                f"count={len(concept_lines)}, minimum={ARTICLE_MIN_CONCEPT_ENTRIES}"
            )
    return not warnings, warnings


def review_passed(path: Path | None, label: str) -> tuple[bool, list[str]]:
    if not path or not path.exists():
        return False, [f"{label} review missing"]
    text = path.read_text(encoding="utf-8").lstrip()
    if any(text.startswith(marker) for marker in REVIEW_PASS_MARKERS):
        return True, []
    return False, [f"{label} review not passed"]


def infer_paper_state(paths: dict[str, Path | None]) -> tuple[str, dict[str, bool], list[str]]:
    checks: dict[str, bool] = {}
    warnings: list[str] = []
    index_ok, index_warnings = html_valid(paths["index_html"])
    brief_ok, brief_warnings = brief_valid(paths["monthly_brief"])
    article_ok, article_warnings = article_valid(paths["article_summary"])
    reading_review_ok, reading_review_warnings = review_passed(paths["reading_review"], "reading")
    brief_review_ok, brief_review_warnings = review_passed(paths["monthly_brief_review"], "monthly brief")
    article_input_review_ok, article_input_review_warnings = review_passed(
        paths["article_summary_input_review"], "article summary input"
    )
    article_review_ok, article_review_warnings = review_passed(paths["article_summary_review"], "article summary")
    article_input_ok = bool(paths["article_summary_input"] and paths["article_summary_input"].exists())
    pdf_ok = bool(paths["pdf"] and paths["pdf"].exists())
    work_dir_ok = bool(paths["work_dir"] and paths["work_dir"].exists())

    checks.update(
        {
            "pdf_exists": pdf_ok,
            "work_dir_exists": work_dir_ok,
            "index_html_valid": index_ok,
            "reading_review_passed": reading_review_ok,
            "monthly_brief_valid": brief_ok,
            "monthly_brief_review_passed": brief_review_ok,
            "article_summary_input_exists": article_input_ok,
            "article_summary_input_review_passed": article_input_review_ok,
            "article_summary_valid": article_ok,
            "article_summary_review_passed": article_review_ok,
        }
    )
    warnings.extend(index_warnings)
    warnings.extend(brief_warnings)
    warnings.extend(article_warnings)
    warnings.extend(reading_review_warnings)
    warnings.extend(brief_review_warnings)
    warnings.extend(article_input_review_warnings)
    warnings.extend(article_review_warnings)

    if (
        index_ok
        and reading_review_ok
        and brief_ok
        and brief_review_ok
        and article_input_ok
        and article_input_review_ok
        and article_ok
        and article_review_ok
    ):
        return "paper_done", checks, warnings
    if article_ok and article_review_ok:
        return "article_summary_review_ready", checks, warnings
    if article_ok:
        return "article_summary_ready", checks, warnings
    if article_input_ok and article_input_review_ok:
        return "article_input_ready", checks, warnings
    if article_input_ok:
        return "article_input_draft_ready", checks, warnings
    if brief_ok and brief_review_ok:
        return "brief_review_ready", checks, warnings
    if brief_ok:
        return "brief_ready", checks, warnings
    if index_ok and reading_review_ok:
        return "reading_review_ready", checks, warnings
    if index_ok:
        return "html_valid", checks, warnings
    if paths["index_html"] and paths["index_html"].exists():
        return "html_ready", checks, warnings
    return "pending", checks, warnings


def global_paths(base: Path, manifest: dict[str, Any]) -> dict[str, Path]:
    paths = paths_config(manifest)
    return {key: resolve(base, value) or base / value for key, value in paths.items() if key != "papers_dir"}
