#!/usr/bin/env python3
"""Extract compact article-summary source material from a paper reading HTML."""

from __future__ import annotations

import argparse
import re
from html import unescape
from html.parser import HTMLParser
from pathlib import Path


SECTION_IDS = ["structure", "problem", "method", "results", "limits", "terms", "monthly"]


class TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:  # type: ignore[no-untyped-def]
        if tag in {"p", "div", "span", "h1", "h2", "h3", "h4", "li", "figcaption", "br"}:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in {"p", "div", "span", "h1", "h2", "h3", "h4", "li", "figcaption", "section", "figure"}:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if data.strip():
            self.parts.append(data)

    def text(self) -> str:
        raw = unescape("".join(self.parts))
        raw = re.sub(r"[ \t\r\f\v]+", " ", raw)
        raw = re.sub(r"\n\s*\n+", "\n", raw)
        return raw.strip()


def extract_element(html: str, element: str) -> str:
    if element == "header":
        match = re.search(r"<header\b[^>]*>(.*?)</header>", html, re.I | re.S)
    else:
        match = re.search(
            rf"<section\b[^>]*\bid=[\"']{re.escape(element)}[\"'][^>]*>(.*?)</section>",
            html,
            re.I | re.S,
        )
    if not match:
        return ""
    parser = TextExtractor()
    parser.feed(match.group(1))
    return parser.text()


def trim_lines(text: str, max_chars: int) -> str:
    text = text.strip()
    if len(text) <= max_chars:
        return text
    cut = text[:max_chars]
    last_break = cut.rfind("\n")
    if last_break > max_chars * 0.65:
        cut = cut[:last_break]
    return cut.rstrip() + "\n[truncated for article-summary drafting]"


def term_names(terms_text: str, max_terms: int = 20) -> str:
    lines = [line.strip() for line in terms_text.splitlines() if line.strip()]
    tags: list[str] = []
    for i, line in enumerate(lines):
        if line == "关键术语速查":
            continue
        short = len(line) <= 42
        next_is_explanation = i + 1 < len(lines) and len(lines[i + 1]) > len(line)
        acronymish = bool(re.search(r"[A-Z]{2,}|/", line))
        if short and (next_is_explanation or acronymish):
            if line not in tags:
                tags.append(line)
        if len(tags) >= max_terms:
            break
    return "、".join(tags)


def validate_required(html: str) -> list[str]:
    missing: list[str] = []
    if not re.search(r"<header\b", html, re.I):
        missing.append("header")
    for section_id in SECTION_IDS:
        if not re.search(rf"<section\b[^>]*\bid=[\"']{section_id}[\"']", html, re.I):
            missing.append(section_id)
    return missing


def build_material(html_path: Path) -> tuple[str, list[str]]:
    html = html_path.read_text(encoding="utf-8")
    missing = validate_required(html)

    blocks = {name: extract_element(html, name) for name in ["header", *SECTION_IDS]}
    tags = term_names(blocks["terms"])

    output = [
        "# Article Summary Source Material",
        "",
        f"Source HTML: {html_path}",
        "",
        "## Metadata",
        trim_lines(blocks["header"], 1200) or "文中未明确说明",
        "",
        "## Monthly Handoff",
        trim_lines(blocks["monthly"], 2600) or "文中未明确说明",
        "",
        "## Paper Structure",
        trim_lines(blocks["structure"], 1800) or "文中未明确说明",
        "",
        "## Problem",
        trim_lines(blocks["problem"], 1600) or "文中未明确说明",
        "",
        "## Method",
        trim_lines(blocks["method"], 3200) or "文中未明确说明",
        "",
        "## Results",
        trim_lines(blocks["results"], 2200) or "文中未明确说明",
        "",
        "## Limits",
        trim_lines(blocks["limits"], 1600) or "文中未明确说明",
        "",
        "## Technical Concepts Source",
        trim_lines(blocks["terms"], 2400) or "文中未明确说明",
        "",
        "## Technical Term Tags",
        tags or "文中未明确说明",
        "",
    ]
    if missing:
        output.extend(["## Extraction Warnings", "Missing fixed HTML elements: " + ", ".join(missing), ""])
    return "\n".join(output), missing


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", type=Path, help="Path to paper reading index.html")
    parser.add_argument("--out", type=Path, default=None, help="Output article-summary-input.md path")
    parser.add_argument("--strict", action="store_true", help="Fail if required HTML IDs are missing")
    args = parser.parse_args()

    out = args.out or args.html.with_name("article-summary-input.md")
    material, missing = build_material(args.html)
    if args.strict and missing:
        raise SystemExit("Missing fixed HTML elements: " + ", ".join(missing))
    out.write_text(material, encoding="utf-8")
    print(f"Wrote {out}")
    if missing:
        print("Warnings: missing " + ", ".join(missing))


if __name__ == "__main__":
    main()
