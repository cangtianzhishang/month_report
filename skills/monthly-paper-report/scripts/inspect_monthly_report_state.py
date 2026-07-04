#!/usr/bin/env python3
"""Inspect monthly paper report workflow state and suggest next actions."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from common import global_paths, infer_paper_state, load_manifest, now_iso, paper_paths, paths_config, rel_or_abs


def status_for_paper(base: Path, manifest: dict, paper: dict) -> dict:
    paths = paper_paths(base, manifest, paper)
    state, checks, warnings = infer_paper_state(paths)
    return {
        "paper_id": paper.get("id"),
        "title": paper.get("title"),
        "state": state,
        "checks": checks,
        "warnings": warnings,
        "paths": {
            key: rel_or_abs(path, base) if path else None
            for key, path in paths.items()
        },
    }


def next_action_for_paper(paper_status: dict) -> str:
    state = paper_status["state"]
    paper_id = paper_status["paper_id"]
    if state in {"paper_done", "article_summary_review_ready"}:
        return f"{paper_id}: run/update status; ready or nearly ready"
    if state == "article_summary_ready":
        return f"{paper_id}: run model article-summary semantic review; revise if needed"
    if state == "article_input_ready":
        return f"{paper_id}: use paper-html-to-article-summary"
    if state == "article_input_draft_ready":
        return f"{paper_id}: use model to curate article-summary-input.md and write article-summary-input-review.md"
    if state == "brief_review_ready":
        return f"{paper_id}: run extract_article_inputs.py"
    if state == "brief_ready":
        return f"{paper_id}: use model to review/repair monthly-brief.md and write monthly-brief-review.md"
    if state == "reading_review_ready":
        return f"{paper_id}: validate or create monthly-brief.md, then run model brief review"
    if state == "html_valid":
        return f"{paper_id}: run model reading review and write reading-review.md"
    if state == "html_ready":
        return f"{paper_id}: run validate_reading_output.py and extract_monthly_brief.py"
    return f"{paper_id}: use paper-pdf-to-html"


def inspect(manifest_path: Path) -> dict:
    base = manifest_path.parent
    manifest = load_manifest(manifest_path)
    papers = [p for p in manifest.get("papers", []) if isinstance(p, dict)]
    paper_statuses = [status_for_paper(base, manifest, p) for p in papers]
    all_done = all(p["state"] == "paper_done" for p in paper_statuses) and bool(paper_statuses)
    globals_ = global_paths(base, manifest)
    global_outputs = {key: path.exists() for key, path in globals_.items() if key != "next_month_plan"}

    next_actions: list[str] = []
    for paper_status in paper_statuses:
        if paper_status["state"] != "paper_done":
            next_actions.append(next_action_for_paper(paper_status))
    if all_done:
        if not global_outputs.get("monthly_briefs_index"):
            next_actions.append("run collect_monthly_briefs.py")
        elif not global_outputs.get("monthly_learning_summary"):
            next_actions.append("review collected briefs semantically, repair weak briefs, then use monthly-paper-learning-summary")
        elif not global_outputs.get("monthly_paper_articles"):
            next_actions.append("run assemble_articles.py")
        elif not global_outputs.get("monthly_report"):
            next_actions.append("run assemble_report.py")
        else:
            next_actions.append("monthly report is ready")

    if not paper_statuses:
        workflow_state = "single_papers_pending"
    elif all_done and global_outputs.get("monthly_report"):
        workflow_state = "monthly_report_ready"
    elif all_done:
        workflow_state = "single_papers_done"
    else:
        workflow_state = "single_papers_running"

    return {
        "month": manifest.get("month"),
        "state": workflow_state,
        "parallel_papers": manifest.get("parallel_papers", 1),
        "paper_count": len(paper_statuses),
        "paper_states": {p["paper_id"]: p["state"] for p in paper_statuses},
        "papers": paper_statuses,
        "global_outputs": global_outputs,
        "next_actions": next_actions,
        "updated_at": now_iso(),
    }


def print_human(report: dict) -> None:
    print(f"Month: {report.get('month')}")
    print(f"State: {report['state']}")
    print(f"Parallel papers: {report.get('parallel_papers')}")
    print("")
    for paper in report["papers"]:
        print(f"- {paper['paper_id']}: {paper['state']}")
        for warning in paper.get("warnings", []):
            print(f"  warning: {warning}")
    print("")
    print("Global outputs:")
    for key, value in report["global_outputs"].items():
        print(f"- {key}: {'ok' if value else 'missing'}")
    print("")
    print("Next actions:")
    for action in report["next_actions"]:
        print(f"- {action}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--write-global-status", action="store_true")
    args = parser.parse_args()

    manifest_path = args.manifest.resolve()
    report = inspect(manifest_path)
    if args.write_global_status:
        status_path = manifest_path.parent / "global-status.json"
        tmp = status_path.with_suffix(status_path.suffix + ".tmp")
        tmp.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(status_path)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print_human(report)


if __name__ == "__main__":
    main()
