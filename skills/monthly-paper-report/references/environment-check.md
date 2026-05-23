# Environment Check

Run `scripts/check_environment.py` before the monthly workflow does any expensive or generative work.

## What It Checks

- A modern Python runtime is being used. On this Windows machine, do not trust bare `python` because it may point to unrelated software such as OPNET.
- PyYAML is importable, so YAML manifests can be loaded.
- pypdf is importable, so PDF text inventory extraction can run.
- PyMuPDF is importable when automatic PDF rendering/cropping support is needed.
- Required skills and deterministic scripts exist.
- Skill, template, script, manifest, HTML, and Markdown files can be read as UTF-8.
- Existing outputs do not contain common mojibake markers configured in `check_environment.py`.
- The manifest has a usable `papers` list, unique paper IDs, unique work directories, and a consistent `paper_count`.
- Paper work directories and source PDFs are present when expected.

## Rules

- All skill files, templates, intermediate Markdown, YAML, JSON, and HTML must be UTF-8.
- Python scripts must use `encoding="utf-8"` for text file reads and writes.
- Do not pass large Chinese text through PowerShell pipelines, here-strings, or shell redirection when it can be written/read by Python directly.
- If mojibake markers are found, stop the workflow and fix encoding before generating summaries or assembling the report.
- If Python points to an unexpected runtime, call `load_workspace_dependencies` and use the bundled Python executable.
- Install missing dependencies with `python -m pip install -r requirements.txt` from the skill-suite repository root. Use the same Python interpreter that will run the skill scripts.

## Recommended Command

```powershell
$env:PYTHONIOENCODING = "utf-8"
$python = "<modern-python-exe>"
$skillsRoot = Join-Path $HOME ".codex\skills"
$skillRoot = Join-Path $skillsRoot "monthly-paper-report"
& $python (Join-Path $skillRoot "scripts\check_environment.py") `
  --manifest <report-root>\monthly-report-manifest.yaml `
  --root <report-root> `
  --write-report environment-check.md
```

Use `--strict` when starting a fresh monthly build. For resume mode, warnings may be acceptable only when they are understood and unrelated to the current run.
