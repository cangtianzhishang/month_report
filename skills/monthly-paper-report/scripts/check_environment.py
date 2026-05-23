#!/usr/bin/env python3
"""Preflight environment check for the monthly-paper-report workflow."""

from __future__ import annotations

import argparse
import json
import locale
import os
import platform
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


REQUIRED_SKILLS = [
    "paper-pdf-to-html",
    "paper-html-to-article-summary",
    "monthly-paper-learning-summary",
    "monthly-paper-article-assembler",
    "monthly-report-assembler",
    "monthly-paper-report",
]

REQUIRED_FILES = [
    "paper-pdf-to-html/SKILL.md",
    "paper-pdf-to-html/scripts/extract_monthly_brief.py",
    "paper-pdf-to-html/scripts/validate_reading_output.py",
    "paper-html-to-article-summary/SKILL.md",
    "paper-html-to-article-summary/scripts/extract_article_inputs.py",
    "monthly-paper-learning-summary/SKILL.md",
    "monthly-paper-learning-summary/scripts/collect_monthly_briefs.py",
    "monthly-paper-article-assembler/scripts/assemble_articles.py",
    "monthly-report-assembler/scripts/assemble_report.py",
    "monthly-paper-report/SKILL.md",
    "monthly-paper-report/references/environment-check.md",
    "monthly-paper-report/references/manifest-schema.md",
    "monthly-paper-report/references/workflow-states.md",
    "monthly-paper-report/references/concurrency-rules.md",
    "monthly-paper-report/references/quality-gates.md",
    "monthly-paper-report/scripts/check_environment.py",
    "monthly-paper-report/scripts/create_manifest_from_folder.py",
    "monthly-paper-report/scripts/inspect_monthly_report_state.py",
    "monthly-paper-report/scripts/update_paper_status.py",
]

TEXT_EXTENSIONS = {".md", ".py", ".yaml", ".yml", ".json", ".html"}

MOJIBAKE_PATTERNS = [
    "\u93c2\u56e6\u8151",
    "\u6d93\u20ac",
    "\u95c3",
    "\u951b",
    "\u00c3",
    "\u00c2",
    "\u00e2\u20ac",
    "\ufffd",
]


@dataclass
class CheckResult:
    ok: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    info: dict[str, Any] = field(default_factory=dict)

    def add_ok(self, message: str) -> None:
        self.ok.append(message)

    def warn(self, message: str) -> None:
        self.warnings.append(message)

    def error(self, message: str) -> None:
        self.errors.append(message)


