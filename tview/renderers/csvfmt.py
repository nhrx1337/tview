from __future__ import annotations

import csv
import io

from ..ansi import BOLD, CYAN, GRAY, style
from .text import render_text


def render_csv(text: str, width: int, delimiter: str = ",") -> str:
    try:
        rows = list(csv.reader(io.StringIO(text), delimiter=delimiter))
    except Exception:
        return render_text(text, width)
    if not rows:
        return style(GRAY, "(empty csv)")

    cols = max(len(r) for r in rows)
    for r in rows:
        r.extend([""] * (cols - len(r)))

    widths = [0] * cols
    for r in rows[:2000]:
        for i, cell in enumerate(r):
            widths[i] = max(widths[i], min(len(cell.strip()), 60))

    budget = max(40, width - (cols * 3) - 2)
    total = sum(widths) or 1
    if total > budget:
        widths = [max(4, int(w * budget / total)) for w in widths]

    def fmt(r: list[str], s: str | None = None) -> str:
        parts = []
        for i, cell in enumerate(r):
            c = cell.strip().replace("\n", " ")
            if len(c) > widths[i]:
                c = c[: max(1, widths[i] - 1)] + "…"
            c = c.ljust(widths[i])
            parts.append(style(s, c) if s else c)
        return style(GRAY, "│ ") + style(GRAY, " │ ").join(parts) + style(GRAY, " │")

    top = style(GRAY, "┌─" + "─┬─".join("─" * w for w in widths) + "─┐")
    sep = style(GRAY, "├─" + "─┼─".join("─" * w for w in widths) + "─┤")
    bot = style(GRAY, "└─" + "─┴─".join("─" * w for w in widths) + "─┘")

    out = [top]
    for idx, r in enumerate(rows[:500]):
        out.append(fmt(r, BOLD + CYAN if idx == 0 else None))
        if idx == 0:
            out.append(sep)
    if len(rows) > 500:
        out.append(style(GRAY, f"│ ... ({len(rows) - 500} more rows)"))
    out.append(bot)
    return "\n".join(out)
