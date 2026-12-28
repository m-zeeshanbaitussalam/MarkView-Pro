"""
MarkView Pro Ultra - Standalone Styled HTML Exporter
Exports Markdown documents into 100% self-contained, offline-capable HTML documents
with embedded KaTeX math, Mermaid diagrams, GitHub alerts, code highlighting, and themes.
"""
import os
from typing import Optional, Dict, Any
from html_renderer import MarkdownRenderer
from viewer_template import get_viewer_html


def export_to_html(
    markdown_text: str,
    output_path: str,
    title: Optional[str] = None,
    theme: str = "github_dark",
    view_mode: str = "reader",
) -> Dict[str, Any]:
    """
    Renders raw Markdown and writes a standalone HTML file.
    """
    renderer = MarkdownRenderer()
    rendered = renderer.render(markdown_text)
    if title:
        rendered["title"] = title

    html_content = get_viewer_html(
        initial_md=markdown_text,
        rendered_data=rendered,
        file_path=output_path,
        is_standalone_export=True,
        theme=theme,
        view_mode=view_mode,
    )

    # Ensure target directory exists
    out_dir = os.path.dirname(os.path.abspath(output_path))
    if out_dir and not os.path.exists(out_dir):
        os.makedirs(out_dir, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    return {
        "success": True,
        "filepath": os.path.abspath(output_path),
        "title": rendered["title"],
        "stats": rendered["stats"],
        "size_bytes": os.path.getsize(output_path),
    }