def load_manifest(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        data = json.loads(text)
    else:
        try:
            import yaml  # type: ignore
        except Exception as exc:
            raise RuntimeError("YAML manifest requires PyYAML.") from exc
        data = yaml.safe_load(text)
    if not isinstance(data, dict):
        raise RuntimeError("Manifest must be a mapping/object.")
    return data


def default_skills_root() -> Path:
    """Infer the installed skills root without assuming a specific user path."""
    env_root = os.environ.get("CODEX_SKILLS_ROOT")
    if env_root:
        return Path(env_root).expanduser()

    script_path = Path(__file__).resolve()
    if len(script_path.parents) >= 3 and script_path.parents[1].name == "monthly-paper-report":
        return script_path.parents[2]

    codex_home = os.environ.get("CODEX_HOME")
    if codex_home:
        return Path(codex_home).expanduser() / "skills"

    return Path.home() / ".codex" / "skills"


def is_utf_encoding(value: str | None) -> bool:
    return bool(value and "utf" in value.lower())


def resolve(base: Path, raw: str | None) -> Path | None:
    if not raw:
        return None
    path = Path(raw)
    return path if path.is_absolute() else base / path


def scan_text_file(path: Path) -> list[str]:
    warnings: list[str] = []
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        return [f"{path}: not readable as UTF-8 ({exc})"]
    except OSError as exc:
        return [f"{path}: cannot read ({exc})"]

    for pattern in MOJIBAKE_PATTERNS:
        if pattern in text:
            warnings.append(f"{path}: suspicious mojibake marker `{pattern}`")
            break
    return warnings


def check_python(result: CheckResult) -> None:
    result.info["python_executable"] = sys.executable
    result.info["python_version"] = platform.python_version()
    result.info["platform"] = platform.platform()
    result.info["stdout_encoding"] = getattr(sys.stdout, "encoding", None)
    result.info["filesystem_encoding"] = sys.getfilesystemencoding()
    result.info["preferred_encoding"] = locale.getpreferredencoding(False)
    result.info["python_utf8_mode"] = sys.flags.utf8_mode

    if sys.version_info < (3, 10):
        result.error(f"Python >= 3.10 is required; found {platform.python_version()} at {sys.executable}")
    else:
        result.add_ok(f"Python version is usable: {platform.python_version()}")

    if "opnet" in sys.executable.lower():
        result.error(f"Python points to an OPNET runtime, not the Codex workspace runtime: {sys.executable}")

    if not is_utf_encoding(getattr(sys.stdout, "encoding", None)):
        result.warn(f"stdout encoding is not UTF-8: {getattr(sys.stdout, 'encoding', None)}")
    if not is_utf_encoding(sys.getfilesystemencoding()):
        result.warn(f"filesystem encoding is not UTF-8: {sys.getfilesystemencoding()}")

    required_modules = [
        ("yaml", "PyYAML", "YAML manifests cannot be loaded."),
        ("pypdf", "pypdf", "PDF text inventory cannot be extracted."),
    ]
    for module_name, package_name, failure_reason in required_modules:
        try:
            __import__(module_name)
        except Exception:
            result.error(f"{package_name} is not importable; {failure_reason}")
        else:
            result.add_ok(f"{package_name} is importable.")

    try:
        __import__("fitz")
    except Exception:
        result.warn("PyMuPDF is not importable; automatic PDF page rendering/cropping support may be unavailable.")
    else:
        result.add_ok("PyMuPDF is importable.")


def check_skills(result: CheckResult, skills_root: Path) -> None:
    result.info["skills_root"] = str(skills_root)
    if not skills_root.exists():
        result.error(f"skills root does not exist: {skills_root}")
        return

    for skill in REQUIRED_SKILLS:
        path = skills_root / skill
        if path.exists():
            result.add_ok(f"skill exists: {skill}")
        else:
            result.error(f"missing required skill: {path}")

    for rel in REQUIRED_FILES:
        path = skills_root / rel
        if path.exists():
            result.add_ok(f"required file exists: {rel}")
            if path.suffix.lower() in TEXT_EXTENSIONS:
                for warning in scan_text_file(path):
                    result.warn(warning)
        else:
            result.error(f"missing required file: {path}")


def check_manifest(result: CheckResult, manifest_path: Path) -> None:
    result.info["manifest"] = str(manifest_path)
    if not manifest_path.exists():
        result.warn(f"manifest not found yet: {manifest_path}")
        return

    try:
        manifest = load_manifest(manifest_path)
    except Exception as exc:
        result.error(f"cannot load manifest as UTF-8 YAML/JSON: {exc}")
        return

    result.add_ok("manifest loads as UTF-8 YAML/JSON.")
    base = manifest_path.parent
    papers = manifest.get("papers")
    if not isinstance(papers, list) or not papers:
        result.error("manifest `papers` must be a non-empty list.")
        return

    expected_count = manifest.get("paper_count")
    if expected_count is not None and int(expected_count) != len(papers):
        result.warn(f"manifest paper_count={expected_count}, papers entries={len(papers)}")
    else:
        result.add_ok(f"manifest contains {len(papers)} paper entries.")

    seen_ids: set[str] = set()
    seen_work_dirs: set[Path] = set()
    for idx, paper in enumerate(papers, start=1):
        if not isinstance(paper, dict):
            result.error(f"paper entry #{idx} is not a mapping/object.")
            continue
        paper_id = str(paper.get("id", "")).strip()
        if not paper_id:
            result.error(f"paper entry #{idx} missing `id`.")
        elif paper_id in seen_ids:
            result.error(f"duplicate paper id: {paper_id}")
        else:
            seen_ids.add(paper_id)

        pdf = resolve(base, paper.get("pdf"))
        pdf_exists = bool(pdf and pdf.exists())

        work_dir = resolve(base, paper.get("work_dir"))
        if work_dir is None:
            result.error(f"paper {paper_id or idx} missing `work_dir`.")
        else:
            resolved = work_dir.resolve()
            if resolved in seen_work_dirs:
                result.error(f"duplicate work_dir: {work_dir}")
            seen_work_dirs.add(resolved)
            if work_dir.exists():
                result.add_ok(f"work_dir exists for {paper_id}: {work_dir}")
            elif pdf_exists:
                result.add_ok(f"work_dir not created yet for {paper_id}, but source PDF exists: {work_dir}")
            else:
                result.warn(f"work_dir does not exist and no usable source PDF was found for {paper_id}: {work_dir}")

        if pdf and not pdf.exists():
            result.warn(f"source PDF path does not exist for {paper_id}: {pdf}")
        elif pdf:
            result.add_ok(f"source PDF exists for {paper_id}: {pdf}")
        elif work_dir is not None and not work_dir.exists():
            result.error(f"paper {paper_id or idx} has neither an existing work_dir nor a source PDF.")


def check_report_tree(result: CheckResult, root: Path) -> None:
    result.info["root"] = str(root)
    if not root.exists():
        result.warn(f"root does not exist yet: {root}")
        return

    for name in [
        "monthly-report.md",
        "monthly-paper-articles.md",
        "monthly-learning-summary.md",
        "monthly-briefs-index.md",
    ]:
        path = root / name
        if path.exists():
            for warning in scan_text_file(path):
                result.warn(warning)

    papers_dir = root / "papers"
    if papers_dir.exists():
        for path in papers_dir.rglob("*"):
            if path.is_file() and path.suffix.lower() in TEXT_EXTENSIONS:
                for warning in scan_text_file(path):
                    result.warn(warning)


def build_markdown(result: CheckResult) -> str:
    lines = [
        "# Monthly Paper Report Environment Check",
        "",
        "## Summary",
        "",
        f"- Errors: {len(result.errors)}",
        f"- Warnings: {len(result.warnings)}",
        f"- OK checks: {len(result.ok)}",
        "",
        "## Runtime",
        "",
    ]
    for key, value in result.info.items():
        lines.append(f"- {key}: `{value}`")

    if result.errors:
        lines.extend(["", "## Errors", ""])
        lines.extend(f"- {item}" for item in result.errors)
    if result.warnings:
        lines.extend(["", "## Warnings", ""])
        lines.extend(f"- {item}" for item in result.warnings)
    if result.ok:
        lines.extend(["", "## OK", ""])
        lines.extend(f"- {item}" for item in result.ok)
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=None)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--skills-root", type=Path, default=default_skills_root())
    parser.add_argument("--write-report", type=Path, default=None)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--strict", action="store_true", help="Fail on warnings as well as errors.")
    args = parser.parse_args()

    result = CheckResult()
    check_python(result)
    check_skills(result, args.skills_root)

    root = args.root.resolve()
    manifest = args.manifest.resolve() if args.manifest else root / "monthly-report-manifest.yaml"
    check_manifest(result, manifest)
    check_report_tree(result, root)

    if args.write_report:
        out = args.write_report if args.write_report.is_absolute() else root / args.write_report
        out.write_text(build_markdown(result), encoding="utf-8")
        result.add_ok(f"wrote environment report: {out}")

    if args.json:
        print(json.dumps(result.__dict__, ensure_ascii=False, indent=2))
    else:
        print(build_markdown(result))

    if result.errors or (args.strict and result.warnings):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
