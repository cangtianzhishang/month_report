# Manifest Schema

Preferred file name: `monthly-report-manifest.yaml`.

JSON is also accepted by the helper scripts.

## Example

```yaml
month: 2026-05
report_title: 2026-05 paper reading monthly report
paper_count: 15
signature_date: 2026-05-31
mode: resume
parallel_papers: 3
strict_validation: true
overwrite: false

paths:
  papers_dir: papers
  monthly_briefs_index: monthly-briefs-index.md
  monthly_learning_summary: monthly-learning-summary.md
  monthly_paper_articles: monthly-paper-articles.md
  monthly_report: monthly-report.md
  next_month_plan: next-month-plan.md

papers:
  - id: chen-2025-dpcs-sdma
    title: DPCS-SDMA: An ISAC-Aided MAC Protocol for Flying Ad Hoc Networks
    pdf: ./pdfs/chen-2025-dpcs-sdma.pdf
    work_dir: papers/chen-2025-dpcs-sdma
```

## Paper Entry

Required:

- `id`: stable unique paper id.
- `work_dir`: unique directory for this paper.

Usually present:

- `pdf`: source PDF path.
- `title`: optional human-readable title.

Optional explicit paths:

- `index_html`
- `reading_review`
- `monthly_brief`
- `monthly_brief_review`
- `article_summary_input`
- `article_summary_input_review`
- `article_summary`
- `article_summary_review`

If explicit paths are omitted, the orchestrator derives them from `work_dir`:

- `index.html`
- `reading-review.md`
- `monthly-brief.md`
- `monthly-brief-review.md`
- `article-summary-input.md`
- `article-summary-input-review.md`
- `article-summary.md`
- `article-summary-review.md`
- `status.json`

## Global Paths

If `paths` is omitted, defaults are:

- `papers_dir`: `papers`
- `monthly_briefs_index`: `monthly-briefs-index.md`
- `monthly_learning_summary`: `monthly-learning-summary.md`
- `monthly_paper_articles`: `monthly-paper-articles.md`
- `monthly_report`: `monthly-report.md`
- `next_month_plan`: `next-month-plan.md`

Relative paths are resolved relative to the manifest file.

## Manifest Creation Modes

Use `create_manifest_from_folder.py --no-pdfs` when you only want to include existing paper work directories. Without `--no-pdfs`, the script also scans PDFs under the root and adds pending paper entries, which is useful for a fresh monthly batch but too broad for testing or partial assembly.
