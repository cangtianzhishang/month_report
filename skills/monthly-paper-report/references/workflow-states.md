# Workflow States

## Per-Paper States

- `pending`: no usable work output yet.
- `html_running`: a worker is generating reading HTML.
- `html_ready`: `index.html` exists.
- `html_valid`: `index.html` has the required fixed sections.
- `reading_review_ready`: `reading-review.md` exists and starts with `Decision: pass`.
- `brief_ready`: `monthly-brief.md` exists and has required fields.
- `brief_review_ready`: `monthly-brief-review.md` exists and starts with `Decision: pass`.
- `article_input_draft_ready`: `article-summary-input.md` exists but has not passed model source-material review.
- `article_input_ready`: `article-summary-input.md` exists and `article-summary-input-review.md` starts with `Decision: pass`.
- `article_summary_running`: a worker is generating `article-summary.md`.
- `article_summary_ready`: `article-summary.md` exists and has required sections.
- `article_summary_review_ready`: `article-summary-review.md` exists and starts with `Decision: pass`.
- `paper_done`: all required single-paper outputs are present and valid.
- `failed`: a step failed; see `status.json.errors`.

## Per-Paper State Progression

```text
pending
 -> html_ready
 -> html_valid
 -> reading_review_ready
 -> brief_ready
 -> brief_review_ready
 -> article_input_draft_ready
 -> article_input_ready
 -> article_summary_ready
 -> article_summary_review_ready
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
2. model review collected briefs; repair weak paper briefs before continuing
3. `monthly-paper-learning-summary` -> `monthly-learning-summary.md`
4. `assemble_articles.py` -> `monthly-paper-articles.md`
5. `assemble_report.py` -> `monthly-report.md`
6. optional model final report review -> `final-report-review.md`
