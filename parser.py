"""
MarkView Pro - Advanced Markdown Tokenizer & AST Parser (v2.0)
Parses GitHub Flavored Markdown (GFM), LaTeX Math Equations, and Mermaid Diagrams into structured AST nodes.
"""
import re
from typing import List, Dict, Any, Optional
from math_formatter import format_latex_to_unicode


class InlineSpan:
    def __init__(self, span_type: str, text: str, url: str = "", extra: Optional[Dict[str, Any]] = None):
        self.type = span_type  # 'text', 'bold', 'italic', 'bold_italic', 'strike', 'code', 'link', 'image', 'math'
        self.text = text
        self.url = url
        self.extra = extra or {}

    def __repr__(self):
        return f"Span({self.type}, '{self.text}')"


class ASTNode:
    def __init__(self, node_type: str):
        self.type = node_type


class HeadingNode(ASTNode):
    def __init__(self, level: int, text: str, spans: List[InlineSpan]):
        super().__init__("heading")
        self.level = level
        self.text = text
        self.spans = spans
        self.slug = re.sub(r'[^a-zA-Z0-9\-_ ]', '', text).strip().lower().replace(' ', '-')


class ParagraphNode(ASTNode):
    def __init__(self, spans: List[InlineSpan]):
        super().__init__("paragraph")
        self.spans = spans


class CodeBlockNode(ASTNode):
    def __init__(self, code: str, language: str = ""):
        super().__init__("code_block")
        self.code = code
        self.language = language.strip().lower()


class MathBlockNode(ASTNode):
    def __init__(self, latex: str):
        super().__init__("math_block")
        self.latex = latex.strip()
        self.formatted = format_latex_to_unicode(self.latex)


class DiagramNode(ASTNode):
    def __init__(self, diagram_type: str, code: str):
        super().__init__("diagram")
        self.diagram_type = diagram_type.strip().lower()
        self.code = code.strip()


class BlockquoteNode(ASTNode):
    def __init__(self, lines: List[str], alert_type: Optional[str] = None):
        super().__init__("blockquote")
        self.lines = lines
        self.alert_type = alert_type  # 'NOTE', 'TIP', 'IMPORTANT', 'WARNING', 'CAUTION' or None


class ListItem:
    def __init__(self, spans: List[InlineSpan], is_task: bool = False, checked: bool = False, level: int = 0):
        self.spans = spans
        self.is_task = is_task
        self.checked = checked
        self.level = level


class ListNode(ASTNode):
    def __init__(self, items: List[ListItem], ordered: bool = False):
        super().__init__("list")
        self.items = items
        self.ordered = ordered


class TableNode(ASTNode):
    def __init__(self, headers: List[List[InlineSpan]], alignments: List[str], rows: List[List[List[InlineSpan]]]):
        super().__init__("table")
        self.headers = headers
        self.alignments = alignments  # 'left', 'center', 'right'
        self.rows = rows


class ThematicBreakNode(ASTNode):
    def __init__(self):
        super().__init__("hr")


