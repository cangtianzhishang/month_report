---
name: monthly-report-assembler
description: Assemble the final monthly paper report Markdown from prebuilt components without rewriting content. Use when Codex needs to combine `monthly-learning-summary.md`, `monthly-paper-articles.md`, optional next-month plan, month metadata, and signature date into `monthly-report.md` through deterministic file assembly.
---

# Monthly Report Assembler

## Overview

Use this skill after:

- `monthly-paper-learning-summary` has produced `monthly-learning-summary.md`
- `monthly-paper-article-assembler` has produced `monthly-paper-articles.md`

This skill is script-driven. It does not summarize, rewrite, or re-evaluate the paper content. It assembles existing components into the final monthly report Markdown.

## Output

Default output:

```text
monthly-report.md
```

## Required Resources

Read only as needed:

- `references/manifest-schema.md` for accepted manifest fields.
- `references/quality-check.md` before finalizing.
- `scripts/assemble_report.py` for deterministic assembly.

## Workflow

1. Collect paths for:
   - monthly learning summary
   - assembled paper article body
   - optional next-month plan
2. Prefer a manifest for stable paths and metadata.
3. Run `scripts/assemble_report.py`.
4. Review count/format warnings from the script.
5. Do not manually rewrite component content unless the user explicitly asks.

## Commands

```powershell
$env:PYTHONIOENCODING = "utf-8"
$skillsRoot = Join-Path $HOME ".codex\skills"
$skillRoot = Join-Path $skillsRoot "monthly-report-assembler"
& python (Join-Path $skillRoot "scripts\assemble_report.py") `
  --manifest monthly-report-manifest.yaml `
  --out monthly-report.md
```

Without a manifest:

```powershell
$env:PYTHONIOENCODING = "utf-8"
$skillsRoot = Join-Path $HOME ".codex\skills"
$skillRoot = Join-Path $skillsRoot "monthly-report-assembler"
& python (Join-Path $skillRoot "scripts\assemble_report.py") `
  --learning-summary monthly-learning-summary.md `
  --articles monthly-paper-articles.md `
  --out monthly-report.md
```

## Boundary

This skill creates Markdown assembly only. Word/docx rendering should be handled by a later document-formatting skill or script.
