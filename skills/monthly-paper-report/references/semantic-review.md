# Semantic Review

Use model review for semantic quality gates. Scripts may check that review files exist and contain a passing decision, but only the model decides whether content is faithful, specific, and useful.

## Review File Contract

Each semantic review artifact must start with exactly one of these lines:

```text
Decision: pass
```

or:

```text
Decision: revise
```

Use `Decision: revise` when the content is structurally present but semantically weak, generic, unsupported, mistranslated, inconsistent with the source, or missing the paper's actual method/results/contribution.

After the decision line, include concise bullets:

- `Evidence`: source sections or claims checked.
- `Problems`: concrete issues, or `None`.
- `Required fixes`: exact content changes needed, or `None`.

## Reading Review

Output: `reading-review.md`

Input:

- source PDF when available
- `index.html`
- generated figures/assets when relevant

Pass only when:

- the reading HTML identifies the paper's problem, method, results, limits, and contribution accurately.
- the `monthly` section contains usable material for monthly reporting, not generic filler.
- figures or tables used in the HTML support the claims made around them.
- uncertainty is explicit instead of invented.

Revise when:

- core method or experiment design is missing.
- results are stated without the relevant metric, comparison, or condition.
- contribution is only a generic restatement of the abstract.
- important limitations or assumptions are omitted.

## Monthly Brief Review and Repair

Output: `monthly-brief-review.md`

Input:

- `index.html`
- current `monthly-brief.md`

The script `extract_monthly_brief.py` may create a draft, but the model must review or repair the brief before the paper can be considered done.

Pass only when:

- every field is filled with paper-specific content.
- the one-sentence thesis captures the actual contribution.
- research topic, core problem, method, key technologies, results, contribution, and limitations are mutually consistent.
- technical term tags contain core concepts from this paper, not broad background words.

Revise by rewriting `monthly-brief.md` when:

- fields are copied mechanically from the HTML but do not read as a coherent brief.
- key technologies omit the method's central mechanisms.
- results/contributions are vague, unsupported, or interchangeable with another paper.

## Article Source Material Review

Output: `article-summary-input-review.md`

Input:

- draft `article-summary-input.md`
- `index.html`
- `monthly-brief.md`

The script `extract_article_inputs.py` may create a draft by extracting fixed HTML sections. The model must curate that draft before `paper-html-to-article-summary` uses it.

Pass only when:

- the material includes enough evidence for the article's introduction, structure, technical concepts, and conclusion.
- method and result details survive any compression.
- irrelevant glossary-like or duplicated material is removed.
- uncertain or missing evidence is marked plainly.

Revise by editing `article-summary-input.md` when:

- character truncation removed important method/result evidence.
- technical concepts are listed without explaining their role in this paper.
- the input would force the article writer to invent missing details.

## Article Summary Review

Output: `article-summary-review.md`

Input:

- `index.html`
- `monthly-brief.md`
- `article-summary-input.md`
- `article-summary.md`

Pass only when:

- the summary is faithful to the paper and the reading HTML.
- the summary meets the length/depth guidance from `paper-html-to-article-summary`:
  normal papers are usually 1,200-2,200 Chinese characters, and survey/review or
  taxonomy papers are usually 2,000-3,500 Chinese characters unless the user
  explicitly asked for compression.
- the article structure section is not merely a translated table of contents.
- technical concepts are specific to this paper and explain how they function in the method.
- results and conclusions are supported by the source material.
- the text is not padded with generic background, formulaic sentences, or repeated template phrasing.

Revise when:

- the article is structurally complete but too short for the paper type.
- a required section exists but is shallow or content-free.
- method, result, or contribution claims are too broad to verify against the source.
- technical concepts are low-value glossary entries instead of paper-specific explanations.

## Final Report Review

Output: `final-report-review.md`

Input:

- `monthly-report.md`
- `monthly-learning-summary.md`
- `monthly-paper-articles.md`

This review is optional unless the user asks for final content QA. It should not rewrite assembled sections by default.

Pass only when:

- the report reads as one coherent monthly report.
- the learning summary reflects the actual collection of papers.
- repeated phrasing or duplicated claims do not make the report look mechanically assembled.
- no assembled section appears missing, garbled, or out of order.
