from __future__ import annotations

import os
import shutil
import sys

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
ITALIC = "\033[3m"
UNDERLINE = "\033[4m"
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
BLUE = "\033[34m"
MAGENTA = "\033[35m"
CYAN = "\033[36m"
GRAY = "\033[90m"
WHITE = "\033[97m"

_enabled = sys.stdout.isatty() and not os.environ.get("NO_COLOR")


def set_color(enabled: bool) -> None:
    global _enabled
    _enabled = enabled


def color_enabled() -> bool:
    return _enabled


def style(code: str, text: str) -> str:
    if not _enabled:
        return text
    return f"{code}{text}{RESET}"


def term_width(default: int = 80) -> int:
    return shutil.get_terminal_size((default, 24)).columns


def hr(char: str = "─", width: int | None = None) -> str:
    w = min(width or term_width(), 100)
    return style(GRAY, char * w)


def format_size(n: int) -> str:
    value = float(n)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if value < 1024 or unit == "TB":
            if unit == "B":
                return f"{int(value)} {unit}"
            return f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} TB"
