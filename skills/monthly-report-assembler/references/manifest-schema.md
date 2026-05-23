# Manifest Schema

The report assembler accepts JSON or YAML. YAML requires PyYAML; JSON works with the Python standard library.

## Example

```yaml
month: 2026-05
report_title: 2026年5月论文阅读月报
paper_count: 15
signature_date: 2026年 5月 31日
monthly_learning_summary: monthly-learning-summary.md
monthly_paper_articles: monthly-paper-articles.md
next_month_plan: next-month-plan.md
output: monthly-report.md
```

## Accepted Fields

- `month`: optional month label.
- `report_title`: optional Markdown title. Defaults to `{month} 论文阅读月报` or `论文阅读月报`.
- `paper_count`: optional expected count for validation.
- `signature_date`: optional date used only when a component lacks one.
- `monthly_learning_summary` or `learning_summary`: required unless passed by CLI.
- `monthly_paper_articles` or `articles`: required unless passed by CLI.
- `next_month_plan`: optional.
- `output` or `monthly_report`: optional output path.
- `paths`: optional nested object containing `monthly_learning_summary`, `monthly_paper_articles`, `next_month_plan`, and `monthly_report`.

Relative paths are resolved relative to the manifest file.
