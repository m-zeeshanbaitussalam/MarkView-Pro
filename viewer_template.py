"""
MarkView Pro Ultra - Universal HTML/CSS/JS UI Template
Houses the complete client-side application interface for Desktop Webview,
Standalone Exported HTML, and Local Live Server.
"""
import os
import json
import base64
import html
from typing import Dict, Any, Optional

def load_local_asset_or_cdn(local_rel_path: str, cdn_url: str) -> str:
    """Reads local asset if present, otherwise returns CDN URL."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    full_path = os.path.join(base_dir, local_rel_path)
    if os.path.exists(full_path):
        try:
            with open(full_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception:
            pass
    return ""

def get_viewer_html(
    initial_md: str,
    rendered_data: Dict[str, Any],
    file_path: Optional[str] = None,
    is_standalone_export: bool = False,
    theme: str = "github_dark",
    view_mode: str = "reader",
) -> str:
    """Generates the complete HTML application string."""

    doc_title = rendered_data.get("title", "MarkView Pro Ultra")
    body_html = rendered_data.get("html", "")
    toc_list = rendered_data.get("toc", [])
    stats = rendered_data.get("stats", {})
    escaped_raw_md = json.dumps(initial_md)
    escaped_toc = json.dumps(toc_list)
    escaped_stats = json.dumps(stats)
    display_filename = os.path.basename(file_path) if file_path else "sample.md"
    full_file_path = file_path or "sample.md"

    # Load local assets for 100% offline capability
    katex_css = load_local_asset_or_cdn("assets/katex.min.css", "")
    katex_js = load_local_asset_or_cdn("assets/katex.min.js", "")
    mermaid_js = load_local_asset_or_cdn("assets/mermaid.min.js", "")
    highlight_js = load_local_asset_or_cdn("assets/highlight.min.js", "")
    highlight_css = load_local_asset_or_cdn("assets/highlight.min.css", "")

    # Scripts injection block
    asset_headers = ""
    if katex_css:
        asset_headers += f"<style>\n{katex_css}\n</style>\n"
    else:
        asset_headers += '<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.css">\n'

    if highlight_css:
        asset_headers += f"<style>\n{highlight_css}\n</style>\n"
    else:
        asset_headers += '<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/github-dark.min.css">\n'

    asset_scripts = ""
    if katex_js:
        asset_scripts += f"<script>\n{katex_js}\n</script>\n"
    else:
        asset_scripts += '<script src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.js"></script>\n'

    if highlight_js:
        asset_scripts += f"<script>\n{highlight_js}\n</script>\n"
    else:
        asset_scripts += '<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>\n'

    if mermaid_js:
        asset_scripts += f"<script>\n{mermaid_js}\n</script>\n"
    else:
        asset_scripts += '<script src="https://cdn.jsdelivr.net/npm/mermaid@10.9.0/dist/mermaid.min.js"></script>\n'

    html_content = f"""<!DOCTYPE html>
