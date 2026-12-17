from __future__ import annotations

from pathlib import Path

TEXT_EXTS = {
    ".txt", ".log", ".ini", ".cfg", ".conf", ".env", ".yaml", ".yml", ".toml",
    ".xml", ".html", ".htm", ".css", ".js", ".ts", ".tsx", ".jsx", ".py", ".sh",
    ".bash", ".zsh", ".c", ".h", ".cpp", ".hpp", ".go", ".rs", ".java", ".kt",
    ".rb", ".php", ".sql", ".lua", ".vim", ".diff", ".patch", ".dockerfile",
    ".gitignore", ".gitattributes", ".makefile", ".mk",
}

SPECIAL_NAMES = {"dockerfile", "makefile"}


def detect_kind(path: Path) -> str:
    name = path.name.lower()
    ext = path.suffix.lower()
    if name in SPECIAL_NAMES or name.startswith(".env"):
        return "text"
    if ext in (".md", ".markdown"):
        return "markdown"
    if ext == ".pdf":
        return "pdf"
    if ext == ".json":
        return "json"
    if ext in (".csv", ".tsv"):
        return "csv"
    try:
        with path.open("rb") as f:
            chunk = f.read(4096)
    except Exception:
        return "text"
    return "binary" if b"\x00" in chunk else "text"
