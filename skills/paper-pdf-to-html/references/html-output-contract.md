# HTML Output Contract

Use this contract for `index.html`.

## Required Page Structure

```html
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{paper title} - 高效阅读版</title>
  <style>
    /* standalone CSS */
  </style>
</head>
<body>
  <main>
    ...
  </main>
</body>
</html>
```

The page must be self-contained except for relative image assets in `assets/`.

`assets/` should contain only images used by this HTML page. Do not leave temporary full-page PDF renders, contact sheets, or unused crop attempts in the final artifact.

## Required Sections

Use these exact semantic elements and `id` values. Downstream skills and scripts rely on them:

```html
<header>...</header>
<section id="route">...</section>
<section id="structure">...</section>
<section id="problem">...</section>
<section id="method">...</section>
<section id="results">...</section>
<section id="limits">...</section>
<section id="terms">...</section>
<section id="monthly">...</section>
```

Do not rename these IDs. Display headings may vary slightly, but the IDs are fixed.

### 1. Header

Include:

- paper title
- Chinese title translation when useful
- authors
- venue/year/source when available
- one-sentence thesis

### 2. 阅读路线

Give a compact map of how to read the page:

1. problem and motivation
2. method or taxonomy
3. key figures/tables
4. experiments and evidence
5. limitations and monthly-report handoff

### 3. 论文结构速览

Map the original paper's major sections to their role in the paper. This section is required because the downstream single-paper monthly summary has an `文章结构` field.

Keep it compact but explicit. Use original section names when available. Distinguish method sections from experiment/result sections. If the original structure is unclear, mark the uncertainty instead of inventing headings.

Write this as useful monthly-report source material, not as a bare table of contents. For each major section, briefly explain what it covers and how it contributes to the paper's argument. Avoid repeating the same phrase such as `this section is used to...` for every entry.

### 4. 论文解决什么问题

Explain:

- the practical or theoretical problem
- why existing methods are insufficient
- what assumptions or scenario the paper focuses on

### 5. 作者做了什么

Explain the core contribution. This section must answer:

- What did the authors build, propose, prove, or summarize?
- What are the main components?
- How does the method/process work?
- What is different from prior work?

### 6. 方法与系统机制

Explain the method, framework, protocol, taxonomy, or system. Use subsections as needed.

Place necessary figures/tables near the explanation:

```html
<figure>
  <img src="assets/fig-01-method-architecture.png" alt="Figure 1 method architecture">
  <figcaption>
    <strong>Figure 1.</strong> 图中展示了... 这张图的作用是...
  </figcaption>
</figure>
```

### 7. 实验与结果

Explain:

- datasets, simulation environment, testbed, or evaluation scenario
- baselines or comparison methods
- metrics
- key quantitative results
- what the results actually prove
- what they do not prove

If the paper has no experiment, explain what kind of evidence it uses instead.

### 8. 局限与可疑点

List concrete limitations, not generic criticism. Examples:

- missing baseline
- unrealistic simulation assumption
- weak ablation
- no scalability test
- unclear parameter setting
- no real-world deployment
- overclaim relative to evidence

### 9. 关键术语速查

Provide 8-20 terms needed to understand the paper. Definitions should be short and contextual, not dictionary entries.

Choose terms by reading value, not by count. A short mathematical or protocol paper may only need a small set of core concepts; a survey may need more. Prefer concepts that explain the paper's model, mechanism, assumptions, metrics, approximations, or evidence. Do not pad the list with low-value acronyms.

### 10. 月报总结素材

This section is for downstream monthly-report skills. Include:

```markdown
研究主题：
核心问题：
文章主要介绍内容素材：
文章结构素材：
作者方法：
关键技术：
涉及到的技术概念素材：
实验/结果：
主要贡献：
不足：
结论素材：
可归入的月报方向：
推荐用于月报的一句话：
```

This section must live in `<section id="monthly">`. The labels above are stable API-like labels for downstream extraction. Do not rename them. If a label cannot be supported by the paper, keep the label and write `文中未明确说明`.

## HTML Design Requirements

- Use a clean reading layout, max-width around 900-1100px.
- Use a sticky or top table of contents when the page is long.
- Avoid decorative gradients and marketing-style hero sections.
- Use high contrast, readable font sizes, and clear heading hierarchy.
- Figures should not overflow the viewport.
- Tables should be readable on desktop and mobile; wrap wide tables in a horizontal scroll container.
- Use callouts sparingly for the central thesis, key result, and limitations.

## Quality Requirements

- The HTML must help a reader understand the paper faster than reading the PDF from scratch.
- Do not include unexplained images.
- Do not include full-page screenshots unless an essential figure/table cannot be cropped and the limitation is stated.
- Do not include large raw copied blocks from the paper.
- Do not invent result numbers, datasets, authors, venues, or figure meanings.
- Mark uncertain extraction with `文中未明确说明` or `需要回看原文确认`.
