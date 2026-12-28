"""
MarkView Pro Ultra - Modern High-Fidelity Markdown to HTML Engine
Supports GitHub Flavored Markdown (GFM), KaTeX Math, Mermaid Diagrams,
GitHub Alerts, Interactive Task Lists, Syntax Highlighting, and Table of Contents.
"""
import re
import html
from typing import Dict, Any, List, Tuple, Optional
import markdown


ALERT_CONFIG = {
    "NOTE": {
        "class": "markdown-alert-note",
        "title": "Note",
        "color": "#1f6feb",
        "icon": '<svg class="octicon" viewBox="0 0 16 16" width="16" height="16"><path fill="currentColor" d="M0 8a8 8 0 1 1 16 0A8 8 0 0 1 0 8Zm8-6.5a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13ZM6.5 7.75A.75.75 0 0 1 7.25 7h1a.75.75 0 0 1 .75.75v2.75h.25a.75.75 0 0 1 0 1.5h-2.5a.75.75 0 0 1 0-1.5h.25v-2h-.25a.75.75 0 0 1-.75-.75ZM8 6a1 1 0 1 1 0-2 1 1 0 0 1 0 2Z"></path></svg>',
    },
    "TIP": {
        "class": "markdown-alert-tip",
        "title": "Tip",
        "color": "#238636",
        "icon": '<svg class="octicon" viewBox="0 0 16 16" width="16" height="16"><path fill="currentColor" d="M8 1.5c-2.363 0-4 1.69-4 3.75 0 .761.233 1.574.812 2.37A6.48 6.48 0 0 0 6 10.5v1.25c0 .414.336.75.75.75h2.5a.75.75 0 0 0 .75-.75V10.5c.34-.84.708-1.58 1.188-2.38.579-.796.812-1.609.812-2.37 0-2.06-1.637-3.75-4-3.75ZM6 13.5a.75.75 0 0 0 0 1.5h4a.75.75 0 0 0 0-1.5H6Z"></path></svg>',
    },
    "IMPORTANT": {
        "class": "markdown-alert-important",
        "title": "Important",
        "color": "#8957e5",
        "icon": '<svg class="octicon" viewBox="0 0 16 16" width="16" height="16"><path fill="currentColor" d="M0 1.75C0 .784.784 0 1.75 0h12.5C15.216 0 16 .784 16 1.75v12.5A1.75 1.75 0 0 1 14.25 16H1.75A1.75 1.75 0 0 1 0 14.25ZM8.75 4a.75.75 0 0 0-1.5 0v5a.75.75 0 0 0 1.5 0ZM8 12a1 1 0 1 0 0-2 1 1 0 0 0 0 2Z"></path></svg>',
    },
    "WARNING": {
        "class": "markdown-alert-warning",
        "title": "Warning",
        "color": "#d29922",
        "icon": '<svg class="octicon" viewBox="0 0 16 16" width="16" height="16"><path fill="currentColor" d="M6.457 1.047c.659-1.234 2.427-1.234 3.086 0l6.082 11.378A1.75 1.75 0 0 1 14.082 15H1.918a1.75 1.75 0 0 1-1.543-2.575Zm1.763.707a.25.25 0 0 0-.44 0L1.698 13.132a.25.25 0 0 0 .22.368h12.164a.25.25 0 0 0 .22-.368Zm.53 3.996v2.5a.75.75 0 0 1-1.5 0v-2.5a.75.75 0 0 1 1.5 0ZM9 11a1 1 0 1 1-2 0 1 1 0 0 1 2 0Z"></path></svg>',
    },
    "CAUTION": {
        "class": "markdown-alert-caution",
        "title": "Caution",
        "color": "#f85149",
        "icon": '<svg class="octicon" viewBox="0 0 16 16" width="16" height="16"><path fill="currentColor" d="M4.47.047A1.75 1.75 0 0 1 5.707 0h4.586c.464 0 .909.184 1.237.513l4.957 4.957c.329.328.513.773.513 1.237v4.586c0 .464-.184.909-.513 1.237l-4.957 4.957a1.75 1.75 0 0 1-1.237.513H5.707a1.75 1.75 0 0 1-1.237-.513L-.487 12.53A1.75 1.75 0 0 1-1 11.293V6.707c0-.464.184-.909.513-1.237L4.47.047ZM8 4a.75.75 0 0 0-.75.75v3.5a.75.75 0 0 0 1.5 0v-3.5A.75.75 0 0 0 8 4Zm0 8a1 1 0 1 0 0-2 1 1 0 0 0 0 2Z"></path></svg>',
    },
}


