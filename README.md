# tview

## Overview
- `tview` is a lightweight terminal viewer for Markdown, PDF, JSON, CSV, and plain text files.
- It renders files directly in the terminal with ANSI formatting, tables, code blocks, and a pager-friendly output.

## Features
- Markdown rendering (headings, lists, quotes, links, inline code, fenced code blocks, tables).
- PDF text extraction with page markers (uses `pypdf`/`pdfplumber`/`pdftotext`/`mutool` when available).
- JSON pretty-printing with syntax highlighting.
- CSV/TSV table rendering.
- Plain text and binary hex preview.
- Directory listing mode.
- `--no-pager`, `--no-color`, `--type`, and `--list` flags.

## Installation
1. Clone the repository:
```bash
git clone https://github.com/nhrx1337/tview.git
cd tview/
```
2. Install:
```bash
python3 -m pip install .
```
For better PDF extraction support:
```bash
python3 -m pip install ".[pdf]"
```

## Usage
```bash
tview README.md
tview report.pdf notes.md data.csv
tview --no-pager --no-color file.json
tview -t markdown README.txt
tview --list *.pdf
```

Run without installing:
```bash
python3 -m tview README.md
```

## Options
| Flag | Description |
| --- | --- |
| `-t, --type` | Force file type (`markdown`, `pdf`, `json`, `csv`, `text`, `binary`) |
| `-w, --width` | Set render width (default: terminal width) |
| `--no-pager` | Print to stdout without a pager |
| `--no-color` | Disable ANSI colors |
| `--list` | Show detected type and size only |
| `-V, --version` | Show version |

## Project Structure
```text
tview/
├── tview/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py            # argument parsing, file dispatch, pager
│   ├── ansi.py           # terminal styling helpers
│   ├── detect.py         # file type detection
│   └── renderers/
│       ├── markdown.py   # Markdown renderer
│       ├── pdf.py        # PDF text extraction/rendering
│       ├── jsonfmt.py    # JSON formatter
│       ├── csvfmt.py     # CSV/TSV table renderer
│       ├── text.py       # plain text renderer
│       └── binary.py     # binary hex preview
├── pyproject.toml
├── README.md
└── LICENSE
```

## Notes
- PDF rendering depends on extractable text. For scanned/image PDFs, use a PDF with an OCR/text layer or install an extractor (`pypdf` or `pdftotext`).
- No runtime dependencies are required for Markdown/JSON/CSV/text viewing.
