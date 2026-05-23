---
name: monthly-paper-article-assembler
description: Assemble multiple single-paper `article-summary.md` files into one monthly paper article body without rewriting their content. Use when Codex needs to create `monthly-paper-articles.md` from existing article summaries using deterministic file concatenation, manifest ordering, validation, and optional renumbering.
---

# Monthly Paper Article Assembler

## Overview

Use this skill after `paper-html-to-article-summary` has produced one `article-summary.md` per paper. This skill does not summarize, paraphrase, or improve the articles. It assembles them into the monthly report body by direct file operations.

The model should not load all article bodies into context unless debugging a specific failed validation. The script reads and writes the files deterministically.

## Output

Default output:

```text
monthly-paper-articles.md
```

## Required Resources

Read only as needed:

- `references/manifest-schema.md` for accepted manifest fields.
- `references/quality-check.md` before finalizing.
- `scripts/assemble_articles.py` for deterministic assembly.

## Workflow

1. Prefer a manifest that lists the article files in the desired order.
2. If no manifest exists, scan the given root for `article-summary.md` files and sort by path.
3. Run `scripts/assemble_articles.py`.
4. Review the script's summary: number of files assembled, validation warnings, output path.
5. Do not rewrite article content manually. If a source article is bad, fix that source article first or report the validation warning.

## Commands

```powershell
$env:PYTHONIOENCODING = "utf-8"
$skillsRoot = Join-Path $HOME ".codex\skills"
$skillRoot = Join-Path $skillsRoot "monthly-paper-article-assembler"
& python (Join-Path $skillRoot "scripts\assemble_articles.py") `
  --manifest monthly-report-manifest.yaml `
  --out monthly-paper-articles.md
```

Without a manifest:

```powershell
$env:PYTHONIOENCODING = "utf-8"
$skillsRoot = Join-Path $HOME ".codex\skills"
$skillRoot = Join-Path $skillsRoot "monthly-paper-article-assembler"
& python (Join-Path $skillRoot "scripts\assemble_articles.py") `
  --root <report-root> `
  --out monthly-paper-articles.md
```

## Boundary

This skill only assembles the paper article body. It does not generate the front-page monthly learning summary and does not assemble the final monthly report.
