"""
MarkView Pro - Modern Tkinter Rich Document Renderer (v2.0)
Renders Markdown AST nodes with Pygments IDE Syntax Highlighting, LaTeX Math, Diagrams,
Clickable links, and formatted Tables.
"""
import tkinter as tk
from tkinter import font as tkfont
import webbrowser
from typing import Dict, Any, List, Optional
from parser import (
    MarkdownDocument, HeadingNode, ParagraphNode, CodeBlockNode,
    BlockquoteNode, ListNode, TableNode, ThematicBreakNode,
    MathBlockNode, DiagramNode, InlineSpan
)
from themes import THEMES

try:
    import pygments
    from pygments.lexers import get_lexer_by_name, TextLexer
    from pygments.token import Token
    PYGMENTS_AVAILABLE = True
except ImportError:
    PYGMENTS_AVAILABLE = False


class GUIRenderer:
    """Renders parsed Markdown AST into a Tkinter Text widget."""

    def __init__(self, text_widget: tk.Text, theme_name: str = "github_dark", base_font_size: int = 12):
        self.text_widget = text_widget
        self.theme_name = theme_name
        self.base_font_size = base_font_size
        self.theme = THEMES.get(theme_name, THEMES["github_dark"])
        self.heading_marks: Dict[int, str] = {}  # node_index -> mark_name
        self._setup_tags()

    def set_theme(self, theme_name: str):
        self.theme_name = theme_name
        self.theme = THEMES.get(theme_name, THEMES["github_dark"])
        self._setup_tags()

    def set_zoom(self, font_size: int):
        self.base_font_size = max(8, min(32, font_size))
        self._setup_tags()

    def _setup_tags(self):
        w = self.text_widget
        th = self.theme
        sz = self.base_font_size

        # Fonts
        font_family = "Segoe UI"
        mono_family = "Consolas"

        f_normal = tkfont.Font(family=font_family, size=sz)
        f_bold = tkfont.Font(family=font_family, size=sz, weight="bold")
        f_italic = tkfont.Font(family=font_family, size=sz, slant="italic")
        f_bold_italic = tkfont.Font(family=font_family, size=sz, weight="bold", slant="italic")
        f_strike = tkfont.Font(family=font_family, size=sz, overstrike=True)
        f_code = tkfont.Font(family=mono_family, size=max(8, sz - 1))
        f_code_block = tkfont.Font(family=mono_family, size=max(8, sz - 1))
        f_math_display = tkfont.Font(family="Cambria Math, Segoe UI Symbol, Cambria, serif", size=int(sz * 1.25))

        # Headings fonts
        f_h1 = tkfont.Font(family=font_family, size=int(sz * 1.85), weight="bold")
        f_h2 = tkfont.Font(family=font_family, size=int(sz * 1.50), weight="bold")
        f_h3 = tkfont.Font(family=font_family, size=int(sz * 1.28), weight="bold")
        f_h4 = tkfont.Font(family=font_family, size=int(sz * 1.12), weight="bold")
        f_h5 = tkfont.Font(family=font_family, size=sz, weight="bold")
        f_h6 = tkfont.Font(family=font_family, size=max(8, sz - 1), weight="bold")

        # Base text configuration
        w.configure(
            bg=th["bg"],
            fg=th["fg"],
            insertbackground=th["fg"],
            selectbackground=th["selection_bg"],
            font=f_normal,
            padx=25,
            pady=20,
            spacing1=2,
            spacing2=3,
            spacing3=4,
            wrap="word",
        )

        # Basic text tags
        w.tag_configure("normal", font=f_normal, foreground=th["fg"])
        w.tag_configure("bold", font=f_bold, foreground=th["fg"])
        w.tag_configure("italic", font=f_italic, foreground=th["fg"])
        w.tag_configure("bold_italic", font=f_bold_italic, foreground=th["fg"])
        w.tag_configure("strike", font=f_strike, foreground=th["quote_fg"])
        w.tag_configure("code_inline", font=f_code, background=th["code_bg"], foreground=th["code_fg"])
        w.tag_configure("link", font=f_normal, foreground=th["link"], underline=True)
        w.tag_configure("math_inline", font=f_code, background=th["math_bg"], foreground=th["math_fg"])

        # Heading tags
        w.tag_configure("h1", font=f_h1, foreground=th["header_fg"], spacing1=18, spacing3=8)
        w.tag_configure("h2", font=f_h2, foreground=th["header_fg"], spacing1=14, spacing3=6)
        w.tag_configure("h3", font=f_h3, foreground=th["header_fg"], spacing1=10, spacing3=4)
        w.tag_configure("h4", font=f_h4, foreground=th["header_fg"], spacing1=8, spacing3=2)
        w.tag_configure("h5", font=f_h5, foreground=th["header_fg"], spacing1=6, spacing3=2)
        w.tag_configure("h6", font=f_h6, foreground=th["sidebar_fg"], spacing1=4, spacing3=2)

        # Code block & Syntax Highlighting Tags
        w.tag_configure("code_block", font=f_code_block, background=th["code_bg"], foreground=th["code_fg"], lmargin1=15, lmargin2=15)
        w.tag_configure("code_header", font=f_code, background=th["sidebar_bg"], foreground=th["sidebar_fg"], lmargin1=15, lmargin2=15)
        w.tag_configure("syntax_kw", font=f_code_block, foreground=th.get("syntax_keyword", "#ff7b72"), background=th["code_bg"])
        w.tag_configure("syntax_str", font=f_code_block, foreground=th.get("syntax_string", "#a5d6ff"), background=th["code_bg"])
        w.tag_configure("syntax_com", font=f_code_block, foreground=th.get("syntax_comment", "#8b949e"), background=th["code_bg"])
        w.tag_configure("syntax_num", font=f_code_block, foreground=th.get("syntax_number", "#79c0ff"), background=th["code_bg"])
        w.tag_configure("syntax_fn", font=f_code_block, foreground=th.get("syntax_fn", "#d2a8ff"), background=th["code_bg"])
        w.tag_configure("syntax_type", font=f_code_block, foreground=th.get("syntax_type", "#ffa657"), background=th["code_bg"])
        w.tag_configure("syntax_op", font=f_code_block, foreground=th.get("syntax_operator", "#ff7b72"), background=th["code_bg"])

        # Math Display Block
        w.tag_configure("math_display", font=f_math_display, foreground=th["math_fg"], background=th["math_bg"], justify="center", spacing1=10, spacing3=10)
        w.tag_configure("math_header", font=f_code, foreground=th["sidebar_fg"], background=th["sidebar_bg"], lmargin1=15, lmargin2=15)

        # Blockquotes & Alerts
        w.tag_configure("quote", font=f_italic, foreground=th["quote_fg"], lmargin1=20, lmargin2=20, background=th["quote_bg"])
        w.tag_configure("alert_note", font=f_normal, foreground=th["alert_note"], lmargin1=20, lmargin2=20, background=th["code_bg"])
        w.tag_configure("alert_tip", font=f_normal, foreground=th["alert_tip"], lmargin1=20, lmargin2=20, background=th["code_bg"])
        w.tag_configure("alert_important", font=f_normal, foreground=th["alert_important"], lmargin1=20, lmargin2=20, background=th["code_bg"])
        w.tag_configure("alert_warning", font=f_normal, foreground=th["alert_warning"], lmargin1=20, lmargin2=20, background=th["code_bg"])
        w.tag_configure("alert_caution", font=f_normal, foreground=th["alert_caution"], lmargin1=20, lmargin2=20, background=th["code_bg"])

        # Lists & Tables
        w.tag_configure("list_bullet", font=f_bold, foreground=th["link"])
        w.tag_configure("table_header", font=f_bold, background=th["table_header_bg"], foreground=th["header_fg"])
        w.tag_configure("table_row", font=f_code, foreground=th["fg"])
        w.tag_configure("hr", foreground=th["hr_color"])

        # Search Highlighting
        w.tag_configure("search_match", background=th["highlight"], foreground=th["highlight_fg"])
        w.tag_configure("search_active", background="#ff5500", foreground="#ffffff")

        # Bind link click handler
        w.tag_bind("link", "<Button-1>", self._on_link_click)
        w.tag_bind("link", "<Enter>", lambda e: w.config(cursor="hand2"))
        w.tag_bind("link", "<Leave>", lambda e: w.config(cursor=""))

    def _on_link_click(self, event):
        w = self.text_widget
        index = w.index(f"@{event.x},{event.y}")
        tags = w.tag_names(index)
        for tag in tags:
            if tag.startswith("link_url:"):
                url = tag[len("link_url:"):]
                try:
                    webbrowser.open(url)
                except Exception as e:
                    print(f"[MarkView] Failed to open URL {url}: {e}")
                break

    def render_document(self, doc: MarkdownDocument):
        """Renders all parsed AST nodes into the text widget."""
        w = self.text_widget
        w.config(state="normal")
        w.delete("1.0", tk.END)
        self.heading_marks.clear()

        for idx, node in enumerate(doc.nodes):
            if isinstance(node, HeadingNode):
                self._render_heading(node, idx)
            elif isinstance(node, ParagraphNode):
                self._render_paragraph(node)
            elif isinstance(node, MathBlockNode):
                self._render_math_block(node)
            elif isinstance(node, DiagramNode):
                self._render_diagram_block(node)
            elif isinstance(node, CodeBlockNode):
                self._render_code_block(node)
            elif isinstance(node, BlockquoteNode):
                self._render_blockquote(node)
            elif isinstance(node, ListNode):
                self._render_list(node)
            elif isinstance(node, TableNode):
                self._render_table(node)
            elif isinstance(node, ThematicBreakNode):
                self._render_hr()

        w.config(state="disabled")

    def _insert_spans(self, spans: List[InlineSpan], base_tag: str = "normal"):
        w = self.text_widget
        for span in spans:
            tags = [base_tag]
            if span.type == "bold":
                tags.append("bold")
            elif span.type == "italic":
                tags.append("italic")
            elif span.type == "bold_italic":
                tags.append("bold_italic")
            elif span.type == "strike":
                tags.append("strike")
            elif span.type == "code":
                tags.append("code_inline")
            elif span.type == "math":
                tags.append("math_inline")
            elif span.type == "link":
                tags.append("link")
                url_tag = f"link_url:{span.url}"
                tags.append(url_tag)
                w.tag_bind(url_tag, "<Button-1>", self._on_link_click)

            w.insert(tk.END, span.text, tuple(tags))

    def _render_heading(self, node: HeadingNode, node_idx: int):
        w = self.text_widget
        mark_name = f"heading_{node_idx}"
        w.mark_set(mark_name, w.index(tk.END))
        w.mark_gravity(mark_name, tk.LEFT)
        self.heading_marks[node_idx] = mark_name

        tag_name = f"h{min(6, node.level)}"
        self._insert_spans(node.spans, base_tag=tag_name)
        w.insert(tk.END, "\n", (tag_name,))

        # Add divider under H1 and H2
        if node.level in (1, 2):
            w.insert(tk.END, "─" * 45 + "\n", ("hr",))

    def _render_paragraph(self, node: ParagraphNode):
        w = self.text_widget
        self._insert_spans(node.spans, base_tag="normal")
        w.insert(tk.END, "\n\n", ("normal",))

    def _render_math_block(self, node: MathBlockNode):
        w = self.text_widget
        header = " ╭─ [ FORMULA ] " + "─" * 45 + "\n"
        w.insert(tk.END, header, ("math_header",))
        
        # Centered formula
        w.insert(tk.END, f"  {node.formatted}  \n", ("math_display",))

        footer = " ╰" + "─" * 58 + "\n\n"
        w.insert(tk.END, footer, ("math_header",))

    def _render_diagram_block(self, node: DiagramNode):
        w = self.text_widget
        header = f" ╭─ [ DIAGRAM: {node.diagram_type.upper()} ] " + "─" * 36 + "\n"
        w.insert(tk.END, header, ("code_header",))

        for line in node.code.splitlines():
            # Format arrows
            arrow_line = line.replace("-->", " ──▶ ").replace("---", " ──── ")
            w.insert(tk.END, f"   {arrow_line}\n", ("code_block",))

        footer = " ╰" + "─" * 56 + "\n\n"
        w.insert(tk.END, footer, ("code_header",))

    def _render_code_block(self, node: CodeBlockNode):
        w = self.text_widget
        lang_str = (node.language.upper() if node.language else "CODE")
        
        # Header banner
        header_text = f" ╭─ [ {lang_str} ] " + "─" * 40 + "\n"
        w.insert(tk.END, header_text, ("code_header",))

        # Check if Pygments syntax highlighting is available
        if PYGMENTS_AVAILABLE and node.language:
            try:
                lexer = get_lexer_by_name(node.language, stripall=True)
            except Exception:
                lexer = TextLexer()

            tokens = pygments.lex(node.code, lexer)
            for token_type, token_val in tokens:
                tag = "code_block"
                if token_type in Token.Keyword:
                    tag = "syntax_kw"
                elif token_type in Token.String:
                    tag = "syntax_str"
                elif token_type in Token.Comment:
                    tag = "syntax_com"
                elif token_type in Token.Number:
                    tag = "syntax_num"
                elif token_type in Token.Name.Function:
                    tag = "syntax_fn"
                elif token_type in Token.Name.Class or token_type in Token.Keyword.Type:
                    tag = "syntax_type"
                elif token_type in Token.Operator:
                    tag = "syntax_op"

                w.insert(tk.END, token_val, (tag, "code_block"))
            w.insert(tk.END, "\n")
        else:
            # Fallback plain code block
            code_body = node.code.rstrip() + "\n"
            w.insert(tk.END, code_body, ("code_block",))

        footer_text = " ╰" + "─" * 52 + "\n\n"
        w.insert(tk.END, footer_text, ("code_header",))

    def _render_blockquote(self, node: BlockquoteNode):
        w = self.text_widget
        if node.alert_type:
            tag_name = f"alert_{node.alert_type.lower()}"
            icons = {
                "NOTE": "ℹ NOTE",
                "TIP": "💡 TIP",
                "IMPORTANT": "⚡ IMPORTANT",
                "WARNING": "⚠ WARNING",
                "CAUTION": "🛑 CAUTION",
            }
            label = icons.get(node.alert_type, node.alert_type)
            w.insert(tk.END, f" ▎ {label}\n", (tag_name, "bold"))
            for line in node.lines:
                w.insert(tk.END, f" ▎ {line}\n", (tag_name,))
            w.insert(tk.END, "\n")
        else:
            for line in node.lines:
                w.insert(tk.END, f" ▎ {line}\n", ("quote",))
            w.insert(tk.END, "\n")

    def _render_list(self, node: ListNode):
        w = self.text_widget
        for idx, item in enumerate(node.items, 1):
            indent_spaces = "   " * item.level
            w.insert(tk.END, indent_spaces, ("normal",))

            if item.is_task:
                chk = " ☑ " if item.checked else " ☐ "
                w.insert(tk.END, chk, ("list_bullet",))
            elif node.ordered:
                w.insert(tk.END, f" {idx}. ", ("list_bullet",))
            else:
                bullet = " • " if item.level == 0 else " ⁃ "
                w.insert(tk.END, bullet, ("list_bullet",))

            self._insert_spans(item.spans, base_tag="normal")
            w.insert(tk.END, "\n", ("normal",))
        w.insert(tk.END, "\n")

    def _render_table(self, node: TableNode):
        w = self.text_widget
        num_cols = len(node.headers)
        col_widths = [0] * num_cols

        for col_idx, h in enumerate(node.headers):
            txt = "".join(s.text for s in h)
            col_widths[col_idx] = max(col_widths[col_idx], len(txt))

        for row in node.rows:
            for col_idx, cell in enumerate(row):
                if col_idx < num_cols:
                    txt = "".join(s.text for s in cell)
                    col_widths[col_idx] = max(col_widths[col_idx], len(txt))

        col_widths = [max(6, width + 3) for width in col_widths]

        # Top border
        top_str = " ┌" + "┬".join("─" * cw for cw in col_widths) + "┐\n"
        w.insert(tk.END, top_str, ("table_row",))

        # Headers
        h_cells = []
        for col_idx, h in enumerate(node.headers):
            txt = "".join(s.text for s in h)
            cw = col_widths[col_idx]
            h_cells.append(txt.center(cw))
        w.insert(tk.END, " │" + "│".join(h_cells) + "│\n", ("table_header",))

        # Divider
        div_str = " ├" + "┼".join("─" * cw for cw in col_widths) + "┤\n"
        w.insert(tk.END, div_str, ("table_row",))

        # Rows
        for row in node.rows:
            r_cells = []
            for col_idx, cell in enumerate(row):
                if col_idx < num_cols:
                    txt = "".join(s.text for s in cell)
                    cw = col_widths[col_idx]
                    align = node.alignments[col_idx] if col_idx < len(node.alignments) else "left"
                    pad = cw - len(txt)
                    if align == "center":
                        lp = pad // 2
                        rp = pad - lp
                        r_cells.append(" " * lp + txt + " " * rp)
                    elif align == "right":
                        r_cells.append(" " * (pad - 1) + txt + " ")
                    else:
                        r_cells.append(" " + txt + " " * (pad - 1))
            w.insert(tk.END, " │" + "│".join(r_cells) + "│\n", ("table_row",))

        # Bottom
        bot_str = " └" + "┴".join("─" * cw for cw in col_widths) + "┘\n\n"
        w.insert(tk.END, bot_str, ("table_row",))

    def _render_hr(self):
        w = self.text_widget
        w.insert(tk.END, "═" * 56 + "\n\n", ("hr",))