class MarkdownRenderer:
    """Processes Markdown into structured, fully-styled HTML with KaTeX and Mermaid support."""

    def __init__(self):
        self.md = markdown.Markdown(
            extensions=[
                "tables",
                "fenced_code",
                "attr_list",
                "def_list",
                "abbr",
                "sane_lists",
            ]
        )

    def render(self, md_text: str) -> Dict[str, Any]:
        """
        Renders markdown text into an HTML fragment, extracting TOC and statistics.
        Returns:
            {
                "html": rendered_body_html,
                "toc": [ {"level": int, "title": str, "slug": str}, ... ],
                "stats": { ... },
                "title": str
            }
        """
        raw_text = md_text or ""
        math_blocks: List[str] = []
        math_inlines: List[str] = []
        mermaid_blocks: List[Tuple[str, str]] = []  # (block_id, code)

        # 1. Pre-process Display Math ($$ ... $$)
        def replace_math_block(match):
            idx = len(math_blocks)
            content = match.group(1).strip()
            math_blocks.append(content)
            return f"\n\n@@MATH_BLOCK_{idx}@@\n\n"

        text = re.sub(r'(?s)\$\$(.*?)\$\$', replace_math_block, raw_text)

        # 2. Pre-process Mermaid Blocks (```mermaid ... ```)
        def replace_mermaid(match):
            idx = len(mermaid_blocks)
            block_id = f"mermaid-block-{idx}"
            raw_code = match.group(1).strip()
            norm_code = self._normalize_mermaid(raw_code)
            mermaid_blocks.append((block_id, norm_code))
            return f"\n\n@@MERMAID_BLOCK_{idx}@@\n\n"

        text = re.sub(r'(?s)```mermaid\s*\n(.*?)\n```', replace_mermaid, text)

        # 3. Pre-process Inline Math ($...$)
        def replace_math_inline(match):
            idx = len(math_inlines)
            content = match.group(1).strip()
            math_inlines.append(content)
            return f"@@MATH_INLINE_{idx}@@"

        # Match single dollar math avoiding escaped dollars (\$):
        text = re.sub(r'(?<!\\)\$(?!\$)([^\$\n]+?)(?<!\\)\$', replace_math_inline, text)

        # 4. Pre-process GitHub Alerts
        # > [!NOTE]
        # > Content lines...
        text = self._preprocess_github_alerts(text)

        # 5. Extract Headings and TOC before/alongside rendering
        headings = self._extract_headings(text)
        doc_title = headings[0]["title"] if headings else "Untitled Document"

        # 6. Render through Python Markdown engine
        self.md.reset()
        rendered_html = self.md.convert(text)

        # 7. Post-process Headings with Anchor IDs
        rendered_html = self._add_heading_anchors(rendered_html, headings)

        # 8. Post-process Code Blocks (Wrap with header, language badge, copy button)
        rendered_html = self._enhance_code_blocks(rendered_html)

        # 9. Post-process Task Lists (- [ ] and - [x])
        rendered_html = self._enhance_task_lists(rendered_html)

        # 10. Post-process Tables (Wrap with responsive container)
        rendered_html = self._enhance_tables(rendered_html)

        # 11. Re-insert Display Math
        for idx, math_content in enumerate(math_blocks):
            escaped_tex = html.escape(math_content)
            math_html = (
                f'<div class="katex-block-container">'
                f'  <div class="katex-block-header">📐 FORMULA</div>'
                f'  <div class="katex-display" data-tex="{escaped_tex}"></div>'
                f'</div>'
            )
            placeholder = f"@@MATH_BLOCK_{idx}@@"
            # It might be wrapped in <p> tag by markdown
            rendered_html = re.sub(rf'<p>\s*{placeholder}\s*</p>', lambda m, rep=math_html: rep, rendered_html)
            rendered_html = rendered_html.replace(placeholder, math_html)

        # 12. Re-insert Inline Math
        for idx, math_content in enumerate(math_inlines):
            escaped_tex = html.escape(math_content)
            math_html = f'<span class="katex-inline" data-tex="{escaped_tex}"></span>'
            placeholder = f"@@MATH_INLINE_{idx}@@"
            rendered_html = rendered_html.replace(placeholder, math_html)

        # 13. Re-insert Mermaid Blocks
        for idx, (block_id, code) in enumerate(mermaid_blocks):
            escaped_code = html.escape(code)
            mermaid_html = (
                f'<div class="mermaid-container" id="{block_id}">'
                f'  <div class="mermaid-header">'
                f'    <div class="mermaid-title">'
                f'      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M9 21V9"/></svg>'
                f'      <span>Workflow Diagram</span>'
                f'    </div>'
                f'    <button class="btn-copy-mermaid" onclick="copyMermaidSource(\'{block_id}\')" title="Copy Diagram Code">Source</button>'
                f'  </div>'
                f'  <div class="mermaid-scroll-wrap">'
                f'    <pre class="mermaid">{escaped_code}</pre>'
                f'  </div>'
                f'  <pre class="mermaid-raw" style="display:none;">{escaped_code}</pre>'
                f'</div>'
            )
            placeholder = f"@@MERMAID_BLOCK_{idx}@@"
            rendered_html = re.sub(rf'<p>\s*{placeholder}\s*</p>', lambda m, rep=mermaid_html: rep, rendered_html)
            rendered_html = rendered_html.replace(placeholder, mermaid_html)

        # 14. Compute Stats
        words = len(raw_text.split())
        chars = len(raw_text)
        lines = len(raw_text.splitlines())
        read_time = max(1, round(words / 200.0))
        stats = {
            "words": words,
            "characters": chars,
            "lines": lines,
            "headings": len(headings),
            "math_count": len(math_blocks) + len(math_inlines),
            "diagram_count": len(mermaid_blocks),
            "read_time_minutes": read_time,
        }

        return {
            "html": rendered_html,
            "toc": headings,
            "stats": stats,
            "title": doc_title,
        }

    def _preprocess_github_alerts(self, text: str) -> str:
        """
        Converts GitHub alert syntax:
        > [!NOTE]
        > Message
        Into custom markdown markers or HTML alert callouts.
        """
        lines = text.split("\n")
        new_lines: List[str] = []
        i = 0
        n = len(lines)

        while i < n:
            line = lines[i]
            # Match > [!NOTE], > [!TIP], etc.
            alert_match = re.match(r'^\s*>\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*$', line, re.IGNORECASE)
            if alert_match:
                alert_type = alert_match.group(1).upper()
                cfg = ALERT_CONFIG.get(alert_type, ALERT_CONFIG["NOTE"])
                alert_lines = []
                i += 1
                while i < n:
                    curr = lines[i]
                    if curr.strip().startswith(">"):
                        # Strip leading >
                        content_line = re.sub(r'^\s*>\s?', '', curr)
                        # Check if another alert starts right here
                        if re.match(r'^\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*$', content_line, re.IGNORECASE):
                            break
                        alert_lines.append(content_line)
                        i += 1
                    else:
                        break

                body_markdown = "\n".join(alert_lines).strip()
                # Use placeholder or directly formatted alert
                alert_html = (
                    f'\n\n<div class="markdown-alert {cfg["class"]}">'
                    f'  <div class="markdown-alert-title">'
                    f'    {cfg["icon"]}'
                    f'    <span>{cfg["title"]}</span>'
                    f'  </div>'
                    f'  <div class="markdown-alert-body">'
                    f'    {markdown.markdown(body_markdown)}'
                    f'  </div>'
                    f'</div>\n\n'
                )
                new_lines.append(alert_html)
                continue
            else:
                new_lines.append(line)
                i += 1

        return "\n".join(new_lines)

    def _extract_headings(self, text: str) -> List[Dict[str, Any]]:
        """Extracts hierarchy of headings from markdown text."""
        headings = []
        slug_counts: Dict[str, int] = {}

        for line in text.splitlines():
            m = re.match(r'^(#{1,6})\s+(.+)$', line.strip())
            if m:
                level = len(m.group(1))
                title = m.group(2).strip()
                # Clean markdown characters from title
                clean_title = re.sub(r'[*_`~]', '', title)
                # Create slug
                slug = re.sub(r'[^a-zA-Z0-9\-_ ]', '', clean_title).strip().lower().replace(' ', '-')
                if not slug:
                    slug = f"heading-{len(headings) + 1}"
                if slug in slug_counts:
                    slug_counts[slug] += 1
                    slug = f"{slug}-{slug_counts[slug]}"
                else:
                    slug_counts[slug] = 0

                headings.append({
                    "level": level,
                    "title": clean_title,
                    "slug": slug,
                    "raw_title": title,
                })
        return headings

    def _add_heading_anchors(self, html_text: str, headings: List[Dict[str, Any]]) -> str:
        """Injects id attributes and anchor links into rendered headings."""
        h_idx = 0
        def replace_h(match):
            nonlocal h_idx
            tag = match.group(1)
            content = match.group(2)
            if h_idx < len(headings):
                slug = headings[h_idx]["slug"]
                h_idx += 1
                return f'<{tag} id="{slug}" class="heading-anchor-wrap">{content}<a href="#{slug}" class="heading-anchor">#</a></{tag}>'
            return match.group(0)

        return re.sub(r'<(h[1-6])>(.*?)</\1>', replace_h, html_text)

    def _enhance_code_blocks(self, html_text: str) -> str:
        """Wraps <pre><code class="language-..."> with copy button and language badge."""
        def replace_code(match):
            lang_attr = match.group(1) or ""
            code_content = match.group(2)
            lang = "code"
            if "language-" in lang_attr:
                m = re.search(r'language-([a-zA-Z0-9_\-\+]+)', lang_attr)
                if m:
                    lang = m.group(1)

            display_lang = lang.upper() if lang not in ("code", "text") else "CODE"

            return (
                f'<div class="code-block-wrapper">'
                f'  <div class="code-block-header">'
                f'    <span class="code-lang-badge">{display_lang}</span>'
                f'    <button class="btn-copy-code" onclick="copyCodeSnippet(this)">'
                f'      <svg class="copy-icon" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path></svg>'
                f'      <span>Copy</span>'
                f'    </button>'
                f'  </div>'
                f'  <pre><code class="{lang_attr} hljs">{code_content}</code></pre>'
                f'</div>'
            )

        return re.sub(r'<pre><code([^>]*)>(.*?)</code></pre>', replace_code, html_text, flags=re.DOTALL)

    def _enhance_task_lists(self, html_text: str) -> str:
        """Transforms <li>[ ] and <li>[x] into styled interactive task lists."""
        def replace_task(match):
            is_checked = match.group(1).lower() == 'x'
            content = match.group(2)
            checked_attr = "checked" if is_checked else ""
            checked_class = "task-checked" if is_checked else ""
            return (
                f'<li class="task-list-item {checked_class}">'
                f'  <input type="checkbox" class="task-checkbox" {checked_attr} disabled />'
                f'  <span class="task-content">{content}</span>'
                f'</li>'
            )

        return re.sub(r'<li>\[([ xX])\]\s*(.*?)</li>', replace_task, html_text)

    def _enhance_tables(self, html_text: str) -> str:
        """Wraps tables with responsive overflow containers."""
        return re.sub(r'(<table>.*?</table>)', r'<div class="table-responsive">\1</div>', html_text, flags=re.DOTALL)

    def _normalize_mermaid(self, code: str) -> str:
        """
        Ensures diagram has a valid starter (e.g. graph TD)
        and normalizes shorthand bare bracket nodes [Label] into node_id[\"Label\"].
        """
        lines = code.strip().splitlines()
        if not lines:
            return "graph TD"

        DIAGRAM_STARTERS = (
            "graph ", "graph\n", "flowchart ", "flowchart\n",
            "sequencediagram", "classdiagram", "statediagram", "erdiagram",
            "journey", "gantt", "pie", "gitgraph", "c4context", "mindmap", "timeline"
        )

        first_line_clean = lines[0].strip().lower()
        has_header = any(first_line_clean.startswith(s) for s in DIAGRAM_STARTERS)
        header = "" if has_header else "graph TD\n"

        node_map = {}
        node_counter = [1]

        def get_node_id(label):
            clean_label = label.strip()
            if clean_label not in node_map:
                nid = f"node{node_counter[0]}"
                node_counter[0] += 1
                node_map[clean_label] = nid
            return node_map[clean_label]

        normalized_lines = []
        for idx, line in enumerate(lines):
            if has_header and idx == 0:
                normalized_lines.append(line)
                continue

            def replace_bare_bracket(m):
                label = m.group(1)
                nid = get_node_id(label)
                return f'{nid}["{label}"]'

            # Replace bare bracket nodes that don't already have an ID
            new_line = re.sub(r'(?<![\w\"\]])\[([^\]\n]+)\]', replace_bare_bracket, line)
            normalized_lines.append(new_line)

        return header + "\n".join(normalized_lines)

