# Workflow States

## Per-Paper States

- `pending`: no usable work output yet.
- `html_running`: a worker is generating reading HTML.
- `html_ready`: `index.html` exists.
- `html_valid`: `index.html` and `monthly-brief.md` pass reading-output validation.
- `brief_ready`: `monthly-brief.md` exists and has required fields.
- `article_input_ready`: `article-summary-input.md` exists.
- `article_summary_running`: a worker is generating `article-summary.md`.
- `article_summary_ready`: `article-summary.md` exists and has required sections.
- `paper_done`: all required single-paper outputs are present and valid.
- `failed`: a step failed; see `status.json.errors`.

## Per-Paper State Progression

```text
pending
 -> html_ready
 -> html_valid
 -> brief_ready
 -> article_input_ready
 -> article_summary_ready
 -> paper_done
```

The `*_running` states are optional markers used by workers. A worker should not leave a paper in a running state after it exits.

## Global States

- `single_papers_pending`
- `single_papers_running`
- `single_papers_done`
- `monthly_briefs_index_ready`
- `monthly_learning_summary_ready`
- `monthly_paper_articles_ready`
- `monthly_report_ready`
- `failed`

## Global Serial Order

After every paper is `paper_done`:

1. `collect_monthly_briefs.py` -> `monthly-briefs-index.md`
2. `monthly-paper-learning-summary` -> `monthly-learning-summary.md`
3. `assemble_articles.py` -> `monthly-paper-articles.md`
4. `assemble_report.py` -> `monthly-report.md`
