"""
==============================================================================
               MARKVIEW PRO ULTRA - MODERN MARKDOWN READER & EDITOR
==============================================================================
Full-Featured Modern Desktop Application powered by Edge Chromium WebView2.
Supports KaTeX Mathematical Typesetting, Mermaid Diagrams, GitHub Callout Alerts,
Real-Time Live Split Editor, Interactive Table of Contents with Scrollspy,
Syntax Highlighting, Real-Time In-Document Search, and Standalone HTML Export.
"""
import sys
import os
import json
from typing import Optional, Dict, Any, List

import webview
from html_renderer import MarkdownRenderer
from viewer_template import get_viewer_html
from exporter import export_to_html
from session import get_session


class MarkViewJsApi:
    """Python-to-JavaScript two-way communication bridge."""

    def __init__(self, app_instance: 'MarkViewApp'):
        self.app = app_instance
        self.renderer = MarkdownRenderer()

    def render_markdown(self, raw_md: str) -> Dict[str, Any]:
        """Live re-render called when typing in editor."""
        return self.renderer.render(raw_md)

    def open_file_dialog(self) -> Dict[str, Any]:
        """Opens native file picker to load a markdown document."""
        window = webview.windows[0] if webview.windows else None
        if not window:
            return {"success": False, "error": "No active window"}

        file_types = ('Markdown Files (*.md;*.markdown;*.mdown;*.mkd;*.txt)', 'All files (*.*)')
        result = window.create_file_dialog(webview.OPEN_DIALOG, file_types=file_types)
        if result and len(result) > 0:
            filepath = result[0]
            return self.app.load_file_content(filepath)
        return {"success": False, "cancelled": True}

    def save_file(self, content: str) -> Dict[str, Any]:
        """Saves current file or triggers Save As if untitled."""
        if not self.app.current_filepath:
            return self.save_file_as(content)

        try:
            with open(self.app.current_filepath, "w", encoding="utf-8") as f:
                f.write(content)
            self.app.session.add_recent_file(self.app.current_filepath)
            return {"success": True, "filepath": self.app.current_filepath}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def save_file_as(self, content: str) -> Dict[str, Any]:
        """Triggers Save As dialog."""
        window = webview.windows[0] if webview.windows else None
        if not window:
            return {"success": False, "error": "No active window"}

        file_types = ('Markdown Files (*.md)', 'All files (*.*)')
        save_filename = os.path.basename(self.app.current_filepath) if self.app.current_filepath else "document.md"
        result = window.create_file_dialog(webview.SAVE_DIALOG, file_types=file_types, save_filename=save_filename)
        if result:
            filepath = result if isinstance(result, str) else result[0]
            self.app.current_filepath = filepath
            return self.save_file(content)
        return {"success": False, "cancelled": True}

    def export_html_dialog(self) -> Dict[str, Any]:
        """Triggers Save As dialog for standalone HTML export."""
        window = webview.windows[0] if webview.windows else None
        if not window:
            return {"success": False, "error": "No active window"}

        default_name = "exported_document.html"
        if self.app.current_filepath:
            base = os.path.splitext(os.path.basename(self.app.current_filepath))[0]
            default_name = f"{base}.html"

        file_types = ('HTML Files (*.html;*.htm)', 'All files (*.*)')
        result = window.create_file_dialog(webview.SAVE_DIALOG, file_types=file_types, save_filename=default_name)
        if result:
            filepath = result if isinstance(result, str) else result[0]
            try:
                # Read latest markdown
                current_md = self.app.get_current_markdown()
                res = export_to_html(
                    markdown_text=current_md,
                    output_path=filepath,
                    theme=self.app.session.config.get("theme", "github_dark"),
                )
                return res
            except Exception as e:
                return {"success": False, "error": str(e)}
        return {"success": False, "cancelled": True}

    def load_file_from_drop(self, filename: str, content: str) -> Dict[str, Any]:
        """Handles drag-and-drop file imports."""
        self.app.current_filepath = os.path.abspath(filename)
        self.app.current_md = content
        res = self.renderer.render(content)
        res["success"] = True
        res["filename"] = filename
        res["markdown"] = content
        return res

    def set_theme(self, theme_name: str):
        """Persists theme change in session config."""
        self.app.session.config["theme"] = theme_name
        self.app.session.save()

    def get_recent_files(self) -> List[str]:
        return self.app.session.get_recent_files()


class MarkViewApp:
    """Master Desktop GUI Application using pywebview."""

    def __init__(self, initial_file: Optional[str] = None):
        self.session = get_session()
        self.renderer = MarkdownRenderer()
        self.current_filepath: Optional[str] = None
        self.current_md: str = ""
        self.api = MarkViewJsApi(self)

        # Determine target file
        target = initial_file or self.session.config.get("last_file")
        if not target or not os.path.exists(target):
            sample_candidate = os.path.join(os.path.dirname(__file__), "sample.md")
            if os.path.exists(sample_candidate):
                target = sample_candidate

        if target and os.path.exists(target):
            self.current_filepath = os.path.abspath(target)
            with open(self.current_filepath, "r", encoding="utf-8") as f:
                self.current_md = f.read()
            self.session.add_recent_file(self.current_filepath)
        else:
            self.current_filepath = "untitled.md"
            self.current_md = "# Welcome to MarkView Pro Ultra\n\nStart typing your Markdown here..."

    def get_current_markdown(self) -> str:
        return self.current_md

    def load_file_content(self, filepath: str) -> Dict[str, Any]:
        abs_path = os.path.abspath(filepath)
        try:
            with open(abs_path, "r", encoding="utf-8") as f:
                content = f.read()
            self.current_filepath = abs_path
            self.current_md = content
            self.session.add_recent_file(abs_path)
            res = self.renderer.render(content)
            res["success"] = True
            res["filename"] = os.path.basename(abs_path)
            res["markdown"] = content
            return res
        except Exception as e:
            return {"success": False, "error": str(e)}

    def run(self):
        """Constructs HTML and launches the native pywebview window."""
        rendered = self.renderer.render(self.current_md)
        active_theme = self.session.config.get("theme", "github_dark")
        active_view = self.session.config.get("view_mode", "reader")

        initial_html = get_viewer_html(
            initial_md=self.current_md,
            rendered_data=rendered,
            file_path=self.current_filepath,
            is_standalone_export=False,
            theme=active_theme,
            view_mode=active_view,
        )

        title = f"MarkView Pro Ultra - {os.path.basename(self.current_filepath)}"
        window = webview.create_window(
            title=title,
            html=initial_html,
            js_api=self.api,
            width=1280,
            height=850,
            min_size=(760, 500),
            background_color="#0d1117"
        )

        # Launch native WebView2 window
        webview.start(debug=False)


def main():
    target_file = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else None
    app = MarkViewApp(initial_file=target_file)
    app.run()


if __name__ == "__main__":
    main()
