# Quality Gates

## Environment Gate

Before any expensive or generative workflow step:

- `check_environment.py` has been run for the target manifest/root.
- Python is modern and not an unrelated Windows runtime.
- PyYAML is importable when using YAML manifests.
- pypdf is importable for PDF text inventory extraction.
- PyMuPDF is available when the run needs PDF page rendering or figure/table cropping.
- Required skills and deterministic scripts exist.
- Relevant text artifacts are readable as UTF-8.
- No mojibake marker is present in active skill files or target workflow files.
- Manifest paper IDs and work directories are unique.

If the environment gate reports errors, stop. If it reports warnings, continue only after deciding they do not affect this run.

## Single Paper Gate

A paper can be `paper_done` only when:

- `index.html` exists.
- fixed HTML IDs are present: `route`, `structure`, `problem`, `method`, `results`, `limits`, `terms`, `monthly`.
- `monthly-brief.md` exists and contains all required fields.
- `article-summary-input.md` exists.
- `article-summary.md` exists.
- `article-summary.md` contains:
  - `原文题目`
  - `原文作者`
  - `文章来源`
  - `一、文章主要介绍内容`
  - `二、文章结构`
  - `三、涉及到的技术概念`
  - `四、结论`
- The single-paper summary should not be accepted blindly when it shows obvious style failures:
  - `文章结构` is only a translated table of contents.
  - `文章结构` uses the same template phrase in most entries.
  - `技术概念` is padded with low-value background terms while missing core concepts.
  - `技术概念` reads like a generic glossary instead of explaining this paper.

## Monthly Learning Gate

Before `monthly-paper-learning-summary`:

- every paper is `paper_done`
- `monthly-briefs-index.md` is generated from all available `monthly-brief.md`

## Article Assembly Gate

Before `assemble_articles.py`:

- every paper has valid `article-summary.md`
- paper order is resolved by manifest

## Final Report Gate

Before `assemble_report.py`:

- `monthly-learning-summary.md` exists
- `monthly-paper-articles.md` exists
- optional `next-month-plan.md` is either present or intentionally omitted
