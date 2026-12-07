from __future__ import annotations

import re
from pathlib import Path

import config

CHAR_W = config.FONT_SIZE * 0.602
FONT_STACK = (
    "ui-monospace, 'JetBrains Mono', 'Fira Code', 'SF Mono', "
    "'Cascadia Mono', Menlo, Consolas, 'DejaVu Sans Mono', monospace"
)
ART = (Path(__file__).resolve().parent / "art.txt").read_text("utf-8").rstrip("\n").split("\n")


def escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _colour_value(value: str) -> list[tuple[str, str]]:
    runs: list[tuple[str, str]] = []
    for chunk in re.split(r"(\{[^}]*\})", value):
        if not chunk:
            continue
        if chunk.startswith("{") and chunk.endswith("}"):
            for piece in re.split(r"([+-][\d,]+)", chunk):
                if not piece:
                    continue
                if piece.startswith("+"):
                    runs.append((piece, "plus"))
                elif piece.startswith("-") and piece[1:2].isdigit():
                    runs.append((piece, "minus"))
                else:
                    runs.append((piece, "accent"))
        else:
            runs.append((chunk, "value"))
    return runs


def build_rows(fields: list[tuple[str, list[tuple[str, str]]]], header: str) -> list[list[tuple[str, str]]]:
    width = config.INFO_COLUMNS
    for _, entries in fields:
        for label, value in entries:
            width = max(width, len(label) + len(value) + 4)

    user, _, host = header.partition("@")
    rows: list[list[tuple[str, str]]] = [
        [(user, "user"), ("@", "at"), (host, "user")],
        [("-" * len(header), "dots")],
    ]

    for title, entries in fields:
        rows.append([])
        bar = width - len(title) - 4
        rows.append([("-- ", "dots"), (title, "section"), (" " + "-" * max(bar, 0), "dots")])
        for label, value in entries:
            dots = width - len(label) - len(value) - 3
            row: list[tuple[str, str]] = [(label + ":", "label")]
            if dots > 0:
                row.append((" " + "." * dots + " ", "dots"))
            else:
                row.append((" ", "dots"))
            row.extend(_colour_value(value))
            rows.append(row)
    return rows


def render(rows: list[list[tuple[str, str]]], theme_name: str) -> str:
    theme = config.THEMES[theme_name]
    art_width = max(len(line) for line in ART)
    info_width = max(sum(len(text) for text, _ in row) for row in rows)
    line_count = max(len(ART), len(rows))

    width = round(config.PADDING * 2 + (art_width + config.GUTTER + info_width) * CHAR_W) + 10
    height = round(config.TITLE_BAR + config.PADDING * 2 + line_count * config.LINE_HEIGHT)

    art_x = config.PADDING
    info_x = config.PADDING + (art_width + config.GUTTER) * CHAR_W
    art_offset = (line_count - len(ART)) // 2
    info_offset = (line_count - len(rows)) // 2

    def baseline(index: int) -> float:
        return config.TITLE_BAR + config.PADDING + (index + 0.8) * config.LINE_HEIGHT

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="Terminal-style card with {config.GITHUB_USER} GitHub statistics">',
        f'<rect width="{width}" height="{height}" rx="10" fill="{theme["bg"]}" '
        f'stroke="{theme["border"]}"/>',
    ]

    if config.TITLE_BAR:
        out.append(
            f'<path d="M0 10a10 10 0 0 1 10-10h{width - 20}a10 10 0 0 1 10 10'
            f'v{config.TITLE_BAR - 10}H0Z" fill="{theme["chrome"]}"/>'
        )
        out.append(
            f'<line x1="0" y1="{config.TITLE_BAR}" x2="{width}" y2="{config.TITLE_BAR}" '
            f'stroke="{theme["border"]}"/>'
        )
        for index, colour in enumerate(("#ff5f56", "#ffbd2e", "#27c93f")):
            out.append(
                f'<circle cx="{18 + index * 16}" cy="{config.TITLE_BAR / 2}" r="5" fill="{colour}"/>'
            )
        out.append(
            f'<text x="{width / 2}" y="{config.TITLE_BAR / 2 + 4}" text-anchor="middle" '
            f'font-family="{FONT_STACK}" font-size="11" fill="{theme["section"]}">'
            f'{escape(config.WINDOW_TITLE)}</text>'
        )

    out.append(f'<g font-family="{FONT_STACK}" font-size="{config.FONT_SIZE}" xml:space="preserve">')

    for index, line in enumerate(ART):
        spans = []
        for char in line:
            key = "art"
            spans.append(f'<tspan fill="{theme[key]}">{escape(char)}</tspan>')
        out.append(f'<text x="{art_x}" y="{baseline(index + art_offset):.1f}">{"".join(spans)}</text>')

    for index, row in enumerate(rows):
        if not row:
            continue
        spans = "".join(
            f'<tspan fill="{theme[key]}">{escape(text)}</tspan>' for text, key in row
        )
        out.append(f'<text x="{info_x:.1f}" y="{baseline(index + info_offset):.1f}">{spans}</text>')

    out.append("</g></svg>")
    return "\n".join(out) + "\n"