def parse_inline_spans(text: str) -> List[InlineSpan]:
    """Parses inline formatting like bold, italic, code, math, links, images, and strikethroughs."""
    spans: List[InlineSpan] = []
    
    # Combined regex pattern for markdown inline tokens
    # 1. Images: ![alt](url)
    # 2. Links: [text](url)
    # 3. Inline Math: $math$
    # 4. Code: `code`
    # 5. Bold-Italic: ***text*** or ___text___
    # 6. Bold: **text** or __text__
    # 7. Italic: *text* or _text_
    # 8. Strikethrough: ~~text~~
    pattern = re.compile(
        r'(!\[(?P<img_alt>[^\]]*)\]\((?P<img_url>[^\)]+)\))|'
        r'(\[(?P<link_text>[^\]]+)\]\((?P<link_url>[^\)]+)\))|'
        r'(\$(?P<math>[^\$]+)\$)|'
        r'(`(?P<code>[^`]+)`)'
        r'|(\*\*\*(?P<bi1>[^\*]+)\*\*\*|___(?P<bi2>[^_]+)___)'
        r'|(\*\*(?P<b1>[^\*]+)\*\*|__(?P<b2>[^_]+)__)'
        r'|(\*(?P<i1>[^\*]+)\*|_(?P<i2>[^_]+)_)'
        r'|(~~(?P<strike>[^~]+)~~)'
    )

    last_idx = 0
    for match in pattern.finditer(text):
        start, end = match.span()
        if start > last_idx:
            spans.append(InlineSpan("text", text[last_idx:start]))

        if match.group("img_alt") is not None:
            spans.append(InlineSpan("image", match.group("img_alt"), url=match.group("img_url")))
        elif match.group("link_text") is not None:
            spans.append(InlineSpan("link", match.group("link_text"), url=match.group("link_url")))
        elif match.group("math") is not None:
            formula = match.group("math")
            formatted_math = format_latex_to_unicode(formula)
            spans.append(InlineSpan("math", formatted_math, extra={"raw": formula}))
        elif match.group("code") is not None:
            spans.append(InlineSpan("code", match.group("code")))
        elif match.group("bi1") or match.group("bi2"):
            t = match.group("bi1") or match.group("bi2")
            spans.append(InlineSpan("bold_italic", t))
        elif match.group("b1") or match.group("b2"):
            t = match.group("b1") or match.group("b2")
            spans.append(InlineSpan("bold", t))
        elif match.group("i1") or match.group("i2"):
            t = match.group("i1") or match.group("i2")
            spans.append(InlineSpan("italic", t))
        elif match.group("strike") is not None:
            spans.append(InlineSpan("strike", match.group("strike")))

        last_idx = end

    if last_idx < len(text):
        spans.append(InlineSpan("text", text[last_idx:]))

    return spans if spans else [InlineSpan("text", "")]


