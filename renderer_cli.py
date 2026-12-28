"""
MarkView Pro - High Performance Terminal ANSI Renderer (v2.0)
Renders Markdown documents with syntax highlighting, LaTeX formulas, diagrams, and tables in console.
"""
import shutil
from typing import List
from parser import (
    MarkdownDocument, HeadingNode, ParagraphNode, CodeBlockNode,
    BlockquoteNode, ListNode, TableNode, ThematicBreakNode,
    MathBlockNode, DiagramNode, InlineSpan
)

try:
    import pygments
    from pygments.lexers import get_lexer_by_name, TextLexer
    from pygments.formatters import TerminalFormatter
    PYGMENTS_CLI_AVAILABLE = True
except ImportError:
    PYGMENTS_CLI_AVAILABLE = False

# ANSI Color Codes
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
ITALIC = "\033[3m"
UNDERLINE = "\033[4m"
STRIKE = "\033[9m"

FG_CYAN = "\033[36m"
FG_BLUE = "\033[34m"
FG_GREEN = "\033[32m"
FG_YELLOW = "\033[33m"
FG_MAGENTA = "\033[35m"
FG_RED = "\033[31m"
FG_WHITE = "\033[37m"
FG_GRAY = "\033[90m"

BG_DARK_GRAY = "\033[100m"
BG_BLUE = "\033[44m"


def render_span_ansi(span: InlineSpan) -> str:
    """Formats an inline span with terminal ANSI escape codes."""
    t = span.text
    if span.type == "bold":
        return f"{BOLD}{t}{RESET}"
    elif span.type == "italic":
        return f"{ITALIC}{t}{RESET}"
    elif span.type == "bold_italic":
        return f"{BOLD}{ITALIC}{t}{RESET}"
    elif span.type == "strike":
        return f"{STRIKE}{t}{RESET}"
    elif span.type == "code":
        return f"{BG_DARK_GRAY}{FG_YELLOW} {t} {RESET}"
    elif span.type == "math":
        return f"{FG_YELLOW}{BOLD}{t}{RESET}"
    elif span.type == "link":
        return f"{FG_CYAN}{UNDERLINE}{t}{RESET} {FG_GRAY}({span.url}){RESET}"
    elif span.type == "image":
        return f"{FG_MAGENTA}[IMAGE: {t}] ({span.url}){RESET}"
    return t


def render_spans(spans: List[InlineSpan]) -> str:
    return "".join(render_span_ansi(s) for s in spans)


