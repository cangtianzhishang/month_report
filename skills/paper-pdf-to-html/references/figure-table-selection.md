# Figure And Table Selection

Use this guide when deciding which visuals to crop or recreate.

## Include Visuals That Carry Structure Or Evidence

Prioritize:

1. Method architecture diagrams
2. System pipeline diagrams
3. Protocol timing diagrams
4. Algorithm flowcharts or pseudocode boxes
5. Network topology or scenario diagrams
6. Main comparison result tables
7. Ablation tables
8. Performance curves that support the main claim
9. Taxonomy figures in survey papers
10. Failure case or qualitative comparison figures, if central to the argument

## Usually Skip

- Decorative overview images with no technical content
- Repeated curves where one representative plot is enough
- Dataset sample images unless the paper's task is visual and the samples explain the problem
- Long tables of minor hyperparameters unless they affect interpretation
- Related-work tables that are not used later in the paper's argument
- Screenshots that do not support a method or result claim

## How Many Visuals

Default target:

- short conference paper: 3-6 visuals
- long journal paper: 4-8 visuals
- thesis or dissertation chapter: 6-12 visuals
- survey paper: 4-10 visuals, mostly taxonomy/comparison/challenge tables

Use fewer when the paper is simple. Use more only when each visual is necessary for understanding.

## Cropping Rules

- Crop tightly enough to remove page margins, headers, and unrelated columns.
- Keep figure labels, legends, axis labels, and captions when they are needed to interpret the image.
- If the caption is long, crop the image itself and rewrite the caption in HTML.
- For multi-panel figures, keep panels together if the comparison matters; split panels only when each panel is explained separately.
- Preserve table headers and units.
- Use filenames that encode meaning:

```text
fig-01-architecture.png
fig-02-routing-workflow.png
table-01-main-results.png
table-02-ablation.png
```

## Explanation Rules

Every visual must answer:

1. What is shown?
2. Why is it included?
3. Which paper claim does it support?
4. What should the reader notice first?
5. Is there any limitation or ambiguity?

## If Visual Extraction Is Weak

If exact cropping is not technically available:

1. Render only the candidate page that contains the selected visual.
2. Crop the relevant page area manually if possible.
3. Delete the temporary full-page render after the crop is created.
4. If cropping is still not possible and the visual is essential, include a single page-level or large-area fallback image and identify the visual by page and label.
5. State the limitation in the HTML.

Do not silently omit a key figure just because cropping is inconvenient.

Do not render or keep all PDF pages as screenshots. The final `assets/` folder should contain only images referenced by `index.html`.
