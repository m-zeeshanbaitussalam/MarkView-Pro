"""
MarkView Pro - Table of Contents (TOC) Indexer & Navigator
"""
from typing import List, Dict, Any
from parser import MarkdownDocument, HeadingNode


class TOCItem:
    def __init__(self, level: int, title: str, slug: str, node_index: int):
        self.level = level
        self.title = title
        self.slug = slug
        self.node_index = node_index

    def __repr__(self):
        return f"TOCItem(H{self.level}: '{self.title}')"


class TableOfContents:
    """Extracts and organizes the document heading hierarchy."""

    def __init__(self, doc: MarkdownDocument):
        self.items: List[TOCItem] = []
        self._build(doc)

    def _build(self, doc: MarkdownDocument):
        self.items = []
        for idx, node in enumerate(doc.nodes):
            if isinstance(node, HeadingNode):
                self.items.append(TOCItem(node.level, node.text, node.slug, idx))

    def get_items(self) -> List[TOCItem]:
        return self.items

    def render_markdown_toc(self) -> str:
        """Generates a markdown formatted Table of Contents string."""
        lines = ["## Table of Contents\n"]
        for item in self.items:
            indent = "  " * (item.level - 1)
            lines.append(f"{indent}- [{item.title}](#{item.slug})")
        return "\n".join(lines)
