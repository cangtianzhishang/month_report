# Quality Check

Before finalizing, verify:

- The script assembled the expected number of papers.
- No source `article-summary.md` file is missing.
- Every article contains metadata labels: `原文题目`, `原文作者`, `文章来源`.
- Every article contains the four required sections:
  - `一、文章主要介绍内容`
  - `二、文章结构`
  - `三、涉及到的技术概念`
  - `四、结论`
- The output is a direct assembly; article content was not paraphrased by the model.
- If manifest `paper_count` exists, it matches the assembled count or the mismatch is reported.
