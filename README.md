# MarkView-Pro

<p align="center"><img src="assets/social_preview.png" alt="MarkView-Pro banner" width="100%" /></p>

[![CI](https://github.com/m-zeeshanbaitussalam/MarkView-Pro/actions/workflows/ci.yml/badge.svg)](https://github.com/m-zeeshanbaitussalam/MarkView-Pro/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](app.py)
[![Offline First](https://img.shields.io/badge/Rendering-100%25%20Offline-4ade80)](assets/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**High-fidelity offline Markdown reader, live split-view editor, terminal CLI, hot-reload SSE server & standalone HTML exporter** — with bundled **KaTeX math**, **Mermaid.js SVG diagrams**, **GitHub callout alerts**, **Highlight.js code blocks**, and **6 modern themes** (`GitHub Dark`, `GitHub Light`, `Cyberpunk`, `Dracula Pro`, `Nord`, `Tokyo Night`).

<p align="center">
  <img src="screenshots/screenshot_math_diagram.png" alt="KaTeX math rendering" width="48%" />
  <img src="screenshots/screenshot_mermaid.png" alt="Mermaid diagram rendering" width="48%" />
</p>
<p align="center">
  <img src="screenshots/screenshot_alerts.png" alt="GitHub-style callout alerts" width="48%" />
  <img src="screenshots/screenshot_table.png" alt="Responsive tables and syntax highlighting" width="48%" />
</p>

---

## Modes & Capabilities
| Mode | Entry Point | Dependencies | Highlights |
|---|---|---|---|
| **Desktop GUI** | `python app.py [file.md]` *(or `run_gui.bat`)* | `pywebview` (Edge WebView2) | Reader / Split Live / Editor modes, TOC Scrollspy, `Ctrl+F` find, drag & drop, zoom |
| **Live Browser Server** | `python live_server.py file.md` | `markdown`, `pygments` | Local SSE hot-reload server updating whenever the file changes on disk |
| **Terminal CLI** | `python cli.py file.md [--toc \| --stats]` | `markdown`, `pygments` | ANSI-styled terminal Markdown renderer + Unicode LaTeX math |
| **Offline HTML Exporter** | `python cli.py file.md --export out.html` | `markdown` | Single self-contained HTML with inline KaTeX, Mermaid & Highlight.js |

## Quick Start
```bash
git clone https://github.com/m-zeeshanbaitussalam/MarkView-Pro.git
cd MarkView-Pro

# Install core CLI / server / exporter dependencies
pip install markdown pygments

# CLI, stats, live server, and offline HTML export
python cli.py sample.md --stats
python cli.py sample.md --export output.html
python live_server.py sample.md

# Optional: install pywebview for the WebView2 desktop GUI
pip install -r requirements.txt
python app.py sample.md
```

## Keyboard Shortcuts (Desktop GUI)
| Shortcut | Action |
|---|---|
| `Ctrl+O` / `Ctrl+S` | Open / Save Markdown file |
| `Ctrl+F` / `Esc` | Toggle / Close find bar (`Enter` / `Shift+Enter` next/prev) |
| `Ctrl+B` | Toggle Table of Contents sidebar |
| `Ctrl+E` / `Ctrl+P` | Export standalone HTML / Print to PDF |
| `Ctrl++` / `Ctrl+-` / `Ctrl+0` | Zoom in / out / reset |

## Running Tests
```bash
# Headless unit tests (runs in CI without GUI or pywebview)
python -m unittest discover -s tests -v

# Full 8-check desktop/GUI verification (requires tkinter on local machine)
python test_md_reader.py
```

## Architecture & Notices
- Core Python modules (`parser.py`, `html_renderer.py`, `math_formatter.py`, `toc.py`, `themes.py`, `exporter.py`, `live_server.py`, `cli.py`, `app.py`, `viewer_template.py`, `session.py`) are authored by **Muhammad Zeeshan** under the [MIT License](LICENSE).
- Bundled offline minified assets (`KaTeX`, `Mermaid`, `Highlight.js`) are attributed in [NOTICE.md](NOTICE.md).

## Author
Authored by **Muhammad Zeeshan** ([GitHub](https://github.com/m-zeeshanbaitussalam)) · [MIT License](LICENSE)
