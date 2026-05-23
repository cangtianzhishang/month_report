---
name: monthly-paper-learning-summary
description: Synthesize multiple lightweight paper monthly briefs into the opening monthly learning summary for a Chinese paper-reading monthly report. Use when Codex needs to turn several `monthly-brief.md` files, with `article-summary.md` only as fallback, into the report front-page section "学生本月思想、学习、工作情况汇报", including paper count, shared research theme, technical directions, learning gains, other work, and signature date.
---

# Monthly Paper Learning Summary

## Overview

Use this skill after several papers have already produced `monthly-brief.md` through `paper-pdf-to-html`. It synthesizes lightweight paper briefs into the monthly report's opening learning summary. The output should read like a formal monthly learning report, not a bibliography, not a paper list, and not a literature-review abstract.

## Inputs

Expected inputs:

- multiple `monthly-brief.md` files, preferred
- optional `article-summary.md` files only when a paper lacks `monthly-brief.md`
- optional user-provided month, paper count, non-paper work, next-step work, and signature date

If the user gives only a folder, find relevant `monthly-brief.md` files under it first. Fall back to `article-summary.md` only for papers without a brief. If the user gives no count, count foreign-language paper briefs from the inputs. Do not count Chinese literature unless the user explicitly says to include it.

## Output

Default output is a Markdown file:

```text
monthly-learning-summary.md
```

If the user gives a report folder, save it there. If the user asks for inline output only, return it in the conversation.

## Required Resources

Before drafting, read only what is needed:

- `templates/monthly-learning-summary.md` for the output skeleton.
- `references/synthesis-rules.md` for grouping and writing rules.
- `references/quality-check.md` before finalizing.
- `scripts/collect_monthly_briefs.py` to collect and validate many brief files into one compact `monthly-briefs-index.md`.

If there are many papers, the brief files should usually be short enough to read directly. Use `context-management` only when falling back to long `article-summary.md` files or large folders.

## Workflow

1. Run `scripts/collect_monthly_briefs.py` when working from a folder or manifest. Use its `monthly-briefs-index.md` as the main input for synthesis.
2. If a paper lacks `monthly-brief.md`, fall back to its `article-summary.md` and manually compress it into the same fields.
3. Extract from each brief/index entry:
   - paper title and source
   - research topic and core problem
   - method/framework/protocol/taxonomy
   - key technologies and term tags
   - result, contribution, or conclusion
   - limitations or follow-up direction
4. Cluster papers into 2-4 technical directions. Prefer meaningful directions such as routing, MAC/link layer, resource allocation, ISAC, SDN control, security/reliability, simulation/evaluation, survey/taxonomy.
5. Derive one shared monthly theme from the clusters. The theme must be more abstract than any one paper title.
6. Choose representative papers or technologies for each direction. Do not mention every paper unless there are very few.
7. Draft either:
   - expanded version: 500-700 Chinese characters for internal archive
   - compressed version: 250-320 Chinese characters when the user says the table has a strict word limit
8. Include non-paper work only if the user provided it or it is known from the current task context. Otherwise use a neutral placeholder such as `{本月其他学习/工作情况}` instead of inventing.
9. Save `monthly-learning-summary.md` unless the user requested inline output only.
10. Run the quality checklist before finishing.

## Writing Boundary

This skill does not assemble the full monthly report and does not rewrite each paper's article summary. It only writes the front-page monthly learning summary.
