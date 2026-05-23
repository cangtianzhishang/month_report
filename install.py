#!/usr/bin/env python3
"""Install the monthly paper report skill suite into Codex."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


SKILL_NAMES = [
    "paper-pdf-to-html",
    "paper-html-to-article-summary",
    "monthly-paper-learning-summary",
    "monthly-paper-article-assembler",
    "monthly-report-assembler",
    "monthly-paper-report",
]


def package_root() -> Path:
    return Path(__file__).resolve().parent


def default_codex_home() -> Path:
    raw = os.environ.get("CODEX_HOME")
    return Path(raw).expanduser() if raw else Path.home() / ".codex"


def install_dependencies(root: Path) -> None:
    requirements = root / "requirements.txt"
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", str(requirements)])


def run_doctor(root: Path, codex_home: Path, skills_root: Path, report: Path | None) -> None:
    doctor = root / "doctor.py"
    if not doctor.exists():
        raise FileNotFoundError(f"missing doctor.py: {doctor}")
    command = [
        sys.executable,
        str(doctor),
        "--codex-home",
        str(codex_home),
        "--skills-root",
        str(skills_root),
        "--after-install",
    ]
    if report:
        command.extend(["--write-report", str(report)])
    env = os.environ.copy()
    env.setdefault("PYTHONIOENCODING", "utf-8")
    subprocess.check_call(command, env=env)


def copy_skill(source: Path, target: Path) -> None:
    if not source.exists():
        raise FileNotFoundError(f"missing bundled skill: {source}")
    if not (source / "SKILL.md").exists():
        raise FileNotFoundError(f"missing SKILL.md: {source}")
    shutil.copytree(
        source,
        target,
        dirs_exist_ok=True,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", "Thumbs.db"),
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex-home", type=Path, default=default_codex_home())
    parser.add_argument("--skills-root", type=Path, default=None)
    parser.add_argument("--install-deps", action="store_true", help="Install Python dependencies with pip.")
    parser.add_argument("--skip-doctor", action="store_true", help="Skip the post-install environment scan.")
    parser.add_argument(
        "--doctor-report",
        type=Path,
        default=Path("doctor-report.md"),
        help="Path for the post-install doctor report. Use an absolute path or a path relative to this repository.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Print actions without copying files.")
    args = parser.parse_args()

    root = package_root()
    source_root = root / "skills"
    skills_root = args.skills_root or args.codex_home / "skills"
    skills_root = skills_root.expanduser().resolve()

    if args.install_deps:
        if args.dry_run:
            print(f"would install dependencies from {root / 'requirements.txt'}")
        else:
            install_dependencies(root)

    print(f"source skills: {source_root}")
    print(f"target skills: {skills_root}")

    if not args.dry_run:
        skills_root.mkdir(parents=True, exist_ok=True)

    for name in SKILL_NAMES:
        source = source_root / name
        target = skills_root / name
        if args.dry_run:
            print(f"would install {name}: {source} -> {target}")
        else:
            copy_skill(source, target)
            print(f"installed {name}: {target}")

    if not args.dry_run and not args.skip_doctor:
        report = args.doctor_report
        report = report if report.is_absolute() else root / report
        print("running post-install doctor scan...", flush=True)
        run_doctor(root, args.codex_home.expanduser().resolve(), skills_root, report)
        print(f"doctor report: {report}")

    print("done")
    if args.skip_doctor:
        print(f"verify with: \"{sys.executable}\" doctor.py --after-install")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
