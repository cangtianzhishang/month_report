# Resource Saving Workflow

Use this reference when token, time, or subscription limits matter.

## Core Principle

Do not treat PDF-to-HTML as full-document transcription. The output is a curated reading artifact. The expensive parts are full-page rendering, vision inspection, and repeated long-context paper reading. Avoid all three unless they change the final HTML.

When the `context-management` skill is installed, use it as the default storage layer for large intermediate outputs: PDF text extraction JSON, long inventory files, OCR logs, oversized HTML drafts, or multi-paper summary material. Keep full content in `.ctx/context.db`; retrieve only targeted snippets with search.

For monthly synthesis, do not use full HTML or full `article-summary.md` by default. Generate and use `monthly-brief.md`; it contains the high-level features needed for clustering and the front-page monthly learning summary.

## Recommended Low-Cost Pipeline

1. Run `scripts/pdf_inventory.py` to create `paper_text_by_page.json` and `paper_inventory.md`.
   - If the extracted text or inventory is long, index it with `context-management` and search by section/caption/result keywords instead of reading the whole file.
2. Read only:
   - title, abstract, keywords
   - introduction problem paragraphs
   - contribution list
   - section headings
   - figure/table caption candidates
   - experiment/result discussion
   - conclusion and limitations
3. Choose candidate visuals from captions before rendering pages.
4. Render only pages that contain selected candidate visuals.
5. Crop only the selected visuals into `assets/`.
6. Delete temporary page renders and contact sheets before final delivery.
7. Write the HTML from the paper map and selected visual explanations.
8. Even in low-cost mode, include a compact `论文结构速览` based on the extracted section headings. This is cheap to produce and prevents the downstream monthly article summary from losing its `文章结构` field.
9. Generate `monthly-brief.md` from header, `月报总结素材`, and compact term tags. This is the default input for `monthly-paper-learning-summary`.

## Context-Management Integration

Use these commands as patterns, replacing the paths as needed:

```powershell
$env:PYTHONIOENCODING = "utf-8"
$skillsRoot = Join-Path $HOME ".codex\skills"
$contextSkill = Join-Path $skillsRoot "context-management"

& python (Join-Path $contextSkill "scripts\ctx_index.py") `
  --project <report-root> `
  --source "paper-text:<paper-stem>" `
  --file <output-dir>\paper_text_by_page.json `
  --tags "paper,pdf-text,<paper-stem>"

& python (Join-Path $contextSkill "scripts\ctx_search.py") `
  --project <report-root> `
  --query "contribution protocol result limitation" `
  --source "paper-text:<paper-stem>"
```

For monthly batches, index each paper with a distinct source prefix, such as `paper-text:chen-2025-dpcs-sdma` and `paper-html:chen-2025-dpcs-sdma`. This makes later retrieval precise and prevents unrelated papers from mixing.

Monthly summary should normally read only:

```text
paper-a-reading-html/monthly-brief.md
paper-b-reading-html/monthly-brief.md
paper-c-reading-html/monthly-brief.md
```

Fallback to `article-summary.md` only when a paper has no brief or the brief is incomplete.

## Output Modes

### quick

Use when the user wants minimum cost or a paper is one of many monthly papers.

- 1 central thesis
- 3-5 paragraphs on problem and method
- compact original section structure
- 2-4 key visuals
- 1 compact result interpretation
- 5-10 technical terms
- monthly handoff notes aligned to `文章主要介绍内容`, `文章结构`, `涉及到的技术概念`, and `结论`

### standard

Default mode for one normal paper.

- full required HTML sections
- 4-8 key visuals
- detailed method and result interpretation
- concrete limitations
- monthly handoff notes aligned to the downstream single-paper monthly-summary template

### deep

Use only when the user explicitly asks for a deep reading artifact.

- more extensive section-by-section discussion
- additional ablation/comparison figures
- broader related-work positioning
- more careful formula/table explanation

## Monthly Workflow Advice

For 10-20 papers, do not process all PDFs in one turn. Use a staged pipeline:

1. Generate `quick` or `standard` HTML for each paper in separate turns.
2. Generate one single-paper monthly summary from each HTML.
3. Store summaries as separate Markdown files.
4. Run the monthly synthesis only after all single-paper summaries exist.

This keeps each model turn small and makes failures recoverable.
