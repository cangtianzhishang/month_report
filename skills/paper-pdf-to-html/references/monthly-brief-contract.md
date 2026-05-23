# Monthly Brief Contract

Use this contract for `monthly-brief.md`.

## Purpose

`monthly-brief.md` is the lightweight input for `monthly-paper-learning-summary`. It lets monthly synthesis cluster 10-20 papers without reading every full HTML or every full `article-summary.md`.

It is not a replacement for the human reading HTML and not a formal single-paper article summary.

## Source Elements

Generate the brief from these HTML elements only:

1. `header`
   - original title
   - Chinese title
   - authors
   - source/year
   - one-sentence thesis
2. `#monthly`
   - research topic
   - core problem
   - author method
   - key technologies
   - experiment/result
   - main contribution
   - limitation
   - monthly direction
   - recommended one-sentence monthly wording
3. `#terms`
   - term names as tags

Optional fallback only when `#monthly` is weak or missing:

- first paragraph of `#problem`
- first paragraph or subheadings of `#method`
- key-number paragraph from `#results`
- compact limitation phrase from `#limits`

Do not include figure captions, full method explanations, article structure details, CSS, navigation text, or full paper text.

## Required Fields

```markdown
# Monthly Brief

标题：
中文题名：
作者：
来源年份：
一句话主旨：
研究主题：
核心问题：
作者方法：
关键技术：
主要结果：
主要贡献：
不足/后续方向：
可归入的月报方向：
推荐用于月报的一句话：
术语标签：
```

## Field Rules

- `术语标签` should be comma-separated terms, not full definitions.
- Prefer 250-500 Chinese characters total after metadata.
- Missing required information should be `文中未明确说明`, not invented.
- The brief should be dense enough for monthly clustering, but too short to serve as a paper summary.
