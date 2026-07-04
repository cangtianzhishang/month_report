# Quality Gates

Use two kinds of gates:

- Script gates prove that files, fields, sections, ordering, encodings, and assets are structurally valid.
- Model gates prove that generated content is faithful, specific, useful, and not merely template-shaped.

Script gates may never be treated as semantic approval.

## Environment Gate

Before any expensive or generative workflow step:

- `check_environment.py` has been run for the target manifest/root.
- Python is modern and not an unrelated Windows runtime.
- PyYAML is importable when using YAML manifests.
- Required skills and deterministic scripts exist.
- Relevant text artifacts are readable as UTF-8.
- No mojibake marker is present in active skill files or target workflow files.
- Manifest paper IDs and work directories are unique.

If the environment gate reports errors, stop. If it reports warnings, continue only after deciding they do not affect this run.

## Single Paper Gate

A paper can be `paper_done` only when all script gates and model gates pass.

Script gates:

- `index.html` exists.
- fixed HTML IDs are present: `route`, `structure`, `problem`, `method`, `results`, `limits`, `terms`, `monthly`.
- `monthly-brief.md` exists and contains all required fields:
  `标题`, `中文题名`, `作者`, `来源年份`, `一句话主旨`, `研究主题`, `核心问题`, `技术层级`, `作者方法`, `关键技术`, `主要结果`, `主要贡献`, `不足/后续方向`, `可归入的月报方向`, `推荐用于月报的一句话`, `术语标签`.
- `article-summary-input.md` exists.
- `article-summary.md` exists and contains:
  `原文题目`, `原文作者`, `文章来源`, `一、文章主要介绍内容`, `二、文章结构`, `三、涉及到的技术概念`, `四、结论`.
- `article-summary.md` meets the deterministic minimum depth floor:
  at least 1,200 Chinese characters for normal papers; at least 1,800 Chinese
  characters when the title indicates a survey/review/taxonomy/future-directions
  paper; and at least 6 technical concept entries.

Model gates:

- `reading-review.md` starts with `Decision: pass`.
- `monthly-brief-review.md` starts with `Decision: pass`.
- `article-summary-input-review.md` starts with `Decision: pass`.
- `article-summary-review.md` starts with `Decision: pass`.

The model must use `Decision: revise` when:

- the reading HTML misses the paper's actual method, experiment design, result, contribution, or limitation.
- `monthly-brief.md` has complete fields but uses generic or interchangeable content.
- `article-summary-input.md` lacks enough evidence to write the formal article summary without invention.
- `article-summary.md` has required headings but is shallow, templated, unsupported, or only translates the table of contents.
- `article-summary.md` is below the length guidance in
  `paper-html-to-article-summary`, or compresses section 1/4 into one short
  paragraph each when the paper contains enough method, result, limitation, or
  survey material for fuller treatment.
- technical concepts are padded with broad background terms while missing paper-specific mechanisms.

## Monthly Learning Gate

Before `monthly-paper-learning-summary`:

- every paper is `paper_done`.
- `monthly-briefs-index.md` is generated from all available `monthly-brief.md`.
- the model has reviewed the collected briefs for weak, inconsistent, or off-theme items. Repair affected paper briefs before continuing.

## Article Assembly Gate

Before `assemble_articles.py`:

- every paper has valid `article-summary.md`.
- every paper has passing `article-summary-review.md`.
- paper order is resolved by manifest.

## Final Report Gate

Before `assemble_report.py`:

- `monthly-learning-summary.md` exists.
- `monthly-paper-articles.md` exists.
- optional `next-month-plan.md` is either present or intentionally omitted.

After `assemble_report.py`, run a model final report review when the user asks for final content QA or when many regenerated papers were involved. Write `final-report-review.md`; do not rewrite assembled sections unless explicitly requested.
