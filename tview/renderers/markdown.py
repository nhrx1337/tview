from __future__ import annotations

import re
import textwrap

from ..ansi import BOLD, BLUE, CYAN, DIM, GRAY, GREEN, ITALIC, MAGENTA, UNDERLINE, WHITE, YELLOW, hr, style


def render_markdown(text: str, width: int) -> str:
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out: list[str] = []
    in_code = False
    code_lang = ""
    code_lines: list[str] = []
    in_table = False
    table_rows: list[list[str]] = []

    def flush_code() -> None:
        nonlocal code_lines, code_lang
        label = f" {code_lang} " if code_lang else ""
        bar = "─" * max(0, min(width, 100) - len(label) - 4)
        out.append(style(GRAY, f"┌─{label}{bar}"))
        for cl in code_lines:
            out.append(style(GRAY, "│ ") + style(GREEN, cl))
        out.append(style(GRAY, "└" + "─" * min(width - 1, 99)))
        code_lines = []
        code_lang = ""

    def flush_table() -> None:
        nonlocal table_rows
        if not table_rows:
            return
        cols = max(len(r) for r in table_rows)
        for r in table_rows:
            r.extend([""] * (cols - len(r)))
        widths = [0] * cols
        for r in table_rows:
            for i, cell in enumerate(r):
                widths[i] = max(widths[i], len(cell.strip()))
        widths = [min(w, max(8, width // max(cols, 1) - 3)) for w in widths]

        def fmt_row(r: list[str], s: str | None = None) -> str:
            parts = []
            for i, cell in enumerate(r):
                c = cell.strip()[: widths[i]].ljust(widths[i])
                parts.append(style(s, c) if s else c)
            return style(GRAY, "│ ") + style(GRAY, " │ ").join(parts) + style(GRAY, " │")

        sep = style(GRAY, "├─" + "─┼─".join("─" * w for w in widths) + "─┤")
        top = style(GRAY, "┌─" + "─┬─".join("─" * w for w in widths) + "─┐")
        bot = style(GRAY, "└─" + "─┴─".join("─" * w for w in widths) + "─┘")
        out.append(top)
        for idx, r in enumerate(table_rows):
            if all(set(c.strip()) <= set("-: ") for c in r):
                out.append(sep)
                continue
            st = BOLD + CYAN if idx == 0 else None
            out.append(fmt_row(r, st))
        out.append(bot)
        table_rows = []

    def inline(s: str) -> str:
        s = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", lambda m: style(MAGENTA, f"[img: {m.group(1) or m.group(2)}]"), s)
        s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: style(CYAN + UNDERLINE, m.group(1)) + style(GRAY, f" ({m.group(2)})"), s)
        s = re.sub(r"`([^`]+)`", lambda m: style(YELLOW, m.group(1)), s)
        s = re.sub(r"\*\*\*([^*]+)\*\*\*", lambda m: style(BOLD + ITALIC, m.group(1)), s)
        s = re.sub(r"___([^_]+)___", lambda m: style(BOLD + ITALIC, m.group(1)), s)
        s = re.sub(r"\*\*([^*]+)\*\*", lambda m: style(BOLD, m.group(1)), s)
        s = re.sub(r"__([^_]+)__", lambda m: style(BOLD, m.group(1)), s)
        s = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", lambda m: style(ITALIC, m.group(1)), s)
        s = re.sub(r"(?<!_)_([^_\n]+)_(?!_)", lambda m: style(ITALIC, m.group(1)), s)
        s = re.sub(r"~~([^~]+)~~", lambda m: style(DIM, m.group(1)), s)
        return s

    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r"^```(.*)$", line)
        if m:
            if not in_code:
                if in_table:
                    flush_table()
                    in_table = False
                in_code = True
                code_lang = m.group(1).strip()
                code_lines = []
            else:
                flush_code()
                in_code = False
            i += 1
            continue
        if in_code:
            code_lines.append(line)
            i += 1
            continue

        if "|" in line and re.match(r"^\s*\|?", line):
            cells = [c for c in line.strip().strip("|").split("|")]
            nxt = lines[i + 1] if i + 1 < len(lines) else ""
            if line.strip().startswith("|") or re.match(r"^\s*\|?[\s:-]+\|", nxt):
                if len(cells) >= 1:
                    in_table = True
                    table_rows.append(cells)
                    i += 1
                    continue
        if in_table:
            flush_table()
            in_table = False

        if not line.strip():
            out.append("")
            i += 1
            continue

        mh = re.match(r"^(#{1,6})\s+(.*)$", line)
        if mh:
            level = len(mh.group(1))
            title = mh.group(2).strip().rstrip("#").strip()
            if level == 1:
                out.append("")
                out.append(style(BOLD + WHITE, title.upper()))
                out.append(style(CYAN, "═" * min(len(title) + 2, width - 1)))
            elif level == 2:
                out.append("")
                out.append(style(BOLD + CYAN, title))
                out.append(style(GRAY, "─" * min(len(title), width - 1)))
            else:
                out.append(style(BOLD + BLUE, title))
            i += 1
            continue

        if re.match(r"^(\*{3,}|-{3,}|_{3,})\s*$", line.strip()):
            out.append(hr("─", width))
            i += 1
            continue

        mq = re.match(r"^>\s?(.*)$", line)
        if mq:
            while i < len(lines):
                mq2 = re.match(r"^>\s?(.*)$", lines[i])
                if not mq2:
                    break
                ql = mq2.group(1)
                wrapped = textwrap.wrap(ql, width=max(20, width - 4)) or [""]
                for w in wrapped:
                    out.append(style(GRAY, "┃ ") + style(ITALIC, inline(w)))
                i += 1
            continue

        ml = re.match(r"^(\s*)[-*+]\s+(.*)$", line)
        if ml:
            while i < len(lines):
                ml2 = re.match(r"^(\s*)[-*+]\s+(.*)$", lines[i])
                if not ml2:
                    break
                indent = len(ml2.group(1))
                bullet = "•" if indent == 0 else "◦"
                content = ml2.group(2)
                pad = "  " + "  " * (indent // 2)
                wrapped = textwrap.wrap(content, width=max(20, width - len(pad) - 4)) or [""]
                out.append(f"{pad}{style(CYAN, bullet)} {inline(wrapped[0])}")
                for w in wrapped[1:]:
                    out.append(f"{pad}  {inline(w)}")
                i += 1
            continue

        mo = re.match(r"^(\s*)(\d+)[.)]\s+(.*)$", line)
        if mo:
            while i < len(lines):
                mo2 = re.match(r"^(\s*)(\d+)[.)]\s+(.*)$", lines[i])
                if not mo2:
                    break
                indent = len(mo2.group(1))
                num = mo2.group(2)
                content = mo2.group(3)
                pad = "  " + "  " * (indent // 2)
                wrapped = textwrap.wrap(content, width=max(20, width - len(pad) - 6)) or [""]
                out.append(f"{pad}{style(CYAN, num + '.')} {inline(wrapped[0])}")
                for w in wrapped[1:]:
                    out.append(f"{pad}   {inline(w)}")
                i += 1
            continue

        para_lines = [line]
        i += 1
        while i < len(lines):
            nxt = lines[i]
            if (not nxt.strip() or re.match(r"^#{1,6}\s+", nxt) or re.match(r"^```", nxt)
                or re.match(r"^>\s?", nxt) or re.match(r"^(\s*)[-*+]\s+", nxt)
                or re.match(r"^(\s*)\d+[.)]\s+", nxt)
                or re.match(r"^(\*{3,}|-{3,}|_{3,})\s*$", nxt.strip())
                or (nxt.strip().startswith("|") and "|" in nxt)):
                break
            para_lines.append(nxt)
            i += 1
        para = " ".join(pl.strip() for pl in para_lines)
        wrapped = textwrap.wrap(para, width=max(20, width - 2)) or [""]
        for w in wrapped:
            out.append(" " + inline(w))

    if in_code:
        flush_code()
    if in_table:
        flush_table()
    return "\n".join(out)
