#!/usr/bin/env python3
"""Extract a lightweight monthly brief from a paper reading HTML file."""

from __future__ import annotations

import argparse
import re
from html import unescape
from html.parser import HTMLParser
from pathlib import Path


FIELDS = [
    "研究主题",
    "核心问题",
    "文章主要介绍内容素材",
    "文章结构素材",
    "文章结构",
    "作者方法",
    "关键技术",
    "涉及到的技术概念素材",
    "实验/结果",
    "主要贡献",
    "不足",
    "结论素材",
    "可归入的月报方向",
    "推荐用于月报的一句话",
]


class TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:  # type: ignore[no-untyped-def]
        if tag in {"p", "div", "span", "h1", "h2", "h3", "li", "figcaption", "br"}:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in {"p", "div", "span", "h1", "h2", "h3", "li", "figcaption", "section"}:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if data.strip():
            self.parts.append(data)

    def text(self) -> str:
        raw = unescape("".join(self.parts))
        raw = re.sub(r"[ \t\r\f\v]+", " ", raw)
        raw = re.sub(r"\n\s*\n+", "\n", raw)
        return raw.strip()


def extract_block(html: str, tag_or_id: str) -> str:
    if tag_or_id == "header":
        match = re.search(r"<header\b[^>]*>(.*?)</header>", html, re.I | re.S)
    else:
        match = re.search(
            rf"<section\b[^>]*\bid=[\"']{re.escape(tag_or_id)}[\"'][^>]*>(.*?)</section>",
            html,
            re.I | re.S,
        )
    if not match:
        return ""
    parser = TextExtractor()
    parser.feed(match.group(1))
    return parser.text()


def parse_labeled_lines(text: str) -> dict[str, str]:
    result: dict[str, str] = {}
    joined = "|".join(map(re.escape, FIELDS))
    for label in FIELDS:
        pattern = rf"{re.escape(label)}\s*[:：]\s*(.*?)(?=\n\s*(?:{joined})\s*[:：]|\Z)"
        match = re.search(pattern, text, re.S)
        if match:
            value = re.sub(r"\s+", " ", match.group(1)).strip()
            result[label] = value
    return result


def header_value(header: str, label: str) -> str:
    lines = [line.strip() for line in header.splitlines() if line.strip()]
    for idx, line in enumerate(lines):
        if line.startswith(label):
            value = line[len(label) :].strip(" ：:")
            if value:
                return value
            if idx + 1 < len(lines):
                return lines[idx + 1].strip(" ：:")
    return ""


def term_tags(terms_text: str, max_terms: int = 12) -> str:
    lines = [line.strip() for line in terms_text.splitlines() if line.strip()]
    skip = {"关键术语速查"}
    tags: list[str] = []
    for i, line in enumerate(lines):
        if line in skip:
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


def build_brief(html_path: Path) -> str:
    html = html_path.read_text(encoding="utf-8")
    header = extract_block(html, "header")
    monthly_text = extract_block(html, "monthly")
    terms_text = extract_block(html, "terms")
    monthly = parse_labeled_lines(monthly_text)
    tags = term_tags(terms_text)

    title_lines = [line.strip() for line in header.splitlines() if line.strip()]
    title = title_lines[0] if title_lines else "文中未明确说明"
    chinese_title = title_lines[1] if len(title_lines) > 1 else ""

    source = header_value(header, "来源") or "文中未明确说明"
    authors = header_value(header, "作者") or "文中未明确说明"
    thesis = header_value(header, "一句话") or monthly.get("推荐用于月报的一句话", "文中未明确说明")

    lines = [
        "# Monthly Brief",
        "",
        f"标题：{title}",
        f"中文题名：{chinese_title or '文中未明确说明'}",
        f"作者：{authors}",
        f"来源年份：{source}",
        f"一句话主旨：{thesis}",
        f"研究主题：{monthly.get('研究主题', '文中未明确说明')}",
        f"核心问题：{monthly.get('核心问题', '文中未明确说明')}",
        f"作者方法：{monthly.get('作者方法', '文中未明确说明')}",
        f"关键技术：{monthly.get('关键技术', tags or '文中未明确说明')}",
        f"主要结果：{monthly.get('实验/结果', '文中未明确说明')}",
        f"主要贡献：{monthly.get('主要贡献', '文中未明确说明')}",
        f"不足/后续方向：{monthly.get('不足', '文中未明确说明')}",
        f"可归入的月报方向：{monthly.get('可归入的月报方向', '文中未明确说明')}",
        f"推荐用于月报的一句话：{monthly.get('推荐用于月报的一句话', thesis)}",
        f"术语标签：{tags or '文中未明确说明'}",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", type=Path, help="Path to reading index.html")
    parser.add_argument("--out", type=Path, default=None, help="Output monthly-brief.md path")
    args = parser.parse_args()

    out = args.out or args.html.with_name("monthly-brief.md")
    brief = build_brief(args.html)
    out.write_text(brief, encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
