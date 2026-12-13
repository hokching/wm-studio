"""Render the repository's Markdown closely enough to read in the browser."""

from __future__ import annotations

import html
import re


def render_markdown(text: str) -> str:
    lines = text.replace("\r\n", "\n").split("\n")
    blocks: list[str] = []
    index = 0
    while index < len(lines):
        line = lines[index]
        if not line.strip():
            index += 1
            continue
        if line.startswith("```"):
            index, block = _fence(lines, index)
            blocks.append(block)
            continue
        if _is_table_start(lines, index):
            index, block = _table(lines, index)
            blocks.append(block)
            continue
        if line.startswith("#"):
            blocks.append(_heading(line))
            index += 1
            continue
        if re.fullmatch(r"-{3,}", line.strip()):
            blocks.append("<hr>")
            index += 1
            continue
        if line.startswith(("- ", "* ")):
            index, block = _list(lines, index, ordered=False)
            blocks.append(block)
            continue
        if re.match(r"\d+\. ", line):
            index, block = _list(lines, index, ordered=True)
            blocks.append(block)
            continue
        paragraph: list[str] = [line.strip()]
        index += 1
        while index < len(lines) and lines[index].strip() and not _starts_block(lines, index):
            paragraph.append(lines[index].strip())
            index += 1
        blocks.append(f"<p>{inline(' '.join(paragraph))}</p>")
    return "\n".join(blocks)


def inline(text: str) -> str:
    escaped = html.escape(text, quote=True)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(
        r"\[([^\]]+)\]\((https?://[^\s)]+)\)",
        r'<a href="\2" rel="noopener noreferrer">\1</a>',
        escaped,
    )
    return escaped


def _starts_block(lines: list[str], index: int) -> bool:
    line = lines[index]
    if line.startswith(("#", "```", "- ", "* ")) or re.match(r"\d+\. ", line):
        return True
    if re.fullmatch(r"-{3,}", line.strip() or "x"):
        return True
    return _is_table_start(lines, index)


def _is_table_start(lines: list[str], index: int) -> bool:
    if index + 1 >= len(lines):
        return False
    return lines[index].lstrip().startswith("|") and re.match(r"^\s*\|?\s*:?-{3,}", lines[index + 1])


def _heading(line: str) -> str:
    marks = len(line) - len(line.lstrip("#"))
    level = min(max(marks, 1), 4)
    return f"<h{level}>{inline(line[marks:].strip())}</h{level}>"


def _fence(lines: list[str], index: int) -> tuple[int, str]:
    index += 1
    body: list[str] = []
    while index < len(lines) and not lines[index].startswith("```"):
        body.append(lines[index])
        index += 1
    if index < len(lines):
        index += 1
    return index, "<pre><code>" + html.escape("\n".join(body)) + "</code></pre>"


def _list(lines: list[str], index: int, *, ordered: bool) -> tuple[int, str]:
    items: list[str] = []
    while index < len(lines):
        line = lines[index]
        if ordered and re.match(r"\d+\. ", line):
            items.append(re.sub(r"^\d+\. ", "", line).strip())
        elif not ordered and line.startswith(("- ", "* ")):
            items.append(line[2:].strip())
        elif not line.strip():
            break
        else:
            break
        index += 1
    tag = "ol" if ordered else "ul"
    inner = "".join(f"<li>{inline(item)}</li>" for item in items)
    return index, f"<{tag}>{inner}</{tag}>"


def _table(lines: list[str], index: int) -> tuple[int, str]:
    rows: list[str] = []
    while index < len(lines) and lines[index].lstrip().startswith("|"):
        rows.append(lines[index])
        index += 1
    parsed = [_split_row(row) for row in rows]
    head = parsed[0]
    body = parsed[2:] if len(parsed) > 2 else []
    html_head = "".join(f"<th>{inline(cell)}</th>" for cell in head)
    html_body = "".join("<tr>" + "".join(f"<td>{inline(cell)}</td>" for cell in row) + "</tr>" for row in body)
    return index, f"<div class=\"table-wrap\"><table><thead><tr>{html_head}</tr></thead><tbody>{html_body}</tbody></table></div>"


def _split_row(row: str) -> list[str]:
    stripped = row.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [cell.strip() for cell in stripped.split("|")]
