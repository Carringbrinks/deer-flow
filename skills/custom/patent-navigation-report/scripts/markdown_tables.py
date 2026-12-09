#!/usr/bin/env python3
"""Parse Markdown pipe tables for report-package scripts."""

from __future__ import annotations

import re
from dataclasses import dataclass


SEPARATOR_CELL_RE = re.compile(r"^:?-{3,}:?$")


@dataclass(frozen=True)
class MarkdownTable:
    section: str
    headers: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]


def clean_cell(value: str) -> str:
    """Convert common Markdown table escapes to normal cell text."""
    return (
        value.strip()
        .replace("\\|", "|")
        .replace("<br>", "\n")
        .replace("<br/>", "\n")
        .replace("<br />", "\n")
    )


def split_table_row(line: str) -> list[str]:
    """Split a pipe-table row while preserving escaped pipes."""
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]

    cells: list[str] = []
    current: list[str] = []
    escaped = False
    for character in stripped:
        if escaped:
            current.append(character)
            escaped = False
        elif character == "\\":
            escaped = True
            current.append(character)
        elif character == "|":
            cells.append(clean_cell("".join(current)))
            current = []
        else:
            current.append(character)
    cells.append(clean_cell("".join(current)))
    return cells


def is_separator_row(line: str) -> bool:
    cells = split_table_row(line)
    return bool(cells) and all(SEPARATOR_CELL_RE.fullmatch(cell) for cell in cells)


def parse_markdown_tables(text: str) -> list[MarkdownTable]:
    """Return all pipe tables together with their nearest Markdown heading."""
    lines = text.splitlines()
    section = ""
    tables: list[MarkdownTable] = []
    index = 0

    while index < len(lines):
        line = lines[index]
        if re.match(r"^#{1,6}\s+", line):
            section = line.lstrip("#").strip()
        if (
            line.strip().startswith("|")
            and index + 1 < len(lines)
            and is_separator_row(lines[index + 1])
        ):
            headers = tuple(split_table_row(line))
            rows: list[tuple[str, ...]] = []
            index += 2
            while index < len(lines) and lines[index].strip().startswith("|"):
                row = tuple(split_table_row(lines[index]))
                if any(row):
                    if len(row) < len(headers):
                        row += ("",) * (len(headers) - len(row))
                    elif len(row) > len(headers):
                        row = row[: len(headers)]
                    rows.append(row)
                index += 1
            tables.append(MarkdownTable(section, headers, tuple(rows)))
            continue
        index += 1

    return tables


def find_table(
    tables: list[MarkdownTable],
    required_headers: tuple[str, ...],
) -> MarkdownTable | None:
    """Find the first table containing every required header."""
    for table in tables:
        if all(header in table.headers for header in required_headers):
            return table
    return None
