from __future__ import annotations

from pathlib import Path

from ..ansi import CYAN, GRAY, RED, WHITE, YELLOW, format_size, style


def render_binary(path: Path) -> str:
    size = path.stat().st_size
    out = [
        style(YELLOW, f"Binary file: {path.name}"),
        style(GRAY, f"Size: {format_size(size)}"),
        "",
        style(GRAY, "Hex preview (first 256 bytes):"),
    ]
    try:
        data = path.read_bytes()[:256]
        for off in range(0, len(data), 16):
            chunk = data[off : off + 16]
            hexpart = " ".join(f"{b:02x}" for b in chunk)
            asc = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
            out.append(
                style(GRAY, f"{off:08x}  ")
                + style(WHITE, f"{hexpart:<47}")
                + "  "
                + style(CYAN, asc)
            )
    except Exception as e:
        out.append(style(RED, f"Could not read: {e}"))
    return "\n".join(out)
