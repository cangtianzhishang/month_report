#!/usr/bin/env python
"""Extract a lightweight text inventory from a paper PDF.

This helper intentionally does not decide which figures matter. It gives Codex
page text, metadata, and caption candidates so the visual reading pass can be
faster and less error-prone.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

from pypdf import PdfReader


CAPTION_RE = re.compile(
    r"^\s*((fig\.?|figure|table|tab\.?|图|表)\s*[\w\dIVXivx一二三四五六七八九十\-\.]*[:：.\s].*)$",
    re.IGNORECASE,
)


def safe_meta(value: Any) -> str:
    if value is None:
        return ""
    return clean_text(str(value).strip())


def clean_text(text: str) -> str:
    return "".join(ch for ch in text if not 0xD800 <= ord(ch) <= 0xDFFF)


def extract_inventory(pdf_path: Path) -> dict[str, Any]:
    reader = PdfReader(str(pdf_path))
    metadata = reader.metadata or {}
    pages = []
    captions = []

    for index, page in enumerate(reader.pages, start=1):
        try:
            text = clean_text(page.extract_text() or "")
        except Exception as exc:  # keep inventory useful on partially broken PDFs
            text = f"[TEXT_EXTRACTION_ERROR: {type(exc).__name__}: {exc}]"

        page_captions = []
        for line in text.splitlines():
            line = " ".join(line.split())
            match = CAPTION_RE.match(line)
            if match:
                page_captions.append(line)
                captions.append({"page": index, "caption": line})

        pages.append(
            {
                "page": index,
                "char_count": len(text),
                "caption_candidates": page_captions,
                "text": text,
            }
        )

    return {
        "source_pdf": str(pdf_path),
        "page_count": len(reader.pages),
        "metadata": {str(k): safe_meta(v) for k, v in metadata.items()},
        "caption_candidates": captions,
        "pages": pages,
    }


def write_markdown(inventory: dict[str, Any], path: Path) -> None:
    lines = []
    lines.append("# Paper Inventory")
    lines.append("")
    lines.append(f"Source PDF: `{inventory['source_pdf']}`")
    lines.append(f"Page count: {inventory['page_count']}")
    lines.append("")
    lines.append("## Metadata")
    lines.append("")
    for key, value in inventory["metadata"].items():
        if value:
            lines.append(f"- `{key}`: {value}")
    if not any(inventory["metadata"].values()):
        lines.append("- No PDF metadata found.")
    lines.append("")
    lines.append("## Caption Candidates")
    lines.append("")
    if inventory["caption_candidates"]:
        for item in inventory["caption_candidates"]:
            lines.append(f"- Page {item['page']}: {item['caption']}")
    else:
        lines.append("- No caption candidates found by regex. Inspect page images manually.")
    lines.append("")
    lines.append("## Page Text Lengths")
    lines.append("")
    for page in inventory["pages"]:
        lines.append(f"- Page {page['page']}: {page['char_count']} characters")
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract page text and caption candidates from a PDF.")
    parser.add_argument("pdf", type=Path, help="Path to the input PDF.")
    parser.add_argument("--out", type=Path, default=None, help="Output directory.")
    args = parser.parse_args()

    pdf_path = args.pdf.expanduser().resolve()
    if not pdf_path.exists():
        raise SystemExit(f"PDF not found: {pdf_path}")

    out_dir = args.out or pdf_path.with_name(f"{pdf_path.stem}-reading-html")
    out_dir.mkdir(parents=True, exist_ok=True)

    inventory = extract_inventory(pdf_path)
    json_path = out_dir / "paper_text_by_page.json"
    md_path = out_dir / "paper_inventory.md"

    json_path.write_text(json.dumps(inventory, ensure_ascii=False, indent=2), encoding="utf-8")
    write_markdown(inventory, md_path)

    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
