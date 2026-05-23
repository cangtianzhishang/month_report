#!/usr/bin/env python3
"""Create a monthly-report manifest by scanning a folder."""

from __future__ import annotations

import argparse
from pathlib import Path

from common import rel_or_abs, slugify, write_simple_yaml


def unique_id(base_id: str, used: set[str]) -> str:
    candidate = base_id
    counter = 2
    while candidate in used:
        candidate = f"{base_id}-{counter}"
        counter += 1
    used.add(candidate)
    return candidate


def find_existing_work_dirs(root: Path) -> list[Path]:
    dirs: list[Path] = []
    if root.is_dir() and (
        (root / "index.html").exists()
        or (root / "monthly-brief.md").exists()
        or (root / "article-summary.md").exists()
        or root.name.endswith("-reading-html")
    ):
        dirs.append(root)
    papers_dir = root / "papers"
    if papers_dir.exists():
        dirs.extend(p for p in papers_dir.iterdir() if p.is_dir())
    dirs.extend(p for p in root.glob("*-reading-html") if p.is_dir())
    return sorted(set(dirs))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--out", type=Path, default=Path("monthly-report-manifest.yaml"))
    parser.add_argument("--month", default="YYYY-MM")
    parser.add_argument("--report-title", default=None)
    parser.add_argument("--parallel-papers", type=int, default=1)
    parser.add_argument("--no-pdfs", action="store_true", help="Only include existing paper work directories")
    args = parser.parse_args()

    root = args.root.resolve()
    out = args.out if args.out.is_absolute() else root / args.out
    manifest_base = out.parent.resolve()
    used: set[str] = set()
    papers: list[dict[str, str]] = []

    represented_pdfs: set[Path] = set()
    for work_dir in find_existing_work_dirs(root):
        paper_id = unique_id(slugify(work_dir.name.replace("-reading-html", "")), used)
        pdf_candidates = list(work_dir.glob("*.pdf"))
        pdf = pdf_candidates[0] if pdf_candidates else None
        if pdf:
            represented_pdfs.add(pdf.resolve())
        entry: dict[str, str] = {
            "id": paper_id,
            "work_dir": rel_or_abs(work_dir, manifest_base),
        }
        if pdf:
            entry["pdf"] = rel_or_abs(pdf, manifest_base)
        if (work_dir / "index.html").exists():
            entry["index_html"] = rel_or_abs(work_dir / "index.html", manifest_base)
        if (work_dir / "monthly-brief.md").exists():
            entry["monthly_brief"] = rel_or_abs(work_dir / "monthly-brief.md", manifest_base)
        if (work_dir / "article-summary-input.md").exists():
            entry["article_summary_input"] = rel_or_abs(work_dir / "article-summary-input.md", manifest_base)
        if (work_dir / "article-summary.md").exists():
            entry["article_summary"] = rel_or_abs(work_dir / "article-summary.md", manifest_base)
        papers.append(entry)

    if not args.no_pdfs:
        for pdf in sorted(root.rglob("*.pdf")):
            if ".ctx" in pdf.parts or pdf.resolve() in represented_pdfs:
                continue
            paper_id = unique_id(slugify(pdf.stem), used)
            papers.append(
                {
                    "id": paper_id,
                    "title": pdf.stem,
                    "pdf": rel_or_abs(pdf, manifest_base),
                    "work_dir": f"papers/{paper_id}",
                }
            )

    data = {
        "month": args.month,
        "report_title": args.report_title or f"{args.month} 论文阅读月报",
        "paper_count": len(papers),
        "signature_date": "YYYY年 M月 D日",
        "mode": "resume",
        "parallel_papers": args.parallel_papers,
        "strict_validation": True,
        "overwrite": False,
        "paths": {
            "papers_dir": "papers",
            "monthly_briefs_index": "monthly-briefs-index.md",
            "monthly_learning_summary": "monthly-learning-summary.md",
            "monthly_paper_articles": "monthly-paper-articles.md",
            "monthly_report": "monthly-report.md",
            "next_month_plan": "next-month-plan.md",
        },
        "papers": papers,
    }
    write_simple_yaml(data, out)
    print(f"Wrote manifest with {len(papers)} papers -> {out}")


if __name__ == "__main__":
    main()
