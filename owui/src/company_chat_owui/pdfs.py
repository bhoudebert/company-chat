"""Render the knowledge Markdown sources into PDFs (a small Markdown subset is enough)."""

from __future__ import annotations

import html
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    ListFlowable,
    ListItem,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

_STYLES = getSampleStyleSheet()


def inline(text: str) -> str:
    """Markdown inline (**bold**, *italic*, `code`) to ReportLab's mini-HTML."""
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\*(.+?)\*", r"<i>\1</i>", text)
    return re.sub(r"`(.+?)`", r'<font face="Courier">\1</font>', text)


def _table(rows: list[str]):
    cells = [
        [Paragraph(inline(c.strip()), _STYLES["BodyText"]) for c in r.strip().strip("|").split("|")]
        for r in rows
        if not re.fullmatch(r"\|?[\s:|-]+\|?", r.strip())
    ]
    table = Table(cells, repeatRows=1, hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEF4")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#9AA5B1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    return table


def markdown_to_flowables(markdown: str) -> list:
    flow: list = []
    lines = markdown.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        if line.startswith("# "):
            flow.append(Paragraph(inline(line[2:]), _STYLES["Title"]))
        elif line.startswith("## "):
            flow.append(Paragraph(inline(line[3:]), _STYLES["Heading2"]))
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i])
                i += 1
            flow += [_table(rows), Spacer(1, 6)]
            continue
        elif re.match(r"^(- |\d+\. )", line):
            ordered = bool(re.match(r"^\d+\. ", line))
            items = []
            while i < len(lines) and re.match(r"^(- |\d+\. )", lines[i]):
                text = re.sub(r"^(- |\d+\. )", "", lines[i])
                items.append(ListItem(Paragraph(inline(text), _STYLES["BodyText"])))
                i += 1
            flow.append(ListFlowable(items, bulletType="1" if ordered else "bullet"))
            continue
        else:
            para = [line]
            while (
                i + 1 < len(lines)
                and lines[i + 1].strip()
                and not re.match(r"^(#|\||- |\d+\. )", lines[i + 1])
            ):
                i += 1
                para.append(lines[i].rstrip())
            flow.append(Paragraph(inline(" ".join(para)), _STYLES["BodyText"]))
        i += 1
    return flow


def render(source: Path, target: Path) -> None:
    title = source.read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip()
    doc = SimpleDocTemplate(
        str(target),
        pagesize=A4,
        title=title,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )
    doc.build(markdown_to_flowables(source.read_text(encoding="utf-8")))


def render_tree(root: Path) -> list[Path]:
    """Render every knowledge/<collection>/*.md next to itself as a PDF; return the PDFs written."""
    written = []
    for source in sorted(root.glob("*/*.md")):
        target = source.with_suffix(".pdf")
        render(source, target)
        written.append(target)
    return written
