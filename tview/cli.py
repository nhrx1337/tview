from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

from . import __version__
from .ansi import BOLD, CYAN, GRAY, RED, WHITE, format_size, hr, set_color, style, term_width
from .detect import detect_kind
from .renderers import render_binary, render_csv, render_json, render_markdown, render_pdf, render_text


def read_text_file(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="latin-1", errors="replace")


def render_file(path: Path, force: str | None = None, width: int | None = None) -> str:
    width = width or term_width()
    kind = force or detect_kind(path)
    header = style(BOLD + WHITE, path.name) + style(GRAY, f"  ({path.resolve()})")
    try:
        size = format_size(path.stat().st_size)
    except Exception:
        size = ""
    meta = style(GRAY, f"Type: {kind}" + (f" | Size: {size}" if size else ""))

    if kind == "binary":
        body = render_binary(path)
    elif kind == "pdf":
        body = render_pdf(path, width)
    elif kind == "markdown":
        body = render_markdown(read_text_file(path), width)
    elif kind == "json":
        body = render_json(read_text_file(path), width)
    elif kind == "csv":
        delim = "\t" if path.suffix.lower() == ".tsv" else ","
        body = render_csv(read_text_file(path), width, delimiter=delim)
    else:
        body = render_text(read_text_file(path), width)

    return "\n".join([header, meta, hr("═", width), body])


def _render_directory(path: Path) -> str:
    entries = sorted(path.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower()))
    lines = [style(BOLD + WHITE, f"Directory: {path.resolve()}"), hr("═")]
    for e in entries[:500]:
        kind = "dir" if e.is_dir() else detect_kind(e)
        suffix = "/" if e.is_dir() else ""
        size = ""
        if e.is_file():
            try:
                size = format_size(e.stat().st_size)
            except Exception:
                pass
        kind_fmt = f"{kind:<8}"
        line = f"{style(CYAN, kind_fmt)} {e.name}{suffix}"
        if size:
            line += style(GRAY, f"  ({size})")
        lines.append(line)
    if len(entries) > 500:
        lines.append(style(GRAY, f"... ({len(entries) - 500} more)"))
    return "\n".join(lines)


def page_output(text: str, use_pager: bool) -> None:
    if use_pager and sys.stdout.isatty():
        pager = os.environ.get("PAGER", "less")
        cmd = [pager, "-R", "-F", "-X"] if "less" in os.path.basename(pager) else [pager]
        try:
            p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
            assert p.stdin is not None
            try:
                p.stdin.write(text.encode("utf-8", errors="replace"))
            except BrokenPipeError:
                pass
            finally:
                try:
                    p.stdin.close()
                except Exception:
                    pass
            p.wait()
            return
        except Exception:
            pass
    try:
        sys.stdout.write(text + ("\n" if not text.endswith("\n") else ""))
    except BrokenPipeError:
        pass


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="tview",
        description="Terminal viewer for Markdown, PDF, JSON, CSV, and text files.",
    )
    p.add_argument("files", nargs="+", help="File(s) or directory to view")
    p.add_argument(
        "-t",
        "--type",
        choices=["markdown", "pdf", "json", "csv", "text", "binary"],
        help="Force file type",
    )
    p.add_argument("-w", "--width", type=int, default=None, help="Render width (default: terminal width)")
    p.add_argument("--no-pager", action="store_true", help="Print to stdout without pager")
    p.add_argument("--no-color", action="store_true", help="Disable ANSI colors")
    p.add_argument("--list", action="store_true", help="Only show detected type and size")
    p.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.no_color:
        set_color(False)

    outputs: list[str] = []
    exit_code = 0
    for name in args.files:
        path = Path(name)
        if not path.exists():
            print(style(RED, f"Error: not found: {name}"), file=sys.stderr)
            exit_code = 1
            continue
        if args.list:
            kind = "dir" if path.is_dir() else (args.type or detect_kind(path))
            try:
                size = "-" if path.is_dir() else format_size(path.stat().st_size)
            except Exception:
                size = "?"
            outputs.append(f"{path}\t{kind}\t{size}")
            continue
        if path.is_dir():
            outputs.append(_render_directory(path))
            continue
        try:
            outputs.append(render_file(path, force=args.type, width=args.width))
        except Exception as e:
            print(style(RED, f"Error rendering {name}: {e}"), file=sys.stderr)
            exit_code = 1

    if outputs:
        if args.list:
            sys.stdout.write("\n".join(outputs) + "\n")
        else:
            final = ("\n\n" + hr("─") + "\n\n").join(outputs) if len(outputs) > 1 else outputs[0]
            page_output(final, use_pager=not args.no_pager)
    return exit_code
