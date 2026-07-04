# Quality Check

Before finalizing, verify:

- Metadata fields are present or explicitly marked `文中未明确说明`.
- `article-summary-input.md` was generated from the fixed HTML section IDs when possible.
- The four required sections are present and ordered correctly.
- Length meets the skill guidance: normal method papers should be about
  1,200-2,200 Chinese characters, short/simple papers 800-1,200, and long
  survey or dissertation-style papers 2,000-3,500 unless the user explicitly
  requested compression. If the summary is near or below the lower bound, verify
  that the paper is genuinely short/simple and state that reason in the review.
- `一、文章主要介绍内容` explains problem, method/framework, mechanism, and evidence/trend.
- `二、文章结构` covers the paper's major sections and is not only a copied table of contents.
- `三、涉及到的技术概念` contains contextual explanations, not only generic dictionary entries.
- `四、结论` includes contribution, evidence, limitations, and future directions when available.
- No unsupported numeric claim, dataset, baseline, source venue, author list, or conclusion has been invented.
- The tone is formal monthly-report prose, not bullet-point research notes.
- If the output is saved, the file is named `article-summary.md` unless the user requested another path.

Reject or revise these anti-patterns:

- `二、文章结构` only translates headings or writes one-line labels such as `Introduction：介绍研究背景`.
- `二、文章结构` repeats the same mechanical phrase in most entries, especially `其作用是`, `它负责`, or `该部分承担`.
- `三、涉及到的技术概念` is padded with low-value background terms that are not necessary for understanding the paper.
- Most concept entries are generic definitions and do not explain why the concept matters in this paper.
- The concept list is long but misses the paper's core model, mechanism, metric, assumption, or approximation.
- The output sounds like a checklist rather than the user's monthly-report sample.
- The output has the required headings but section 1 and section 4 are each only
  one compressed paragraph, or the technical concept section contains fewer than
  6 paper-specific concepts for a normal paper.