class MarkdownDocument:
    def __init__(self, raw_text: str = ""):
        self.raw_text = raw_text
        self.nodes: List[ASTNode] = []
        if raw_text:
            self.parse()

    def parse(self):
        """Parses the raw markdown string into AST nodes."""
        lines = self.raw_text.splitlines()
        self.nodes = []
        i = 0
        n = len(lines)

        while i < n:
            line = lines[i]
            stripped = line.strip()

            # Empty lines
            if not stripped:
                i += 1
                continue

            # 1. Display Math Blocks ($$ ... $$)
            if stripped.startswith("$$"):
                if stripped.endswith("$$") and len(stripped) > 4:
                    # Single-line display math: $$ E = mc^2 $$
                    math_content = stripped[2:-2]
                    self.nodes.append(MathBlockNode(math_content))
                    i += 1
                    continue
                else:
                    # Multi-line display math
                    math_lines = []
                    i += 1
                    while i < n:
                        if lines[i].strip().endswith("$$"):
                            last_l = lines[i].strip()[:-2].strip()
                            if last_l:
                                math_lines.append(last_l)
                            i += 1
                            break
                        math_lines.append(lines[i])
                        i += 1
                    self.nodes.append(MathBlockNode("\n".join(math_lines)))
                    continue

            # 2. Fenced Code & Diagram Blocks (``` or ~~~)
            if stripped.startswith("```") or stripped.startswith("~~~"):
                fence = stripped[:3]
                lang = stripped[3:].strip()
                code_lines = []
                i += 1
                while i < n:
                    if lines[i].strip().startswith(fence):
                        i += 1
                        break
                    code_lines.append(lines[i])
                    i += 1

                raw_block = "\n".join(code_lines)
                if lang.lower() in ("mermaid", "graph", "flowchart"):
                    self.nodes.append(DiagramNode(lang, raw_block))
                else:
                    self.nodes.append(CodeBlockNode(raw_block, language=lang))
                continue

            # 3. Headings (# Heading)
            heading_match = re.match(r'^(#{1,6})\s+(.+)$', line)
            if heading_match:
                level = len(heading_match.group(1))
                htext = heading_match.group(2).strip()
                self.nodes.append(HeadingNode(level, htext, parse_inline_spans(htext)))
                i += 1
                continue

            # 4. Thematic Breaks / Horizontal Rules (---, ***, ___)
            if re.match(r'^(?:-{3,}|\*{3,}|_{3,})$', stripped):
                self.nodes.append(ThematicBreakNode())
                i += 1
                continue

            # 5. Blockquotes (> quote) & Alert callouts (> [!NOTE])
            if line.startswith(">"):
                quote_lines = []
                alert_type = None
                while i < n and (lines[i].startswith(">") or (lines[i].strip() and not lines[i].startswith("#"))):
                    qline = lines[i]
                    if qline.startswith(">"):
                        content = qline[1:].strip()
                    else:
                        content = qline.strip()

                    # Check for GitHub Alert callout pattern: [!NOTE], [!TIP], etc.
                    alert_match = re.match(r'^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]', content, re.IGNORECASE)
                    if alert_match and not quote_lines:
                        alert_type = alert_match.group(1).upper()
                        content = content[len(alert_match.group(0)):].strip()
                    
                    if content or not alert_match:
                        if content:
                            quote_lines.append(content)
                    i += 1
                self.nodes.append(BlockquoteNode(quote_lines, alert_type=alert_type))
                continue

            # 6. Tables (| col 1 | col 2 |)
            if "|" in line and i + 1 < n and re.match(r'^\s*\|?\s*[-:]+[-| :]*\s*\|?\s*$', lines[i + 1]):
                header_line = line
                divider_line = lines[i + 1]
                i += 2

                # Parse headers
                raw_headers = [c.strip() for c in header_line.strip().strip('|').split('|')]
                headers = [parse_inline_spans(h) for h in raw_headers]

                # Parse alignments
                raw_divs = [d.strip() for d in divider_line.strip().strip('|').split('|')]
                alignments = []
                for div in raw_divs:
                    if div.startswith(":") and div.endswith(":"):
                        alignments.append("center")
                    elif div.endswith(":"):
                        alignments.append("right")
                    else:
                        alignments.append("left")

                # Parse rows
                table_rows = []
                while i < n and "|" in lines[i] and lines[i].strip():
                    row_cells = [parse_inline_spans(c.strip()) for c in lines[i].strip().strip('|').split('|')]
                    # Pad cells if needed
                    while len(row_cells) < len(headers):
                        row_cells.append([InlineSpan("text", "")])
                    table_rows.append(row_cells[:len(headers)])
                    i += 1

                self.nodes.append(TableNode(headers, alignments, table_rows))
                continue

            # 7. Lists (Unordered -/+/ * and Ordered 1.) & Task Lists (- [ ])
            list_match = re.match(r'^(\s*)([\*\-\+]|\d+\.)\s+(.*)$', line)
            if list_match:
                items: List[ListItem] = []
                ordered = bool(re.match(r'^\d+\.', list_match.group(2)))
                while i < n:
                    m = re.match(r'^(\s*)([\*\-\+]|\d+\.)\s+(.*)$', lines[i])
                    if not m:
                        break
                    indent = len(m.group(1))
                    item_text = m.group(3).strip()
                    
                    # Check task list checkbox
                    task_match = re.match(r'^\[([ xX])\]\s+(.*)$', item_text)
                    if task_match:
                        checked = task_match.group(1).lower() == 'x'
                        content = task_match.group(2)
                        items.append(ListItem(parse_inline_spans(content), is_task=True, checked=checked, level=indent // 2))
                    else:
                        items.append(ListItem(parse_inline_spans(item_text), is_task=False, checked=False, level=indent // 2))
                    i += 1
                self.nodes.append(ListNode(items, ordered=ordered))
                continue

            # 8. Normal Paragraphs (accumulate multi-line paragraphs)
            para_lines = []
            while i < n and lines[i].strip() and not (
                lines[i].strip().startswith(("#", "```", "~~~", ">", "-", "*", "+", "$$")) or
                re.match(r'^\d+\.', lines[i].strip()) or
                re.match(r'^(?:-{3,}|\*{3,}|_{3,})$', lines[i].strip()) or
                ("|" in lines[i] and i + 1 < n and re.match(r'^\s*\|?\s*[-:]+[-| :]*\s*\|?\s*$', lines[i + 1]))
            ):
                para_lines.append(lines[i].strip())
                i += 1

            if para_lines:
                full_para = " ".join(para_lines)
                self.nodes.append(ParagraphNode(parse_inline_spans(full_para)))
            else:
                i += 1

    def get_stats(self) -> Dict[str, Any]:
        """Calculates document telemetry (word count, chars, lines, read time)."""
        words = len(self.raw_text.split())
        chars = len(self.raw_text)
        lines = len(self.raw_text.splitlines())
        headings = sum(1 for node in self.nodes if isinstance(node, HeadingNode))
        read_time_min = max(1, round(words / 200.0))  # 200 words per minute
        return {
            "words": words,
            "characters": chars,
            "lines": lines,
            "headings": headings,
            "read_time_minutes": read_time_min
        }
