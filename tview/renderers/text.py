from __future__ import annotations


def render_text(text: str, width: int) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")