class CLIRenderer:
    """Renders parsed Markdown AST into ANSI colored terminal output."""

    def __init__(self, doc: MarkdownDocument):
        self.doc = doc
        self.term_width = min(100, shutil.get_terminal_size((80, 24)).columns)

    def render(self) -> str:
        output_lines: List[str] = []

        for node in self.doc.nodes:
            if isinstance(node, HeadingNode):
                output_lines.extend(self._render_heading(node))
            elif isinstance(node, ParagraphNode):
                output_lines.append(render_spans(node.spans))
                output_lines.append("")
            elif isinstance(node, MathBlockNode):
                output_lines.extend(self._render_math_block(node))
            elif isinstance(node, DiagramNode):
                output_lines.extend(self._render_diagram_block(node))
            elif isinstance(node, CodeBlockNode):
                output_lines.extend(self._render_code_block(node))
            elif isinstance(node, BlockquoteNode):
                output_lines.extend(self._render_blockquote(node))
            elif isinstance(node, ListNode):
                output_lines.extend(self._render_list(node))
            elif isinstance(node, TableNode):
                output_lines.extend(self._render_table(node))
            elif isinstance(node, ThematicBreakNode):
                output_lines.append(f"{FG_GRAY}{'─' * self.term_width}{RESET}\n")

        return "\n".join(output_lines)

    def _render_heading(self, node: HeadingNode) -> List[str]:
        lines = []
        htext = render_spans(node.spans)
        if node.level == 1:
            bar = "═" * min(self.term_width, len(node.text) + 6)
            lines.append(f"\n{BOLD}{FG_CYAN}{bar}{RESET}")
            lines.append(f"{BOLD}{FG_CYAN}  {htext.upper()}{RESET}")
            lines.append(f"{BOLD}{FG_CYAN}{bar}{RESET}\n")
        elif node.level == 2:
            lines.append(f"\n{BOLD}{FG_BLUE}## {htext}{RESET}")
            lines.append(f"{FG_GRAY}{'─' * min(self.term_width, len(node.text) + 4)}{RESET}\n")
        elif node.level == 3:
            lines.append(f"\n{BOLD}{FG_MAGENTA}### {htext}{RESET}\n")
        else:
            lines.append(f"\n{BOLD}{FG_YELLOW}{'#' * node.level} {htext}{RESET}\n")
        return lines

    def _render_math_block(self, node: MathBlockNode) -> List[str]:
        lines = []
        header = " ╭─ [ FORMULA ] " + "─" * (self.term_width - 18) + "╮"
        lines.append(f"{FG_YELLOW}{header}{RESET}")
        lines.append(f"{FG_YELLOW}│{RESET}   {BOLD}{FG_WHITE}{node.formatted}{RESET}")
        footer = " ╰" + "─" * (self.term_width - 3) + "╯"
        lines.append(f"{FG_YELLOW}{footer}{RESET}\n")
        return lines

    def _render_diagram_block(self, node: DiagramNode) -> List[str]:
        lines = []
        header = f" ╭─ [ DIAGRAM: {node.diagram_type.upper()} ] " + "─" * (self.term_width - 24) + "╮"
        lines.append(f"{FG_CYAN}{header}{RESET}")
        for l in node.code.splitlines():
            arrow_l = l.replace("-->", " ──▶ ").replace("---", " ──── ")
            lines.append(f"{FG_CYAN}│{RESET}   {FG_WHITE}{arrow_l}{RESET}")
        footer = " ╰" + "─" * (self.term_width - 3) + "╯"
        lines.append(f"{FG_CYAN}{footer}{RESET}\n")
        return lines

    def _render_code_block(self, node: CodeBlockNode) -> List[str]:
        lines = []
        lang = node.language or "text"
        header = f" ╭─ [ {lang.upper()} ] ─"
        header += "─" * max(0, self.term_width - len(header) - 1) + "╮"
        lines.append(f"{FG_GRAY}{header}{RESET}")

        if PYGMENTS_CLI_AVAILABLE and node.language:
            try:
                lexer = get_lexer_by_name(node.language, stripall=True)
                formatter = TerminalFormatter(bg="dark")
                highlighted = pygments.highlight(node.code, lexer, formatter)
                for idx, line in enumerate(highlighted.splitlines(), 1):
                    num_str = f"{idx:3d} │ "
                    lines.append(f"{FG_GRAY}{num_str}{RESET}{line}")
            except Exception:
                for idx, line in enumerate(node.code.splitlines(), 1):
                    num_str = f"{idx:3d} │ "
                    lines.append(f"{FG_GRAY}{num_str}{RESET}{FG_YELLOW}{line}{RESET}")
        else:
            for idx, line in enumerate(node.code.splitlines(), 1):
                num_str = f"{idx:3d} │ "
                lines.append(f"{FG_GRAY}{num_str}{RESET}{FG_YELLOW}{line}{RESET}")

        footer = " ╰" + "─" * (self.term_width - 3) + "╯"
        lines.append(f"{FG_GRAY}{footer}{RESET}\n")
        return lines

    def _render_blockquote(self, node: BlockquoteNode) -> List[str]:
        lines = []
        if node.alert_type:
            alert_colors = {
                "NOTE": (FG_CYAN, "ℹ NOTE"),
                "TIP": (FG_GREEN, "💡 TIP"),
                "IMPORTANT": (FG_MAGENTA, "⚡ IMPORTANT"),
                "WARNING": (FG_YELLOW, "⚠ WARNING"),
                "CAUTION": (FG_RED, "🛑 CAUTION"),
            }
            col, label = alert_colors.get(node.alert_type, (FG_CYAN, node.alert_type))
            lines.append(f"{col}╭── [ {label} ] ─────────────────────────{RESET}")
            for l in node.lines:
                lines.append(f"{col}│{RESET}  {l}")
            lines.append(f"{col}╰──────────────────────────────────────────{RESET}\n")
        else:
            for l in node.lines:
                lines.append(f"{FG_CYAN}│{RESET} {ITALIC}{FG_GRAY}{l}{RESET}")
            lines.append("")
        return lines

    def _render_list(self, node: ListNode) -> List[str]:
        lines = []
        for idx, item in enumerate(node.items, 1):
            indent = "  " * item.level
            content = render_spans(item.spans)
            if item.is_task:
                box = f"{FG_GREEN}[✓]{RESET}" if item.checked else f"{FG_GRAY}[ ]{RESET}"
                lines.append(f"{indent}{box} {content}")
            elif node.ordered:
                lines.append(f"{indent}{FG_CYAN}{idx}.{RESET} {content}")
            else:
                bullet = f"{FG_CYAN}•{RESET}" if item.level == 0 else f"{FG_GRAY}⁃{RESET}"
                lines.append(f"{indent}{bullet} {content}")
        lines.append("")
        return lines

    def _render_table(self, node: TableNode) -> List[str]:
        lines = []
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

        col_widths = [max(4, w + 2) for w in col_widths]

        top = "┌" + "┬".join("─" * w for w in col_widths) + "┐"
        lines.append(f"{FG_GRAY}{top}{RESET}")

        h_cells = []
        for col_idx, h in enumerate(node.headers):
            txt = "".join(s.text for s in h)
            w = col_widths[col_idx]
            h_cells.append(f"{BOLD}{FG_CYAN}{txt.center(w)}{RESET}")
        lines.append(f"{FG_GRAY}│{RESET}" + f"{FG_GRAY}│{RESET}".join(h_cells) + f"{FG_GRAY}│{RESET}")

        mid = "├" + "┼".join("─" * w for w in col_widths) + "┤"
        lines.append(f"{FG_GRAY}{mid}{RESET}")

        for row in node.rows:
            r_cells = []
            for col_idx, cell in enumerate(row):
                if col_idx < num_cols:
                    txt = render_spans(cell)
                    raw_len = len("".join(s.text for s in cell))
                    align = node.alignments[col_idx] if col_idx < len(node.alignments) else "left"
                    w = col_widths[col_idx]
                    
                    padding = w - raw_len
                    if align == "center":
                        left_pad = padding // 2
                        right_pad = padding - left_pad
                        cell_str = " " * left_pad + txt + " " * right_pad
                    elif align == "right":
                        cell_str = " " * (padding - 1) + txt + " "
                    else:
                        cell_str = " " + txt + " " * (padding - 1)
                    r_cells.append(cell_str)
            lines.append(f"{FG_GRAY}│{RESET}" + f"{FG_GRAY}│{RESET}".join(r_cells) + f"{FG_GRAY}│{RESET}")

        bot = "└" + "┴".join("─" * w for w in col_widths) + "┘"
        lines.append(f"{FG_GRAY}{bot}{RESET}\n")
        return lines