<html lang="en" data-theme="{theme}" data-view="{view_mode}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{doc_title} - MarkView Pro</title>
    {asset_headers}
    <style>
        /* -------------------------------------------------------------
           MARKVIEW PRO ULTRA - MODERN DESIGN SYSTEM & THEMES
        ------------------------------------------------------------- */
        :root {{
            --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", "Inter", Roboto, Helvetica, Arial, sans-serif;
            --font-mono: ui-monospace, "JetBrains Mono", "Fira Code", SFMono-Regular, Menlo, Monaco, Consolas, monospace;
            --font-math: "Cambria Math", "KaTeX_Main", "Times New Roman", serif;
            --radius-sm: 4px;
            --radius-md: 8px;
            --radius-lg: 12px;
            --radius-xl: 16px;
            --transition-speed: 0.2s;
            --zoom-level: 1;
        }}

        /* THEME: GitHub Dark (Default) */
        html[data-theme="github_dark"] {{
            --bg-canvas: #0d1117;
            --bg-panel: #161b22;
            --bg-card: #21262d;
            --bg-hover: #30363d;
            --text-primary: #e6edf3;
            --text-secondary: #8b949e;
            --text-muted: #6e7681;
            --accent: #58a6ff;
            --accent-rgb: 88, 166, 255;
            --accent-hover: #79c0ff;
            --border: #30363d;
            --border-subtle: #21262d;
            --code-bg: #161b22;
            --code-border: #30363d;
            --table-header: #161b22;
            --table-stripe: #161b2240;
            --shadow-sm: 0 1px 3px rgba(0,0,0,0.4);
            --shadow-md: 0 4px 12px rgba(0,0,0,0.5);
            --alert-note-bg: rgba(56, 139, 253, 0.12);
            --alert-note-border: #1f6feb;
            --alert-tip-bg: rgba(63, 185, 80, 0.12);
            --alert-tip-border: #238636;
            --alert-important-bg: rgba(163, 113, 247, 0.12);
            --alert-important-border: #8957e5;
            --alert-warning-bg: rgba(210, 153, 34, 0.12);
            --alert-warning-border: #d29922;
            --alert-caution-bg: rgba(248, 81, 73, 0.12);
            --alert-caution-border: #f85149;
        }}

        /* THEME: GitHub Light */
        html[data-theme="github_light"] {{
            --bg-canvas: #ffffff;
            --bg-panel: #f6f8fa;
            --bg-card: #ffffff;
            --bg-hover: #eaeef2;
            --text-primary: #1f2328;
            --text-secondary: #656d76;
            --text-muted: #8c959f;
            --accent: #0969da;
            --accent-rgb: 9, 105, 218;
            --accent-hover: #0856b3;
            --border: #d0d7de;
            --border-subtle: #eaeef2;
            --code-bg: #f6f8fa;
            --code-border: #d0d7de;
            --table-header: #f6f8fa;
            --table-stripe: #f6f8fa60;
            --shadow-sm: 0 1px 3px rgba(0,0,0,0.08);
            --shadow-md: 0 4px 12px rgba(0,0,0,0.12);
            --alert-note-bg: rgba(9, 105, 218, 0.08);
            --alert-note-border: #0969da;
            --alert-tip-bg: rgba(26, 127, 55, 0.08);
            --alert-tip-border: #1a7f37;
            --alert-important-bg: rgba(130, 80, 223, 0.08);
            --alert-important-border: #8250df;
            --alert-warning-bg: rgba(154, 103, 0, 0.08);
            --alert-warning-border: #9a6700;
            --alert-caution-bg: rgba(207, 34, 46, 0.08);
            --alert-caution-border: #cf222e;
        }}

        /* THEME: Cyberpunk 2077 Neon */
        html[data-theme="cyberpunk"] {{
            --bg-canvas: #090a10;
            --bg-panel: #12131f;
            --bg-card: #191b2c;
            --bg-hover: #23263e;
            --text-primary: #00f0ff;
            --text-secondary: #ff0055;
            --text-muted: #ffe600;
            --accent: #00f0ff;
            --accent-rgb: 0, 240, 255;
            --accent-hover: #3df3ff;
            --border: #ff005580;
            --border-subtle: #292d47;
            --code-bg: #12131f;
            --code-border: #00f0ff50;
            --table-header: #191b2c;
            --table-stripe: #ff005515;
            --shadow-sm: 0 0 10px rgba(0,240,255,0.2);
            --shadow-md: 0 0 20px rgba(255,0,85,0.3);
            --alert-note-bg: rgba(0, 240, 255, 0.15);
            --alert-note-border: #00f0ff;
            --alert-tip-bg: rgba(0, 255, 128, 0.15);
            --alert-tip-border: #00ff80;
            --alert-important-bg: rgba(255, 0, 212, 0.15);
            --alert-important-border: #ff00d4;
            --alert-warning-bg: rgba(255, 230, 0, 0.15);
            --alert-warning-border: #ffe600;
            --alert-caution-bg: rgba(255, 0, 85, 0.2);
            --alert-caution-border: #ff0055;
        }}

        /* THEME: Dracula Pro */
        html[data-theme="dracula"] {{
            --bg-canvas: #282a36;
            --bg-panel: #21222c;
            --bg-card: #343746;
            --bg-hover: #44475a;
            --text-primary: #f8f8f2;
            --text-secondary: #bd93f9;
            --text-muted: #6272a4;
            --accent: #bd93f9;
            --accent-rgb: 189, 147, 249;
            --accent-hover: #ff79c6;
            --border: #44475a;
            --border-subtle: #343746;
            --code-bg: #1e1f29;
            --code-border: #6272a4;
            --table-header: #343746;
            --table-stripe: #44475a30;
            --shadow-sm: 0 2px 6px rgba(0,0,0,0.3);
            --shadow-md: 0 6px 16px rgba(0,0,0,0.4);
            --alert-note-bg: rgba(139, 233, 253, 0.15);
            --alert-note-border: #8be9fd;
            --alert-tip-bg: rgba(80, 250, 123, 0.15);
            --alert-tip-border: #50fa7b;
            --alert-important-bg: rgba(189, 147, 249, 0.15);
            --alert-important-border: #bd93f9;
            --alert-warning-bg: rgba(241, 250, 140, 0.15);
            --alert-warning-border: #f1fa8c;
            --alert-caution-bg: rgba(255, 85, 85, 0.15);
            --alert-caution-border: #ff5555;
        }}

        /* THEME: Nord Aurora */
        html[data-theme="nord"] {{
            --bg-canvas: #2e3440;
            --bg-panel: #242933;
            --bg-card: #3b4252;
            --bg-hover: #434c5e;
            --text-primary: #eceff4;
            --text-secondary: #88c0d0;
            --text-muted: #d8dee9;
            --accent: #88c0d0;
            --accent-rgb: 136, 192, 208;
            --accent-hover: #81a1c1;
            --border: #4c566a;
            --border-subtle: #3b4252;
            --code-bg: #242933;
            --code-border: #434c5e;
            --table-header: #3b4252;
            --table-stripe: #434c5e25;
            --shadow-sm: 0 2px 6px rgba(0,0,0,0.3);
            --shadow-md: 0 6px 16px rgba(0,0,0,0.4);
            --alert-note-bg: rgba(129, 161, 193, 0.15);
            --alert-note-border: #81a1c1;
            --alert-tip-bg: rgba(163, 190, 140, 0.15);
            --alert-tip-border: #a3be8c;
            --alert-important-bg: rgba(180, 142, 173, 0.15);
            --alert-important-border: #b48ead;
            --alert-warning-bg: rgba(235, 203, 139, 0.15);
            --alert-warning-border: #ebcb8b;
            --alert-caution-bg: rgba(191, 97, 106, 0.15);
            --alert-caution-border: #bf616a;
        }}

        /* THEME: Tokyo Night */
        html[data-theme="tokyo_night"] {{
            --bg-canvas: #1a1b26;
            --bg-panel: #16161e;
            --bg-card: #24283b;
            --bg-hover: #2f3549;
            --text-primary: #c0caf5;
            --text-secondary: #7aa2f7;
            --text-muted: #565f89;
            --accent: #7aa2f7;
            --accent-rgb: 122, 162, 247;
            --accent-hover: #bb9af7;
            --border: #292e42;
            --border-subtle: #1f2335;
            --code-bg: #16161e;
            --code-border: #292e42;
            --table-header: #24283b;
            --table-stripe: #24283b50;
            --shadow-sm: 0 2px 6px rgba(0,0,0,0.3);
            --shadow-md: 0 6px 16px rgba(0,0,0,0.4);
            --alert-note-bg: rgba(122, 162, 247, 0.15);
            --alert-note-border: #7aa2f7;
            --alert-tip-bg: rgba(158, 206, 106, 0.15);
            --alert-tip-border: #9ece6a;
            --alert-important-bg: rgba(187, 154, 247, 0.15);
            --alert-important-border: #bb9af7;
            --alert-warning-bg: rgba(224, 175, 104, 0.15);
            --alert-warning-border: #e0af68;
            --alert-caution-bg: rgba(247, 118, 142, 0.15);
            --alert-caution-border: #f7768e;
        }}

        /* GLOBAL RESET & BASE */
        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }}

        body {{
            font-family: var(--font-sans);
            background-color: var(--bg-canvas);
            color: var(--text-primary);
            height: 100vh;
            width: 100vw;
            overflow: hidden;
            display: flex;
            flex-direction: column;
            line-height: 1.6;
            -webkit-font-smoothing: antialiased;
        }}

        /* -------------------------------------------------------------
           HEADER & TOOLBAR
        ------------------------------------------------------------- */
        .app-header {{
            height: 52px;
            background-color: var(--bg-panel);
            border-bottom: 1px solid var(--border);
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0 16px;
            z-index: 100;
            user-select: none;
            flex-shrink: 0;
        }}

        .header-left {{
            display: flex;
            align-items: center;
            gap: 12px;
        }}

        .app-brand {{
            display: flex;
            align-items: center;
            gap: 8px;
            font-weight: 700;
            font-size: 15px;
            letter-spacing: -0.2px;
            color: var(--text-primary);
        }}

        .brand-badge {{
            background: linear-gradient(135deg, var(--accent), #9b51e0);
            color: #ffffff;
            font-size: 10px;
            font-weight: 800;
            padding: 2px 6px;
            border-radius: 4px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}

        .file-status-badge {{
            display: flex;
            align-items: center;
            gap: 6px;
            background-color: var(--bg-card);
            border: 1px solid var(--border);
            padding: 4px 10px;
            border-radius: var(--radius-md);
            font-size: 12px;
            color: var(--text-secondary);
            font-family: var(--font-mono);
            max-width: 320px;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }}

        .dirty-dot {{
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background-color: #f0883e;
            display: none;
        }}

        .dirty-dot.active {{
            display: inline-block;
        }}

        .header-center {{
            display: flex;
            align-items: center;
            gap: 6px;
        }}

        .btn-tool {{
            display: flex;
            align-items: center;
            gap: 6px;
            background: transparent;
            border: 1px solid transparent;
            color: var(--text-primary);
            padding: 6px 10px;
            border-radius: var(--radius-md);
            font-size: 12px;
            font-weight: 500;
            cursor: pointer;
            transition: all var(--transition-speed);
        }}

        .btn-tool:hover {{
            background-color: var(--bg-hover);
            border-color: var(--border);
            color: var(--accent);
        }}

        .btn-tool.active {{
            background-color: var(--accent);
            color: #ffffff !important;
            border-color: var(--accent);
        }}

        .header-right {{
            display: flex;
            align-items: center;
            gap: 8px;
        }}

        .theme-select-wrap {{
            position: relative;
        }}

        select.select-custom {{
            background-color: var(--bg-card);
            border: 1px solid var(--border);
            color: var(--text-primary);
            padding: 5px 12px;
            border-radius: var(--radius-md);
            font-size: 12px;
            cursor: pointer;
            outline: none;
            transition: border-color var(--transition-speed);
        }}

        select.select-custom:focus {{
            border-color: var(--accent);
        }}

        /* -------------------------------------------------------------
           MAIN WORKSPACE LAYOUT
        ------------------------------------------------------------- */
        .workspace {{
            flex: 1;
            display: flex;
            overflow: hidden;
            position: relative;
        }}

        /* SIDEBAR (TOC & STATS) */
        .sidebar {{
            width: 280px;
            background-color: var(--bg-panel);
            border-right: 1px solid var(--border);
            display: flex;
            flex-direction: column;
            transition: width var(--transition-speed), transform var(--transition-speed);
            flex-shrink: 0;
            z-index: 50;
            overflow: hidden;
        }}

        .sidebar.collapsed {{
            width: 0;
            border-right: none;
        }}

        .sidebar-tabs {{
            display: flex;
            border-bottom: 1px solid var(--border);
            background-color: var(--bg-panel);
        }}

        .sidebar-tab {{
            flex: 1;
            text-align: center;
            padding: 10px 0;
            font-size: 12px;
            font-weight: 600;
            color: var(--text-secondary);
            cursor: pointer;
            border-bottom: 2px solid transparent;
            transition: all var(--transition-speed);
        }}

        .sidebar-tab.active {{
            color: var(--accent);
            border-bottom-color: var(--accent);
            background-color: var(--bg-card);
        }}

        .sidebar-content {{
            flex: 1;
            overflow-y: auto;
            padding: 12px;
        }}

        .toc-list {{
            list-style: none;
            display: flex;
            flex-direction: column;
            gap: 2px;
        }}

        .toc-item {{
            display: block;
            padding: 6px 10px;
            border-radius: var(--radius-sm);
            font-size: 12px;
            color: var(--text-secondary);
            text-decoration: none;
            transition: all var(--transition-speed);
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            border-left: 2px solid transparent;
        }}

        .toc-item:hover {{
            background-color: var(--bg-hover);
            color: var(--text-primary);
        }}

        .toc-item.active {{
            background-color: var(--bg-card);
            color: var(--accent);
            font-weight: 600;
            border-left-color: var(--accent);
        }}

        .toc-level-1 {{ padding-left: 8px; font-weight: 600; }}
        .toc-level-2 {{ padding-left: 18px; }}
        .toc-level-3 {{ padding-left: 28px; font-size: 11px; }}
        .toc-level-4 {{ padding-left: 38px; font-size: 11px; }}

        /* STATS PANEL */
        .stats-grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
        }}

        .stat-card {{
            background-color: var(--bg-card);
            border: 1px solid var(--border);
            padding: 12px;
            border-radius: var(--radius-md);
            display: flex;
            flex-direction: column;
            gap: 4px;
        }}

        .stat-val {{
            font-size: 18px;
            font-weight: 700;
            color: var(--accent);
            font-family: var(--font-mono);
        }}

        .stat-lbl {{
            font-size: 11px;
            color: var(--text-secondary);
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}

        /* -------------------------------------------------------------
           VIEW MODES (READER, SPLIT, EDITOR)
        ------------------------------------------------------------- */
        .view-container {{
            flex: 1;
            display: flex;
            overflow: hidden;
            position: relative;
        }}

        /* EDITOR PANE */
        .editor-pane {{
            flex: 1;
            display: none;
            background-color: var(--code-bg);
            border-right: 1px solid var(--border);
            flex-direction: column;
            height: 100%;
        }}

        .editor-toolbar {{
            height: 36px;
            background-color: var(--bg-panel);
            border-bottom: 1px solid var(--border);
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0 12px;
            font-size: 11px;
            color: var(--text-secondary);
        }}

        textarea#markdown-editor {{
            flex: 1;
            width: 100%;
            height: 100%;
            background: transparent;
            color: var(--text-primary);
            font-family: var(--font-mono);
            font-size: 13px;
            line-height: 1.55;
            padding: 20px;
            border: none;
            outline: none;
            resize: none;
            tab-size: 4;
            white-space: pre-wrap;
            word-wrap: break-word;
        }}

        /* PREVIEW PANE */
        .preview-pane {{
            flex: 1;
            overflow-y: auto;
            scroll-behavior: smooth;
            padding: 40px;
            display: flex;
            justify-content: center;
            background-color: var(--bg-canvas);
        }}

        .markdown-body {{
            width: 100%;
            max-width: 900px;
            transform-origin: top center;
            zoom: var(--zoom-level);
        }}

        /* Active View Modes */
        html[data-view="reader"] .editor-pane {{ display: none !important; }}
        html[data-view="reader"] .preview-pane {{ display: flex !important; width: 100%; }}

        html[data-view="split"] .editor-pane {{ display: flex !important; width: 50%; }}
        html[data-view="split"] .preview-pane {{ display: flex !important; width: 50%; }}

        html[data-view="editor"] .editor-pane {{ display: flex !important; width: 100%; border-right: none; }}
        html[data-view="editor"] .preview-pane {{ display: none !important; }}

        /* -------------------------------------------------------------
           HIGH-FIDELITY MARKDOWN TYPOGRAPHY & ELEMENTS
        ------------------------------------------------------------- */
        .markdown-body h1,
        .markdown-body h2,
        .markdown-body h3,
        .markdown-body h4,
        .markdown-body h5,
        .markdown-body h6 {{
            color: var(--text-primary);
            font-weight: 700;
            line-height: 1.25;
            margin-top: 32px;
            margin-bottom: 16px;
            position: relative;
        }}

        .markdown-body h1 {{
            font-size: 2.2em;
            padding-bottom: 10px;
            border-bottom: 1px solid var(--border);
            color: var(--accent);
        }}

        .markdown-body h2 {{
            font-size: 1.6em;
            padding-bottom: 8px;
            border-bottom: 1px solid var(--border-subtle);
        }}

        .markdown-body h3 {{ font-size: 1.3em; }}
        .markdown-body h4 {{ font-size: 1.1em; }}

        .heading-anchor-wrap .heading-anchor {{
            opacity: 0;
            color: var(--accent);
            text-decoration: none;
            margin-left: 8px;
            font-weight: 400;
            transition: opacity var(--transition-speed);
        }}

        .heading-anchor-wrap:hover .heading-anchor {{
            opacity: 1;
        }}

        .markdown-body p {{
            margin-bottom: 16px;
            color: var(--text-primary);
            line-height: 1.7;
        }}

        .markdown-body a {{
            color: var(--accent);
            text-decoration: none;
            transition: color var(--transition-speed);
        }}

        .markdown-body a:hover {{
            text-decoration: underline;
        }}

        .markdown-body hr {{
            height: 2px;
            background-color: var(--border);
            border: none;
            margin: 32px 0;
        }}

        .markdown-body blockquote:not(.markdown-alert) {{
            border-left: 4px solid var(--accent);
            padding: 8px 18px;
            color: var(--text-secondary);
            background-color: var(--bg-card);
            border-radius: 0 var(--radius-md) var(--radius-md) 0;
            margin: 20px 0;
            font-style: italic;
        }}

        /* GITHUB-STYLE CALLOUT ALERTS */
        .markdown-alert {{
            border-left: 4px solid var(--border);
            border-radius: var(--radius-md);
            padding: 14px 18px;
            margin: 20px 0;
            background-color: var(--bg-card);
            box-shadow: var(--shadow-sm);
        }}

        .markdown-alert-title {{
            display: flex;
            align-items: center;
            gap: 8px;
            font-weight: 700;
            font-size: 14px;
            margin-bottom: 8px;
        }}

        .markdown-alert-body p:last-child {{
            margin-bottom: 0;
        }}

        .markdown-alert-note {{
            border-left-color: var(--alert-note-border);
            background-color: var(--alert-note-bg);
            color: var(--text-primary);
        }}
        .markdown-alert-note .markdown-alert-title {{ color: var(--alert-note-border); }}

        .markdown-alert-tip {{
            border-left-color: var(--alert-tip-border);
            background-color: var(--alert-tip-bg);
            color: var(--text-primary);
        }}
        .markdown-alert-tip .markdown-alert-title {{ color: var(--alert-tip-border); }}

        .markdown-alert-important {{
            border-left-color: var(--alert-important-border);
            background-color: var(--alert-important-bg);
            color: var(--text-primary);
        }}
        .markdown-alert-important .markdown-alert-title {{ color: var(--alert-important-border); }}

        .markdown-alert-warning {{
            border-left-color: var(--alert-warning-border);
            background-color: var(--alert-warning-bg);
            color: var(--text-primary);
        }}
        .markdown-alert-warning .markdown-alert-title {{ color: var(--alert-warning-border); }}

        .markdown-alert-caution {{
            border-left-color: var(--alert-caution-border);
            background-color: var(--alert-caution-bg);
            color: var(--text-primary);
        }}
        .markdown-alert-caution .markdown-alert-title {{ color: var(--alert-caution-border); }}

        /* CODE BLOCKS & SYNTAX HIGHLIGHTING */
        .code-block-wrapper {{
            margin: 22px 0;
            border: 1px solid var(--border);
            border-radius: var(--radius-lg);
            background-color: var(--code-bg);
            overflow: hidden;
            box-shadow: var(--shadow-sm);
        }}

        .code-block-header {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            background-color: var(--bg-panel);
            border-bottom: 1px solid var(--border);
            padding: 6px 14px;
            user-select: none;
        }}

        .code-lang-badge {{
            font-size: 11px;
            font-weight: 700;
            color: var(--text-secondary);
            font-family: var(--font-mono);
            letter-spacing: 0.5px;
        }}

        .btn-copy-code {{
            display: flex;
            align-items: center;
            gap: 5px;
            background: transparent;
            border: 1px solid transparent;
            color: var(--text-secondary);
            padding: 3px 8px;
            border-radius: var(--radius-sm);
            font-size: 11px;
            cursor: pointer;
            transition: all var(--transition-speed);
        }}

        .btn-copy-code:hover {{
            background-color: var(--bg-hover);
            color: var(--text-primary);
        }}

        .code-block-wrapper pre {{
            padding: 16px;
            margin: 0;
            overflow-x: auto;
            background: transparent;
        }}

        .code-block-wrapper code {{
            font-family: var(--font-mono);
            font-size: 13px;
            line-height: 1.55;
            background: transparent !important;
            padding: 0 !important;
            border: none !important;
        }}

        /* INLINE CODE */
        p code, li code, td code {{
            background-color: var(--code-bg);
            color: var(--accent);
            border: 1px solid var(--border);
            padding: 2px 6px;
            border-radius: var(--radius-sm);
            font-family: var(--font-mono);
            font-size: 0.9em;
        }}

        /* KATEX FORMULAS */
        .katex-block-container {{
            background-color: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: var(--radius-lg);
            padding: 18px;
            margin: 24px 0;
            text-align: center;
            box-shadow: var(--shadow-sm);
        }}

        .katex-block-header {{
            font-size: 10px;
            font-weight: 700;
            color: var(--text-secondary);
            letter-spacing: 1px;
            margin-bottom: 12px;
            text-align: left;
        }}

        .katex-display {{
            margin: 0 !important;
            overflow-x: auto;
            padding: 8px 0;
        }}

        .katex {{
            font-size: 1.15em;
        }}

        /* MERMAID DIAGRAMS */
        .mermaid-container {{
            background-color: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: var(--radius-lg);
            margin: 24px 0;
            overflow: hidden;
            box-shadow: var(--shadow-sm);
        }}

        .mermaid-header {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 8px 16px;
            background-color: var(--bg-panel);
            border-bottom: 1px solid var(--border);
            font-size: 12px;
            font-weight: 600;
            color: var(--text-secondary);
        }}

        .mermaid-title {{
            display: flex;
            align-items: center;
            gap: 8px;
        }}

        .btn-copy-mermaid {{
            background: transparent;
            border: 1px solid var(--border);
            color: var(--text-secondary);
            padding: 2px 8px;
            border-radius: var(--radius-sm);
            font-size: 11px;
            cursor: pointer;
        }}

        .btn-copy-mermaid:hover {{
            background-color: var(--bg-hover);
            color: var(--text-primary);
        }}

        .mermaid-scroll-wrap {{
            padding: 24px;
            overflow-x: auto;
            display: flex;
            justify-content: center;
            min-height: 120px;
            align-items: center;
        }}

        .mermaid svg {{
            max-width: 100% !important;
            height: auto !important;
        }}

        /* RESPONSIVE TABLES */
        .table-responsive {{
            margin: 22px 0;
            overflow-x: auto;
            border: 1px solid var(--border);
            border-radius: var(--radius-lg);
            box-shadow: var(--shadow-sm);
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 13px;
        }}

        thead {{
            background-color: var(--table-header);
            border-bottom: 2px solid var(--border);
        }}

        th {{
            padding: 12px 16px;
            font-weight: 700;
            color: var(--text-primary);
            text-align: left;
        }}

        td {{
            padding: 10px 16px;
            border-top: 1px solid var(--border-subtle);
            color: var(--text-primary);
        }}

        tbody tr:nth-child(even) {{
            background-color: var(--table-stripe);
        }}

        tbody tr:hover {{
            background-color: var(--bg-hover);
        }}

        /* LISTS & TASK LISTS */
        .markdown-body ul,
        .markdown-body ol {{
            margin: 16px 0;
            padding-left: 28px;
        }}

        .markdown-body li {{
            margin-bottom: 6px;
        }}

        .task-list-item {{
            list-style: none !important;
            display: flex;
            align-items: center;
            gap: 10px;
            margin-left: -20px;
        }}

        .task-checkbox {{
            width: 16px;
            height: 16px;
            accent-color: var(--accent);
            cursor: pointer;
        }}

        .task-content.checked {{
            text-decoration: line-through;
            color: var(--text-secondary);
        }}

        /* IN-DOCUMENT FIND BAR */
        .find-bar {{
            position: absolute;
            top: 12px;
            right: 20px;
            background-color: var(--bg-panel);
            border: 1px solid var(--border);
            border-radius: var(--radius-md);
            box-shadow: var(--shadow-md);
            display: none;
            align-items: center;
            padding: 4px 8px;
            gap: 8px;
            z-index: 200;
        }}

        .find-bar.active {{
            display: flex;
        }}

        .find-input {{
            background-color: var(--bg-card);
            border: 1px solid var(--border);
            color: var(--text-primary);
            padding: 4px 8px;
            border-radius: var(--radius-sm);
            font-size: 12px;
            outline: none;
            width: 180px;
        }}

        .find-input:focus {{
            border-color: var(--accent);
        }}

        .find-count {{
            font-size: 11px;
            color: var(--text-secondary);
            font-family: var(--font-mono);
            min-width: 50px;
        }}

        .find-btn {{
            background: transparent;
            border: none;
            color: var(--text-secondary);
            cursor: pointer;
            padding: 4px;
            border-radius: var(--radius-sm);
            display: flex;
            align-items: center;
        }}

        .find-btn:hover {{
            background-color: var(--bg-hover);
            color: var(--text-primary);
        }}

        mark.search-highlight {{
            background-color: #ffd700;
            color: #000000;
            border-radius: 2px;
            padding: 0 2px;
        }}

        mark.search-highlight.active {{
            background-color: #ff5500;
            color: #ffffff;
            box-shadow: 0 0 6px #ff5500;
        }}

        /* STATUS BAR */
        .app-status {{
            height: 26px;
            background-color: var(--bg-panel);
            border-top: 1px solid var(--border);
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0 16px;
            font-size: 11px;
            color: var(--text-secondary);
            user-select: none;
            flex-shrink: 0;
        }}

        .status-left, .status-right {{
            display: flex;
            align-items: center;
            gap: 14px;
        }}

        /* DRAG AND DROP OVERLAY */
        .drop-overlay {{
            position: absolute;
            inset: 0;
            background-color: rgba(13, 17, 23, 0.85);
            backdrop-filter: blur(8px);
            border: 3px dashed var(--accent);
            display: none;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            z-index: 1000;
            color: var(--accent);
            font-weight: 700;
            font-size: 20px;
            gap: 12px;
        }}

        .drop-overlay.active {{
            display: flex;
        }}

        /* PRINT STYLES */
        @media print {{
            .app-header, .sidebar, .editor-pane, .app-status, .find-bar {{
                display: none !important;
            }}
            body, .workspace, .preview-pane, .markdown-body {{
                height: auto !important;
                overflow: visible !important;
                background: #ffffff !important;
                color: #000000 !important;
                padding: 0 !important;
                margin: 0 !important;
            }}
        }}
    </style>
