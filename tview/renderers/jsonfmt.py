from __future__ import annotations

import json
import re

from ..ansi import CYAN, GRAY, GREEN, YELLOW, style
from .text import render_text


def render_json(text: str, width: int) -> str:
    try:
        obj = json.loads(text)
        formatted = json.dumps(obj, ensure_ascii=False, indent=2)
    except Exception:
        return render_text(text, width)
    return _highlight(formatted)


def _highlight(text: str) -> str:
    out = []
    for line in text.split("\n"):
        m = re.match(r'^(\s*)"([^"]+)"(\s*:\s*)(.*)$', line)
        if m:
            indent, key, colon, rest = m.groups()
            out.append(
                indent + style(CYAN, f'"{key}"') + style(GRAY, colon) + _value(rest)
            )
        else:
            out.append(_value(line))
    return "\n".join(out)


def _value(s: str) -> str:
    m = re.match(r'^(\s*)(".*")(\s*,?\s*)$', s)
    if m:
        return m.group(1) + style(GREEN, m.group(2)) + m.group(3)
    m = re.match(
        r'^(\s*)(-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?|true|false|null)(\s*,?\s*)$',
        s,
    )
    if m:
        return m.group(1) + style(YELLOW, m.group(2)) + m.group(3)
    return re.sub(r"[\[\]{}]", lambda mm: style(GRAY, mm.group(0)), s)
