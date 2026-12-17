from __future__ import annotations

import re
import shutil
import subprocess
import textwrap
from pathlib import Path

from ..ansi import BOLD, CYAN, GRAY, WHITE, YELLOW, format_size, hr, style


def render_pdf(path: Path, width: int) -> str:
    text, meta = _extract_pdf_text(path)
    out = []
    title = meta.get("title") or path.name
    out.append(style(BOLD + WHITE, f"PDF: {title}"))

    details = []
    if meta.get("author"):
        details.append(f"Author: {meta['author']}")
    if meta.get("pages"):
        details.append(f"Pages: {meta['pages']}")
    if meta.get("subject"):
        details.append(f"Subject: {meta['subject']}")
    if details:
        out.append(style(GRAY, " | ".join(details)))
    out.append(hr("═", width))

    if not text.strip():
        out.append(style(YELLOW, "No extractable text found in this PDF."))
        out.append(
            style(
                GRAY,
                "Tip: install 'pypdf' (pip install tview[pdf]) or poppler-utils (pdftotext) for better extraction.",
            )
        )
        try:
            out.append(style(GRAY, f"File size: {format_size(path.stat().st_size)}"))
        except Exception:
            pass
        return "\n".join(out)

    for line in text.split("\n"):
        m = re.match(r"^<<<PAGE (\d+)>>>$", line.strip())
        if m:
            label = f" Page {m.group(1)} "
            pad = max(0, min(width, 100) - len(label) - 2)
            left = pad // 2
            right = pad - left
            out.append("")
            out.append(style(CYAN, "─" * left + label + "─" * right))
            continue
        if not line.strip():
            out.append("")
            continue
        wrapped = textwrap.wrap(
            line,
            width=max(20, width - 2),
            replace_whitespace=False,
            drop_whitespace=False,
        ) or [""]
        for w in wrapped:
            out.append(w.rstrip())
    return "\n".join(out)


def _extract_pdf_text(path: Path) -> tuple[str, dict]:
    meta: dict[str, str | int] = {}

    # pypdf
    try:
        from pypdf import PdfReader  # type: ignore

        reader = PdfReader(str(path))
        meta["pages"] = len(reader.pages)
        info = reader.metadata or {}
        for k in ("title", "author", "subject", "creator"):
            v = getattr(info, k, None) or (
                info.get("/" + k.capitalize()) if isinstance(info, dict) else None
            )
            if v:
                meta[k] = str(v).strip()
        parts = [(i, (page.extract_text() or "")) for i, page in enumerate(reader.pages, 1)]
        return _format_pdf_pages(parts), meta
    except Exception:
        pass

    # pdfplumber
    try:
        import pdfplumber  # type: ignore

        parts = []
        with pdfplumber.open(str(path)) as pdf:
            meta["pages"] = len(pdf.pages)
            for i, page in enumerate(pdf.pages, 1):
                parts.append((i, page.extract_text() or ""))
        return _format_pdf_pages(parts), meta
    except Exception:
        pass

    # pdftotext (poppler)
    pdftotext = shutil.which("pdftotext")
    if pdftotext:
        try:
            r = subprocess.run(
                [pdftotext, "-layout", str(path), "-"],
                capture_output=True,
                text=True,
                timeout=30,
            )
            if r.returncode == 0 and r.stdout.strip():
                pdfinfo = shutil.which("pdfinfo")
                if pdfinfo:
                    ri = subprocess.run(
                        [pdfinfo, str(path)], capture_output=True, text=True, timeout=10
                    )
                    for line in ri.stdout.splitlines():
                        if line.lower().startswith("pages:"):
                            meta["pages"] = line.split(":", 1)[1].strip()
                pages = r.stdout.split("\f")
                parts = [(i + 1, p) for i, p in enumerate(pages) if p.strip()] or [
                    (1, r.stdout)
                ]
                return _format_pdf_pages(parts), meta
        except Exception:
            pass

    # mutool
    mutool = shutil.which("mutool")
    if mutool:
        try:
            r = subprocess.run(
                [mutool, "draw", "-F", "text", "-o", "-", str(path)],
                capture_output=True,
                text=True,
                timeout=30,
            )
            if r.returncode == 0 and r.stdout.strip():
                return r.stdout, meta
        except Exception:
            pass

    return "", meta


def _format_pdf_pages(parts: list[tuple[int, str]]) -> str:
    out = []
    for num, text in parts:
        if len(parts) > 1:
            out.append(f"\n<<<PAGE {num}>>>\n")
        cleaned = re.sub(r"\n{3,}", "\n\n", text.replace("\r\n", "\n").replace("\r", "\n"))
        out.append(cleaned.strip("\n"))
    return "\n".join(out).strip() + "\n"
