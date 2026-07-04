# Concurrency Rules

Parallel work is allowed only for single-paper stages.

## Allowed in Parallel

For different papers:

- `paper-pdf-to-html`
- model reading review -> `reading-review.md`
- `validate_reading_output.py`
- `extract_monthly_brief.py`
- model monthly brief review/repair -> `monthly-brief.md` + `monthly-brief-review.md`
- `extract_article_inputs.py`
- model article source-material curation -> `article-summary-input.md` + `article-summary-input-review.md`
- `paper-html-to-article-summary`
- model article summary review -> `article-summary-review.md`
- `update_paper_status.py`

## Always Serial

Only the controller may run these global stages:

- `collect_monthly_briefs.py`
- cross-paper brief semantic review before monthly learning summary
- `monthly-paper-learning-summary`
- `assemble_articles.py`
- `assemble_report.py`
- final report semantic review

## Worker Write Boundary

A worker handling one paper may write only inside that paper's `work_dir`.

Forbidden for workers:

- modifying the manifest
- modifying `global-status.json`
- writing `monthly-briefs-index.md`
- writing `monthly-learning-summary.md`
- writing `monthly-paper-articles.md`
- writing `monthly-report.md`
- writing another paper's directory

## Context-Management Rule

During parallel paper work, if a worker uses `context-management`, it must set:

```powershell
--project <paper work_dir>
```

Do not let multiple paper workers write the same global `.ctx/context.db`.

## Parallel Execution in Codex

Only use parallel workers when the user explicitly asks for parallel execution or when the current request clearly authorizes it. Assign each worker a disjoint `work_dir` and a single paper id.
