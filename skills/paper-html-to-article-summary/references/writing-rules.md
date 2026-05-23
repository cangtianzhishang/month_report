# Writing Rules

## Style

- Write in Chinese unless the user requests otherwise.
- Match the user's monthly report style: formal learning report prose, not Markdown notes.
- Prefer connected paragraphs in `一、文章主要介绍内容` and `四、结论`.
- Use named entries in `二、文章结构` and `三、涉及到的技术概念` because those sections need scanability.
- Preserve technical names, protocol names, model names, metrics, dataset names, and formulas in English when translation would reduce precision.
- The target style is the user's monthly-report sample: natural explanatory prose, not a checklist. Avoid repeating template phrases such as `其作用是`, `它负责`, `该部分承担` in consecutive entries.

## Evidence Rules

- Treat the reading HTML as the primary evidence source.
- Use `月报总结素材`, `论文结构速览`, `实验与结果`, `局限与可疑点`, and `关键术语速查` as the highest-value sections.
- Do not invent experiment numbers, datasets, baselines, source venues, authors, or author conclusions.
- If a field is missing, write `文中未明确说明` only where the template requires the field; otherwise omit the unsupported detail.
- If the HTML and companion files conflict, prefer the more specific source and state uncertainty if it affects the summary.

## Section-Specific Rules

### 一、文章主要介绍内容

This section is not an abstract rewrite. It should move through:

1. problem background and why the problem matters
2. what the authors propose or summarize
3. how the method/framework/protocol works
4. results, evidence, challenges, or trends

For a survey paper, emphasize taxonomy, compared method families, technical challenges, and future directions. For a method paper, emphasize system design, algorithm/protocol workflow, experiment setup, metrics, baselines, and limitations.

### 二、文章结构

Cover the paper's major structure. Use original section names when available. Each entry should read like a short explanatory paragraph: first state what the section discusses, then naturally explain how it advances the paper.

Do not write only translated headings. Do not mechanically force every item into the same sentence pattern. A good structure section usually has 4-7 entries for a normal paper and more only when the source genuinely has more major parts. The goal is complete coverage of the paper's argument, not a fixed item count.

### 三、涉及到的技术概念

Explain concepts in the context of this paper. Avoid encyclopedia-style generic definitions. Include concepts that a reader must understand to follow the method or results.

Select concepts by importance, not by quantity. A concise paper may only need 6-8 concepts; a method-heavy or survey paper may need more. Prefer core models, mechanisms, variables, metrics, assumptions, and approximations over ordinary background acronyms. Each entry should answer enough of these questions to support reading: what the concept means, why this paper needs it, and which part of the paper becomes clearer after understanding it.

Do not pad the list with low-value terms just to make it longer. If a concept is common background and does not help explain this specific paper, omit it.

### 四、结论

This section should be more judgmental than section one. It should include:

- the problem solved and overall contribution
- why the method/framework can address the problem
- result evidence or survey conclusions
- limitations, open problems, or follow-up directions

Clearly distinguish author conclusions from Codex analysis.