</head>
<body>

    <!-- DRAG & DROP OVERLAY -->
    <div class="drop-overlay" id="drop-overlay">
        <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
        <span>Drop Markdown File Here to Open</span>
    </div>

    <!-- APPLICATION HEADER -->
    <header class="app-header">
        <div class="header-left">
            <button class="btn-tool" onclick="toggleSidebar()" title="Toggle Sidebar (Ctrl+B)">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><line x1="9" y1="3" x2="9" y2="21"/></svg>
            </button>
            <div class="app-brand">
                <span>MarkView</span>
                <span class="brand-badge">Pro Ultra</span>
            </div>
            <div class="file-status-badge" title="{full_file_path}">
                <span class="dirty-dot" id="dirty-dot"></span>
                <span id="current-filename">{display_filename}</span>
            </div>
        </div>

        <div class="header-center">
            <button class="btn-tool" onclick="handleOpenFile()" title="Open Markdown File (Ctrl+O)">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/></svg>
                <span>Open</span>
            </button>
            <button class="btn-tool" onclick="handleSaveFile()" title="Save File (Ctrl+S)">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17 21 17 13 7 13 7 21"/><polyline points="7 3 7 8 15 8"/></svg>
                <span>Save</span>
            </button>
            <button class="btn-tool" onclick="handleExportHtml()" title="Export Standalone HTML (Ctrl+E)">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
                <span>Export HTML</span>
            </button>
            <button class="btn-tool" onclick="window.print()" title="Print / PDF (Ctrl+P)">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 6 2 18 2 18 9"/><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8"/></svg>
                <span>Print</span>
            </button>
            <button class="btn-tool" onclick="toggleFindBar()" title="Find (Ctrl+F)">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
                <span>Find</span>
            </button>
        </div>

        <div class="header-right">
            <!-- View Mode Switcher -->
            <div style="display: flex; background: var(--bg-card); border-radius: var(--radius-md); border: 1px solid var(--border); padding: 2px;">
                <button class="btn-tool {'active' if view_mode == 'reader' else ''}" id="mode-reader" onclick="setViewMode('reader')" title="Reader View">📖 Reader</button>
                <button class="btn-tool {'active' if view_mode == 'split' else ''}" id="mode-split" onclick="setViewMode('split')" title="Split Live Preview">⚡ Split</button>
                <button class="btn-tool {'active' if view_mode == 'editor' else ''}" id="mode-editor" onclick="setViewMode('editor')" title="Markdown Editor">✏️ Editor</button>
            </div>

            <!-- Theme Selector -->
            <div class="theme-select-wrap">
                <select class="select-custom" id="theme-selector" onchange="changeTheme(this.value)">
                    <option value="github_dark" {"selected" if theme == "github_dark" else ""}>🌙 GitHub Dark</option>
                    <option value="github_light" {"selected" if theme == "github_light" else ""}>☀️ GitHub Light</option>
                    <option value="cyberpunk" {"selected" if theme == "cyberpunk" else ""}>🌆 Cyberpunk Neon</option>
                    <option value="dracula" {"selected" if theme == "dracula" else ""}>🧛 Dracula Pro</option>
                    <option value="nord" {"selected" if theme == "nord" else ""}>❄️ Nord Aurora</option>
                    <option value="tokyo_night" {"selected" if theme == "tokyo_night" else ""}>🌃 Tokyo Night</option>
                </select>
            </div>
        </div>
    </header>

    <!-- WORKSPACE -->
    <div class="workspace">

        <!-- COLLAPSIBLE SIDEBAR -->
        <aside class="sidebar" id="sidebar">
            <div class="sidebar-tabs">
                <div class="sidebar-tab active" id="tab-btn-toc" onclick="switchSidebarTab('toc')">📑 Table of Contents</div>
                <div class="sidebar-tab" id="tab-btn-stats" onclick="switchSidebarTab('stats')">📊 Statistics</div>
            </div>

            <!-- TOC Tab -->
            <div class="sidebar-content" id="sidebar-tab-toc">
                <ul class="toc-list" id="toc-container">
                    <!-- Populated dynamically -->
                </ul>
            </div>

            <!-- Stats Tab -->
            <div class="sidebar-content" id="sidebar-tab-stats" style="display: none;">
                <div class="stats-grid" id="stats-container">
                    <!-- Populated dynamically -->
                </div>
            </div>
        </aside>

        <!-- VIEW CONTAINER -->
        <main class="view-container">

            <!-- IN-DOCUMENT FIND BAR -->
            <div class="find-bar" id="find-bar">
                <input type="text" class="find-input" id="find-input" placeholder="Find in document..." oninput="handleSearchInput()" onkeydown="handleSearchKeyDown(event)" />
                <span class="find-count" id="find-count">0/0</span>
                <button class="find-btn" onclick="navigateSearch(-1)" title="Previous (Shift+Enter)">▲</button>
                <button class="find-btn" onclick="navigateSearch(1)" title="Next (Enter)">▼</button>
                <button class="find-btn" onclick="toggleFindBar(false)" title="Close (Esc)">✕</button>
            </div>

            <!-- EDITOR PANE -->
            <div class="editor-pane" id="editor-pane">
                <div class="editor-toolbar">
                    <span>Markdown Source (Auto-syncs with Live Preview)</span>
                    <span id="editor-caret-pos">Line 1, Col 1</span>
                </div>
                <textarea id="markdown-editor" spellcheck="false">{html.escape(initial_md)}</textarea>
            </div>

            <!-- PREVIEW PANE -->
            <div class="preview-pane" id="preview-pane">
                <div class="markdown-body" id="markdown-preview">
                    {body_html}
                </div>
            </div>

        </main>
    </div>

    <!-- APPLICATION STATUS BAR -->
    <footer class="app-status">
        <div class="status-left">
            <span id="status-words">Words: {stats.get('words', 0)}</span>
            <span id="status-chars">Characters: {stats.get('characters', 0)}</span>
            <span id="status-readtime">Est. Reading: {stats.get('read_time_minutes', 1)} min</span>
        </div>
        <div class="status-right">
            <span>Encoding: UTF-8</span>
            <span id="status-zoom">Zoom: 100%</span>
        </div>
    </footer>

    <!-- JAVASCRIPT ASSETS & CONTROLLERS -->
    {asset_scripts}

    <script>
        // -------------------------------------------------------------
        // APPLICATION STATE
        // -------------------------------------------------------------
        let currentRawMd = {escaped_raw_md};
        let currentToc = {escaped_toc};
        let currentStats = {escaped_stats};
        let isStandalone = {"true" if is_standalone_export else "false"};
        let currentZoom = 1.0;
        let searchMatches = [];
        let searchIndex = -1;
        let renderDebounceTimer = null;

        // Initialize Mermaid
        if (typeof mermaid !== 'undefined') {{
            mermaid.initialize({{
                startOnLoad: false,
                theme: 'dark',
                securityLevel: 'loose',
                themeVariables: {{
                    darkMode: true,
                    primaryColor: '#58a6ff',
                    primaryTextColor: '#ffffff',
                    primaryBorderColor: '#30363d',
                    lineColor: '#58a6ff',
                    secondaryColor: '#161b22',
                    tertiaryColor: '#21262d'
                }}
            }});
        }}

        // Render KaTeX Math Elements
        function renderMathInDocument() {{
            if (typeof katex === 'undefined') return;
            
            // Display blocks
            document.querySelectorAll('.katex-display').forEach(el => {{
                const tex = el.getAttribute('data-tex');
                if (tex && !el.classList.contains('rendered')) {{
                    try {{
                        katex.render(tex, el, {{ displayMode: true, throwOnError: false }});
                        el.classList.add('rendered');
                    }} catch (e) {{
                        console.error('KaTeX display error:', e);
                        el.innerText = tex;
                    }}
                }}
            }});

            // Inline elements
            document.querySelectorAll('.katex-inline').forEach(el => {{
                const tex = el.getAttribute('data-tex');
                if (tex && !el.classList.contains('rendered')) {{
                    try {{
                        katex.render(tex, el, {{ displayMode: false, throwOnError: false }});
                        el.classList.add('rendered');
                    }} catch (e) {{
                        console.error('KaTeX inline error:', e);
                        el.innerText = tex;
                    }}
                }}
            }});
        }}

        // Render Mermaid Diagrams
        async function renderMermaidInDocument() {{
            if (typeof mermaid === 'undefined') return;
            const mermaidEls = document.querySelectorAll('.mermaid');
            for (let el of mermaidEls) {{
                if (!el.classList.contains('mermaid-rendered')) {{
                    const raw = el.innerText;
                    try {{
                        const id = 'mermaid-svg-' + Math.random().toString(36).substr(2, 9);
                        const {{ svg }} = await mermaid.render(id, raw);
                        el.innerHTML = svg;
                        el.classList.add('mermaid-rendered');
                    }} catch (err) {{
                        console.warn('Mermaid rendering warning:', err);
                    }}
                }}
            }}
        }}

        // Highlight Code Snippets
        function highlightCodeBlocks() {{
            if (typeof hljs === 'undefined') return;
            document.querySelectorAll('pre code:not(.hljs)').forEach(block => {{
                try {{
                    hljs.highlightElement(block);
                }} catch (e) {{}}
            }});
        }}

        // Populate Table of Contents in Sidebar
        function populateTOC(tocList) {{
            const container = document.getElementById('toc-container');
            if (!container) return;
            container.innerHTML = '';

            if (!tocList || tocList.length === 0) {{
                container.innerHTML = '<li class="toc-item" style="color: var(--text-muted);">No headings found</li>';
                return;
            }}

            tocList.forEach(item => {{
                const li = document.createElement('li');
                const a = document.createElement('a');
                a.className = `toc-item toc-level-${{item.level}}`;
                a.href = `#${{item.slug}}`;
                a.innerText = item.title;
                a.onclick = (e) => {{
                    e.preventDefault();
                    scrollToHeading(item.slug);
                }};
                li.appendChild(a);
                container.appendChild(li);
            }});
        }}

        // Populate Stats Panel
        function populateStats(stats) {{
            const container = document.getElementById('stats-container');
            if (!container || !stats) return;

            const items = [
                {{ label: 'Words', value: stats.words || 0 }},
                {{ label: 'Characters', value: stats.characters || 0 }},
                {{ label: 'Lines', value: stats.lines || 0 }},
                {{ label: 'Headings', value: stats.headings || 0 }},
                {{ label: 'Formulas', value: stats.math_count || 0 }},
                {{ label: 'Diagrams', value: stats.diagram_count || 0 }},
                {{ label: 'Read Time', value: (stats.read_time_minutes || 1) + ' min' }}
            ];

            container.innerHTML = items.map(it => `
                <div class="stat-card">
                    <span class="stat-val">${{it.value}}</span>
                    <span class="stat-lbl">${{it.label}}</span>
                </div>
            `).join('');

            // Update bottom status bar too
            document.getElementById('status-words').innerText = `Words: ${{stats.words || 0}}`;
            document.getElementById('status-chars').innerText = `Characters: ${{stats.characters || 0}}`;
            document.getElementById('status-readtime').innerText = `Est. Reading: ${{stats.read_time_minutes || 1}} min`;
        }}

        // Smooth scroll to heading
        function scrollToHeading(slug) {{
            const target = document.getElementById(slug);
            if (target) {{
                target.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
                // Update active in TOC
                document.querySelectorAll('.toc-item').forEach(el => el.classList.remove('active'));
                const activeLink = document.querySelector(`.toc-item[href="#${{slug}}"]`);
                if (activeLink) activeLink.classList.add('active');
            }}
        }}

        // Set View Mode
        function setViewMode(mode) {{
            document.documentElement.setAttribute('data-view', mode);
            document.querySelectorAll('.header-center .btn-tool, .header-right .btn-tool').forEach(b => {{
                if (b.id && b.id.startsWith('mode-')) {{
                    b.classList.toggle('active', b.id === 'mode-' + mode);
                }}
            }});
        }}

        // Change Theme
        function changeTheme(themeName) {{
            document.documentElement.setAttribute('data-theme', themeName);
            // Re-render mermaid with adjusted palette if needed
            if (window.pywebview && window.pywebview.api) {{
                window.pywebview.api.set_theme(themeName);
            }}
        }}

        // Toggle Sidebar
        function toggleSidebar() {{
            const sidebar = document.getElementById('sidebar');
            sidebar.classList.toggle('collapsed');
        }}

        function switchSidebarTab(tab) {{
            document.getElementById('tab-btn-toc').classList.toggle('active', tab === 'toc');
            document.getElementById('tab-btn-stats').classList.toggle('active', tab === 'stats');
            document.getElementById('sidebar-tab-toc').style.display = tab === 'toc' ? 'block' : 'none';
            document.getElementById('sidebar-tab-stats').style.display = tab === 'stats' ? 'block' : 'none';
        }}

        // Copy Code Snippet Button
        function copyCodeSnippet(btn) {{
            const wrapper = btn.closest('.code-block-wrapper');
            const codeEl = wrapper.querySelector('code');
            if (codeEl) {{
                navigator.clipboard.writeText(codeEl.innerText).then(() => {{
                    const span = btn.querySelector('span');
                    const orig = span.innerText;
                    span.innerText = 'Copied!';
                    btn.style.color = '#3fb950';
                    setTimeout(() => {{
                        span.innerText = orig;
                        btn.style.color = '';
                    }}, 2000);
                }});
            }}
        }}

        // Copy Mermaid Source
        function copyMermaidSource(blockId) {{
            const block = document.getElementById(blockId);
            if (block) {{
                const raw = block.querySelector('.mermaid-raw');
                if (raw) {{
                    navigator.clipboard.writeText(raw.innerText).then(() => {{
                        alert('Mermaid diagram source copied to clipboard!');
                    }});
                }}
            }}
        }}

        // Zoom Controls
        function setZoom(delta) {{
            if (delta === 0) {{
                currentZoom = 1.0;
            }} else {{
                currentZoom = Math.max(0.6, Math.min(2.0, currentZoom + delta));
            }}
            document.documentElement.style.setProperty('--zoom-level', currentZoom);
            document.getElementById('status-zoom').innerText = `Zoom: ${{Math.round(currentZoom * 100)}}%`;
        }}

        // -------------------------------------------------------------
        // LIVE EDITOR & PREVIEW SYNC
        // -------------------------------------------------------------
        const editorArea = document.getElementById('markdown-editor');
        const previewContainer = document.getElementById('markdown-preview');
        const dirtyDot = document.getElementById('dirty-dot');

        if (editorArea) {{
            editorArea.addEventListener('input', () => {{
                dirtyDot.classList.add('active');
                clearTimeout(renderDebounceTimer);
                renderDebounceTimer = setTimeout(() => {{
                    const newMd = editorArea.value;
                    if (window.pywebview && window.pywebview.api) {{
                        window.pywebview.api.render_markdown(newMd).then(res => {{
                            updateRenderedPreview(res);
                        }});
                    }}
                }}, 300);
            }});

            // Tab key support in editor
            editorArea.addEventListener('keydown', (e) => {{
                if (e.key === 'Tab') {{
                    e.preventDefault();
                    const start = editorArea.selectionStart;
                    const end = editorArea.selectionEnd;
                    editorArea.value = editorArea.value.substring(0, start) + '    ' + editorArea.value.substring(end);
                    editorArea.selectionStart = editorArea.selectionEnd = start + 4;
                }}
            }});

            // Caret position indicator
            editorArea.addEventListener('keyup', updateCaretPosition);
            editorArea.addEventListener('click', updateCaretPosition);
        }}

        function updateCaretPosition() {{
            const pos = editorArea.selectionStart;
            const text = editorArea.value.substr(0, pos);
            const lines = text.split('\\n');
            const row = lines.length;
            const col = lines[lines.length - 1].length + 1;
            document.getElementById('editor-caret-pos').innerText = `Line ${{row}}, Col ${{col}}`;
        }}

        function updateRenderedPreview(res) {{
            if (!res) return;
            previewContainer.innerHTML = res.html;
            populateTOC(res.toc);
            populateStats(res.stats);
            renderMathInDocument();
            renderMermaidInDocument();
            highlightCodeBlocks();
        }}

        // -------------------------------------------------------------
        // SEARCH & IN-DOCUMENT FIND
        // -------------------------------------------------------------
        function toggleFindBar(forceState) {{
            const bar = document.getElementById('find-bar');
            const isActive = forceState !== undefined ? forceState : !bar.classList.contains('active');
            bar.classList.toggle('active', isActive);
            if (isActive) {{
                const input = document.getElementById('find-input');
                input.focus();
                input.select();
                handleSearchInput();
            }} else {{
                clearSearchHighlights();
            }}
        }}

        function clearSearchHighlights() {{
            document.querySelectorAll('mark.search-highlight').forEach(mark => {{
                const parent = mark.parentNode;
                parent.replaceChild(document.createTextNode(mark.innerText), mark);
                parent.normalize();
            }});
            searchMatches = [];
            searchIndex = -1;
            document.getElementById('find-count').innerText = '0/0';
        }}

        function handleSearchInput() {{
            clearSearchHighlights();
            const query = document.getElementById('find-input').value.trim();
            if (!query) return;

            const preview = document.getElementById('markdown-preview');
            const walker = document.createTreeWalker(preview, NodeFilter.SHOW_TEXT, null, false);
            const textNodes = [];
            let node;
            while (node = walker.nextNode()) {{
                if (node.parentElement && !['SCRIPT', 'STYLE', 'BUTTON'].includes(node.parentElement.tagName)) {{
                    textNodes.push(node);
                }}
            }}

            const lowerQuery = query.toLowerCase();
            textNodes.forEach(textNode => {{
                const text = textNode.nodeValue;
                const lowerText = text.toLowerCase();
                let idx = lowerText.indexOf(lowerQuery);
                if (idx !== -1) {{
                    const span = document.createElement('span');
                    let lastIdx = 0;
                    while (idx !== -1) {{
                        span.appendChild(document.createTextNode(text.substring(lastIdx, idx)));
                        const mark = document.createElement('mark');
                        mark.className = 'search-highlight';
                        mark.innerText = text.substr(idx, query.length);
                        span.appendChild(mark);
                        searchMatches.push(mark);
                        lastIdx = idx + query.length;
                        idx = lowerText.indexOf(lowerQuery, lastIdx);
                    }}
                    span.appendChild(document.createTextNode(text.substring(lastIdx)));
                    textNode.parentNode.replaceChild(span, textNode);
                }}
            }});

            if (searchMatches.length > 0) {{
                searchIndex = 0;
                highlightActiveSearchMatch();
            }} else {{
                document.getElementById('find-count').innerText = '0/0';
            }}
        }}

        function highlightActiveSearchMatch() {{
            searchMatches.forEach(m => m.classList.remove('active'));
            if (searchMatches[searchIndex]) {{
                const active = searchMatches[searchIndex];
                active.classList.add('active');
                active.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
                document.getElementById('find-count').innerText = `${{searchIndex + 1}}/${{searchMatches.length}}`;
            }}
        }}

        function navigateSearch(dir) {{
            if (searchMatches.length === 0) return;
            searchIndex = (searchIndex + dir + searchMatches.length) % searchMatches.length;
            highlightActiveSearchMatch();
        }}

        function handleSearchKeyDown(e) {{
            if (e.key === 'Enter') {{
                navigateSearch(e.shiftKey ? -1 : 1);
            }} else if (e.key === 'Escape') {{
                toggleFindBar(false);
            }}
        }}

        // -------------------------------------------------------------
        // SHORTCUT KEYS (Ctrl+O, Ctrl+S, Ctrl+F, Ctrl+B, Ctrl++, Ctrl+-)
        // -------------------------------------------------------------
        window.addEventListener('keydown', (e) => {{
            if (e.ctrlKey || e.metaKey) {{
                if (e.key === 'o' || e.key === 'O') {{
                    e.preventDefault();
                    handleOpenFile();
                }} else if (e.key === 's' || e.key === 'S') {{
                    e.preventDefault();
                    handleSaveFile();
                }} else if (e.key === 'f' || e.key === 'F') {{
                    e.preventDefault();
                    toggleFindBar();
                }} else if (e.key === 'b' || e.key === 'B') {{
                    e.preventDefault();
                    toggleSidebar();
                }} else if (e.key === 'e' || e.key === 'E') {{
                    e.preventDefault();
                    handleExportHtml();
                }} else if (e.key === 'p' || e.key === 'P') {{
                    e.preventDefault();
                    window.print();
                }} else if (e.key === '=' || e.key === '+') {{
                    e.preventDefault();
                    setZoom(0.1);
                }} else if (e.key === '-') {{
                    e.preventDefault();
                    setZoom(-0.1);
                }} else if (e.key === '0') {{
                    e.preventDefault();
                    setZoom(0);
                }}
            }}
        }});

        // -------------------------------------------------------------
        // NATIVE PYTHON BACKEND BRIDGES (PYWEBVIEW)
        // -------------------------------------------------------------
        function handleOpenFile() {{
            if (window.pywebview && window.pywebview.api) {{
                window.pywebview.api.open_file_dialog().then(res => {{
                    if (res && res.success) {{
                        loadNewDocument(res);
                    }}
                }});
            }}
        }}

        function handleSaveFile() {{
            const content = editorArea ? editorArea.value : currentRawMd;
            if (window.pywebview && window.pywebview.api) {{
                window.pywebview.api.save_file(content).then(res => {{
                    if (res && res.success) {{
                        dirtyDot.classList.remove('active');
                    }}
                }});
            }}
        }}

        function handleExportHtml() {{
            if (window.pywebview && window.pywebview.api) {{
                window.pywebview.api.export_html_dialog().then(res => {{
                    if (res && res.success) {{
                        alert('Exported standalone HTML successfully to: ' + res.filepath);
                    }}
                }});
            }}
        }}

        function loadNewDocument(data) {{
            currentRawMd = data.markdown;
            if (editorArea) editorArea.value = currentRawMd;
            document.getElementById('current-filename').innerText = data.filename;
            document.title = data.title + ' - MarkView Pro';
            dirtyDot.classList.remove('active');
            updateRenderedPreview(data);
        }}

        // Drag and drop handler
        const dropOverlay = document.getElementById('drop-overlay');
        window.addEventListener('dragover', (e) => {{
            e.preventDefault();
            dropOverlay.classList.add('active');
        }});
        window.addEventListener('dragleave', (e) => {{
            if (e.target === dropOverlay) {{
                dropOverlay.classList.remove('active');
            }}
        }});
        window.addEventListener('drop', (e) => {{
            e.preventDefault();
            dropOverlay.classList.remove('active');
            if (e.dataTransfer && e.dataTransfer.files.length > 0) {{
                const file = e.dataTransfer.files[0];
                const reader = new FileReader();
                reader.onload = (evt) => {{
                    const md = evt.target.result;
                    if (window.pywebview && window.pywebview.api) {{
                        window.pywebview.api.load_file_from_drop(file.name, md).then(res => {{
                            loadNewDocument(res);
                        }});
                    }}
                }};
                reader.readAsText(file);
            }}
        }});

        // INITIAL PAGE BOOTSTRAP
        document.addEventListener('DOMContentLoaded', () => {{
            populateTOC(currentToc);
            populateStats(currentStats);
            renderMathInDocument();
            renderMermaidInDocument();
            highlightCodeBlocks();
        }});
    </script>
</body>
</html>
"""
    return html_content
