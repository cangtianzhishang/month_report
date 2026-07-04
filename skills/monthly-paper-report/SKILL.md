---
name: monthly-paper-report
description: Orchestrate the full monthly paper report workflow from multiple PDFs or existing paper work directories to `monthly-report.md`. Use when Codex needs a manifest-driven controller that inspects paper states, checks environment health, supports safe per-paper parallel workers, resumes missing steps, calls existing atomic paper/monthly skills, and runs deterministic scripts for extraction, validation, assembly, and final report generation.
---

# Monthly Paper Report

## Overview

This is the top-level orchestration skill for the user's monthly paper report workflow. It does not replace the atomic skills. It coordinates them through a manifest and per-paper status files.

Core rule: use model reasoning for semantic work: understanding, summarizing, selecting evidence, repairing content, and judging content quality. Use scripts for deterministic work: inspection, environment checks, raw extraction, field validation, ordering, status files, and assembly.

Do not treat "text is present" as proof that the content is usable. Script checks only prove structure. Model review must decide whether the paper understanding, brief, article source material, and article summary are semantically good enough.

## Runtime

Use a modern Python 3 interpreter for scripts. Do not assume bare `python` is correct on Windows PATH. In Codex Desktop, if `python` is old or points to an unrelated runtime, call `load_workspace_dependencies` and use the bundled Python path.

All workflow text artifacts must be UTF-8. Python scripts must read and write text with `encoding="utf-8"`. Avoid passing Chinese document content through PowerShell pipes, here-strings, or shell redirection; write/read files with Python instead.

## Atomic Skills and Scripts

Single-paper content steps:

- `paper-pdf-to-html`: PDF -> `index.html` + `monthly-brief.md`
- model semantic review: `index.html` -> `reading-review.md`
- model brief repair/review: `index.html` + `monthly-brief.md` -> reviewed or regenerated `monthly-brief.md` + `monthly-brief-review.md`
- model source-material selection: extracted draft -> curated `article-summary-input.md` + `article-summary-input-review.md`
- `paper-html-to-article-summary`: `article-summary-input.md` -> `article-summary.md`
- model article review: `index.html` + `monthly-brief.md` + `article-summary.md` -> `article-summary-review.md`

Monthly content step:

- `monthly-paper-learning-summary`: `monthly-briefs-index.md` -> `monthly-learning-summary.md`
- optional model final report review: `monthly-report.md` -> `final-report-review.md`

Deterministic script steps:

- `monthly-paper-report/scripts/check_environment.py`
- `paper-pdf-to-html/scripts/validate_reading_output.py`
- `paper-pdf-to-html/scripts/extract_monthly_brief.py`
- `paper-html-to-article-summary/scripts/extract_article_inputs.py`
- `monthly-paper-learning-summary/scripts/collect_monthly_briefs.py`
- `monthly-paper-article-assembler/scripts/assemble_articles.py`
- `monthly-report-assembler/scripts/assemble_report.py`

## Required Resources

Read these when using the skill:

- `references/environment-check.md`
- `references/manifest-schema.md`
- `references/workflow-states.md`
- `references/concurrency-rules.md`
- `references/quality-gates.md`
- `references/semantic-review.md`

Use these scripts:

- `scripts/check_environment.py`
- `scripts/create_manifest_from_folder.py`
- `scripts/inspect_monthly_report_state.py`
- `scripts/update_paper_status.py`

## Modes

### preflight

Check runtime, dependencies, required skills/scripts, UTF-8 readability, mojibake markers, and manifest structure. Run this before `inspect`, `resume`, or `build`.

```powershell
$env:PYTHONIOENCODING = "utf-8"
$python = "<modern-python-exe>"
$skillsRoot = Join-Path $HOME ".codex\skills"
$skillRoot = Join-Path $skillsRoot "monthly-paper-report"
& $python (Join-Path $skillRoot "scripts\check_environment.py") `
  --manifest monthly-report-manifest.yaml `
  --root . `
  --write-report environment-check.md
```

Use `--strict` for a fresh build. If preflight reports errors, stop and fix the environment before running content-generation steps.

### inspect

Only inspect status. Do not generate content.

```powershell
$env:PYTHONIOENCODING = "utf-8"
$python = "<modern-python-exe>"
$skillsRoot = Join-Path $HOME ".codex\skills"
$skillRoot = Join-Path $skillsRoot "monthly-paper-report"
& $python (Join-Path $skillRoot "scripts\inspect_monthly_report_state.py") `
  --manifest monthly-report-manifest.yaml `
  --write-global-status
```

### resume

Continue from existing state. This is the default mode.

1. Run preflight.
2. Inspect state.
3. Process incomplete papers.
4. When all papers are `paper_done`, run global serial stages.

### build

Initialize and run from the beginning. Use only when the user explicitly wants a fresh build or no previous artifacts exist.

1. Create the manifest if needed.
2. Run preflight with `--strict`.
3. Continue with the normal workflow.

## Per-Paper Worker Boundary

When using parallel workers, each worker must receive exactly one paper and obey:

- write only inside that paper's `work_dir`
- do not modify `monthly-report-manifest.yaml`
- do not modify `global-status.json`
- do not write global outputs
- do not write another paper's directory
- use `context-management --project <work_dir>` if indexing is needed
- finish by running `update_paper_status.py` for its paper

## Workflow

0. Run `check_environment.py`. Stop on errors. Review warnings before continuing.
1. If no manifest exists, create one with `create_manifest_from_folder.py`.
2. Run `inspect_monthly_report_state.py`.
3. For each incomplete paper:
   - missing `index.html`: use `paper-pdf-to-html`.
   - valid `index.html` but missing or failing `reading-review.md`: run the model reading review in `references/semantic-review.md`.
   - missing `monthly-brief.md`: run `extract_monthly_brief.py` only to create a draft from `index.html`.
   - missing, invalid, or low-quality `monthly-brief.md`: use model brief repair/review and write `monthly-brief-review.md`.
   - missing `article-summary-input.md`: run `extract_article_inputs.py` to create a draft.
   - missing or failing `article-summary-input-review.md`: use the model to curate the source material and write `article-summary-input-review.md`.
   - missing or invalid `article-summary.md`: use `paper-html-to-article-summary`.
   - missing or failing `article-summary-review.md`: run the model article summary review in `references/semantic-review.md`; regenerate the summary when the review says `Decision: revise`.
   - run `update_paper_status.py`.
4. Repeat inspect until all papers are `paper_done`.
5. Run global serial stages:
   - `collect_monthly_briefs.py`
   - before `monthly-paper-learning-summary`, review the collected briefs for weak or inconsistent items and repair the affected paper briefs when needed.
   - `monthly-paper-learning-summary`
   - `assemble_articles.py`
   - `assemble_report.py`
   - optionally run a model final report review and write `final-report-review.md`; do not rewrite assembled sections unless the user asks.
6. Final output is `monthly-report.md`.

## Parallelism

Parallelism is allowed only for per-paper stages. Global stages are always serial. If the user has not explicitly requested parallel execution, process papers sequentially even if `parallel_papers` is greater than 1.

## Non-Goals

This skill does not download papers, does not render Word/docx, and does not rewrite completed article summaries or assembled report sections unless the user asks for regeneration.
