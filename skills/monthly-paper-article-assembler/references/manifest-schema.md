# Manifest Schema

The assembler accepts JSON or YAML. YAML requires PyYAML; JSON works with the Python standard library.

## Minimal Example

```yaml
month: 2026-05
paper_count: 15
papers:
  - id: chen-2025-dpcs-sdma
    article_summary: chen-2025-dpcs-sdma-reading-html/article-summary.md
    monthly_brief: chen-2025-dpcs-sdma-reading-html/monthly-brief.md
```

## Accepted Fields

Top level:

- `month`: optional label used only in the output heading.
- `paper_count`: optional expected count for validation.
- `papers` or `article_order`: ordered list of papers.

Each paper entry can be either:

- a string path to `article-summary.md`
- an object with `article_summary`
- an object with `work_dir`; the assembler will use `work_dir/article-summary.md`

Relative paths are resolved relative to the manifest file.

## Assembly Rules

- Source article content is preserved.
- The first standalone numeric line like `1.` is replaced with the assembled order number.
- If a source article has no leading numeric line, the order number is prepended.
- Missing required sections produce warnings. With `--strict`, warnings become errors.
