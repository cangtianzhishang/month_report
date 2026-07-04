#!/usr/bin/env python3
"""Diagnose whether this machine can install and run the skill suite.

This script intentionally uses only the Python standard library so it can run
before the optional workflow dependencies are installed.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import locale
import os
import platform
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


SKILL_NAMES = [
    "paper-pdf-to-html",
    "paper-html-to-article-summary",
    "monthly-paper-learning-summary",
    "monthly-paper-article-assembler",
    "monthly-report-assembler",
    "monthly-paper-report",
]

REQUIRED_PACKAGES = [
    ("yaml", "PyYAML", "YAML manifests"),
    ("pypdf", "pypdf", "PDF text inventory extraction"),
    ("fitz", "PyMuPDF", "PDF rendering and figure/table cropping"),
]

PACKAGE_REQUIRED_FILES = [
    "README.md",
    "AGENTS.md",
    "setup.ps1",
    "doctor.py",
    "doctor.ps1",
    "install.py",
    "requirements.txt",
    "skills/monthly-paper-report/SKILL.md",
    "skills/monthly-paper-report/scripts/check_environment.py",
    "skills/monthly-paper-report/references/semantic-review.md",
    "skills/paper-pdf-to-html/SKILL.md",
    "skills/paper-pdf-to-html/scripts/pdf_inventory.py",
    "skills/paper-html-to-article-summary/SKILL.md",
    "skills/monthly-paper-learning-summary/SKILL.md",
    "skills/monthly-paper-article-assembler/SKILL.md",
    "skills/monthly-report-assembler/SKILL.md",
]


@dataclass
class Result:
    ok: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    info: dict[str, Any] = field(default_factory=dict)
    next_actions: list[str] = field(default_factory=list)

    def add_ok(self, message: str) -> None:
        self.ok.append(message)

    def warn(self, message: str) -> None:
        self.warnings.append(message)

    def error(self, message: str) -> None:
        self.errors.append(message)

    def action(self, message: str) -> None:
        if message not in self.next_actions:
            self.next_actions.append(message)


def package_root() -> Path:
    return Path(__file__).resolve().parent


def default_codex_home() -> Path:
    raw = os.environ.get("CODEX_HOME")
    return Path(raw).expanduser() if raw else Path.home() / ".codex"


def is_utf_encoding(value: str | None) -> bool:
    return bool(value and "utf" in value.lower())


def module_available(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def check_python(result: Result) -> None:
    result.info["python_executable"] = sys.executable
    result.info["python_version"] = platform.python_version()
    result.info["platform"] = platform.platform()
    result.info["stdout_encoding"] = getattr(sys.stdout, "encoding", None)
    result.info["filesystem_encoding"] = sys.getfilesystemencoding()
    result.info["preferred_encoding"] = locale.getpreferredencoding(False)
    result.info["python_utf8_mode"] = sys.flags.utf8_mode

    if sys.version_info < (3, 10):
        result.error(f"Python >= 3.10 is required; found {platform.python_version()}.")
        result.action("Run `powershell -ExecutionPolicy Bypass -File .\\setup.ps1` to find, install, and configure Python 3.10+ when possible.")
    else:
        result.add_ok(f"Python version is usable: {platform.python_version()}")

    if "opnet" in sys.executable.lower():
        result.error(f"Python appears to be an unrelated OPNET runtime: {sys.executable}")
        result.action("Run `powershell -ExecutionPolicy Bypass -File .\\setup.ps1`; it skips unrelated Python runtimes and prefers a usable Python 3.10+.")

    if not is_utf_encoding(getattr(sys.stdout, "encoding", None)):
        result.warn(f"stdout encoding is not UTF-8: {getattr(sys.stdout, 'encoding', None)}")
        result.action("On Windows PowerShell, run `$env:PYTHONIOENCODING='utf-8'` before workflow commands.")
    if not is_utf_encoding(sys.getfilesystemencoding()):
        result.warn(f"filesystem encoding is not UTF-8: {sys.getfilesystemencoding()}")


def check_pip(result: Result) -> None:
    if not module_available("pip"):
        result.error("pip is not importable in this Python environment.")
        result.action(f'"{sys.executable}" -m ensurepip --upgrade')
        return
    try:
        completed = subprocess.run(
            [sys.executable, "-m", "pip", "--version"],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError as exc:
        result.error(f"failed to run pip: {exc}")
        return
    if completed.returncode == 0:
        result.add_ok(completed.stdout.strip())
    else:
        result.error("pip exists but `python -m pip --version` failed.")
        if completed.stderr.strip():
            result.warn(completed.stderr.strip())


def check_dependencies(result: Result, after_install: bool) -> None:
    missing: list[str] = []
    for module_name, package_name, purpose in REQUIRED_PACKAGES:
        if module_available(module_name):
            result.add_ok(f"{package_name} is importable for {purpose}.")
        else:
            missing.append(package_name)
            message = f"{package_name} is missing; needed for {purpose}."
            if after_install:
                result.error(message)
            else:
                result.warn(message)
    if missing:
        result.action(f'"{sys.executable}" -m pip install -r requirements.txt')


def check_package_files(result: Result, root: Path) -> None:
    result.info["package_root"] = str(root)
    for rel in PACKAGE_REQUIRED_FILES:
        path = root / rel
        if path.exists():
            result.add_ok(f"package file exists: {rel}")
        else:
            result.error(f"package file is missing: {rel}")

    for skill in SKILL_NAMES:
        skill_dir = root / "skills" / skill
        if (skill_dir / "SKILL.md").exists():
            result.add_ok(f"bundled skill exists: {skill}")
        else:
            result.error(f"bundled skill is missing or incomplete: {skill}")


def check_installed_skills(result: Result, skills_root: Path, after_install: bool) -> None:
    result.info["skills_root"] = str(skills_root)
    if not skills_root.exists():
        message = f"Codex skills root does not exist yet: {skills_root}"
        if after_install:
            result.error(message)
        else:
            result.warn(message)
        result.action(f'"{sys.executable}" install.py --install-deps')
        return

    missing: list[str] = []
    for skill in SKILL_NAMES:
        path = skills_root / skill / "SKILL.md"
        if path.exists():
            result.add_ok(f"installed skill exists: {skill}")
        else:
            missing.append(skill)
            message = f"installed skill missing: {skill}"
            if after_install:
                result.error(message)
            else:
                result.warn(message)

    if missing:
        result.action(f'"{sys.executable}" install.py --install-deps')


def build_markdown(result: Result) -> str:
    lines = [
        "# Monthly Paper Report Skill Suite Doctor",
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
    if result.next_actions:
        lines.extend(["", "## Next Actions", ""])
        lines.extend(f"- {item}" for item in result.next_actions)
    if result.ok:
        lines.extend(["", "## OK", ""])
        lines.extend(f"- {item}" for item in result.ok)
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex-home", type=Path, default=default_codex_home())
    parser.add_argument("--skills-root", type=Path, default=None)
    parser.add_argument("--after-install", action="store_true", help="Treat missing dependencies/installed skills as errors.")
    parser.add_argument("--strict", action="store_true", help="Fail on warnings as well as errors.")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--write-report", type=Path, default=None)
    args = parser.parse_args()

    root = package_root()
    skills_root = (args.skills_root or args.codex_home / "skills").expanduser().resolve()

    result = Result()
    result.info["codex_home"] = str(args.codex_home.expanduser().resolve())
    check_python(result)
    check_pip(result)
    check_dependencies(result, args.after_install)
    check_package_files(result, root)
    check_installed_skills(result, skills_root, args.after_install)

    if args.write_report:
        out = args.write_report.expanduser().resolve()
        out.write_text(build_markdown(result), encoding="utf-8")
        result.add_ok(f"wrote doctor report: {out}")

    if args.json:
        print(json.dumps(result.__dict__, ensure_ascii=False, indent=2))
    else:
        print(build_markdown(result))

    if result.errors or (args.strict and result.warnings):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
