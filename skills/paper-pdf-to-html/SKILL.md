---
name: paper-pdf-to-html
description: Convert a single academic paper PDF into a high-efficiency reading HTML document. Use when Codex needs to read a PDF paper, extract its core argument, select and crop necessary figures or tables, explain methods and results, and create an HTML artifact for human paper reading before downstream monthly paper summaries.
---

# Paper PDF to HTML

## Overview

Use this skill to transform one academic paper PDF into a focused HTML reading document. The HTML is not a raw PDF conversion and not a full translation. It is a curated reading artifact: concise paper content, method explanation, key figures/tables placed near the relevant explanation, result interpretation, limitations, and a handoff section for later monthly-report summarization.

## Output Contract

Always produce a local HTML deliverable and an asset folder:

```text
<paper-stem>-reading-html/
  index.html
  monthly-brief.md
  assets/
    fig-01-<short-name>.png
    table-01-<short-name>.png
  paper_inventory.md
  paper_text_by_page.json
```

The final `assets/` folder must contain only images used by `index.html`. Do not keep full-page PDF screenshots, contact sheets, debug renders, or unused page images in the final output directory.

Read `references/html-output-contract.md` before drafting the HTML. Read `references/monthly-brief-contract.md` before generating `monthly-brief.md`. Read `references/figure-table-selection.md` before selecting figures or tables. Read `references/resource-saving.md` when the paper is long, the user is processing multiple papers, or the task may exceed token limits. If `context-management` is available, use it to index or compress large PDF extraction outputs instead of loading them directly into context.

## Workflow

1. Create a working output directory named `<paper-stem>-reading-html`.
2. Run `scripts/pdf_inventory.py <paper.pdf> --out <output-dir>` when possible to extract metadata, page text, and figure/table caption candidates.
3. Build a paper map:
   - title, authors, venue/year when available
   - research problem
   - original paper section structure
   - author-proposed method, system, algorithm, framework, or survey taxonomy
   - experiment setup and key result claims
   - figures/tables that are necessary for understanding the method or results
4. Inspect only candidate visual pages for figures, tables, diagrams, formulas, and algorithm boxes. Use caption candidates, section headings, and page text to choose target pages before rendering. Do not render or save the full PDF as page images by default.
5. Select only high-signal figures/tables. Do not include decorative, redundant, or low-information images.
6. Render and crop only the selected figures/tables into `assets/`. If a temporary full-page render is required for cropping, store it outside the final output directory or delete it before finishing.
7. Place each selected figure/table near the section that explains it. Each visual must have:
   - original label if available, such as `Figure 3` or `Table II`
   - short Chinese explanation of what it shows
   - why it matters for understanding the paper
   - what conclusion it supports or fails to support
8. Write `index.html` as a standalone reading page with embedded CSS and relative image paths under `assets/`.
9. Add a `论文结构速览` section before the method details. It must map the original paper's major sections to their purpose, so the downstream single-paper monthly summary can fill its `文章结构` part without rereading the PDF. Write it as source material for a monthly report: not only section titles, but also what each major part contributes to understanding the paper.
10. Add a final `月报总结素材` section that gives structured handoff notes for the next monthly-report skill. It must include direct material for: `文章主要介绍内容`, `文章结构`, `涉及到的技术概念`, and `结论`.
11. Generate `monthly-brief.md` from high-density HTML elements only: header, `月报总结素材`, and compact term tags from `关键术语速查`. Prefer `scripts/extract_monthly_brief.py <index.html>` when possible.
12. Run `scripts/validate_reading_output.py <output-dir>` when possible.
13. Verify before finishing:
   - `index.html` opens locally
   - `monthly-brief.md` exists and contains only high-level monthly-synthesis fields
   - `index.html` uses the exact downstream section IDs: `route`, `structure`, `problem`, `method`, `results`, `limits`, `terms`, `monthly`
   - all image paths render
   - every included figure/table is explained
   - `assets/` contains no unused page screenshots or contact sheets
   - the HTML includes an explicit paper-structure section sufficient for the downstream article-summary template
   - no core method/result claim is unsupported by the PDF
   - missing information is marked as missing instead of invented

## Resource Budget Rules

- Do not paste or summarize the entire PDF text into the conversation. Use `paper_text_by_page.json` as an external artifact and read only the pages needed for the current section.
- For long papers or monthly batches, use `monthly-brief.md` as the default input to monthly synthesis. Use `context-management` only when searching long `paper_text_by_page.json`, extraction logs, draft HTML, or full article summaries.
- Prefer a two-pass workflow: first build a low-cost paper map from abstract, introduction, conclusion, section headings, captions, and key result pages; then inspect only the selected method/result pages in detail.
- Default visual budget:
  - short paper under 10 pages: 3-7 visuals
  - normal paper 10-20 pages: 4-8 visuals
  - long survey or thesis: create a lean HTML with 5-10 essential visuals unless the user explicitly requests exhaustive coverage
- For a monthly workflow, process papers one at a time and save each HTML. Do not try to generate all paper HTML files and the monthly report in one model turn.
- When the user asks for lower cost or faster processing, produce a `quick` version: title, thesis, compact original section structure, method, key result, 2-4 visuals, limitations, monthly handoff, and `monthly-brief.md`.

## HTML Writing Rules

- Use Chinese by default unless the user requests another language.
- Prefer connected explanatory paragraphs over bullet-heavy notes.
- Keep the HTML efficient for reading: remove paper boilerplate, compress related work, and focus on problem, method, evidence, and implications.
- Preserve important technical names, acronyms, formulas, protocol names, dataset names, and metrics in the original language when translation would reduce precision.
- Do not translate or paraphrase in a way that changes author claims.
- Separate author claims from Codex analysis.
- If the paper is a survey, emphasize taxonomy, compared method families, technical challenges, and future directions.
- If the paper is a method paper, emphasize model/algorithm design, system pipeline, experiment setup, metrics, baselines, ablation, and limitations.
- For `论文结构速览`, avoid bare heading translations. For `关键术语速查`, select high-value concepts and explain them in this paper's context; do not add low-value acronyms just to lengthen the list.

## Visual Handling Rules

- Do not include every figure/table. Include only visuals needed to understand the paper quickly.
- Prefer architecture diagrams, algorithm flowcharts, protocol timelines, system models, key experimental result tables, ablation tables, and comparison curves.
- If a table is text-heavy and extractable, recreate it as an HTML table instead of using a screenshot. If layout or symbols matter, crop it as an image.
- Keep cropped assets faithful. Do not redraw or simplify figures unless the user explicitly asks for a redesigned figure.
- If a figure cannot be cropped cleanly, include a page-level crop and explain the limitation.

## Non-Goals

This skill does not create the final monthly report. It creates the intermediate reading HTML used by later steps. Do not write the full monthly report unless another skill or the user explicitly asks for it.

This skill does not download papers. It starts from a user-provided PDF.
