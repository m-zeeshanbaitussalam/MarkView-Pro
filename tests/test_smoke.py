import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from exporter import export_to_html  # noqa: E402
from html_renderer import MarkdownRenderer  # noqa: E402
from math_formatter import format_latex_to_unicode  # noqa: E402
from parser import MarkdownDocument  # noqa: E402
from renderer_cli import CLIRenderer  # noqa: E402
from themes import THEMES  # noqa: E402
from toc import TableOfContents  # noqa: E402


class TestMarkViewPro(unittest.TestCase):
    def setUp(self):
        self.sample_md = (ROOT / "sample.md").read_text(encoding="utf-8")

    def test_ast_parser_and_toc(self):
        doc = MarkdownDocument(self.sample_md)
        self.assertGreaterEqual(len(doc.nodes), 30)
        toc = TableOfContents(doc)
        self.assertGreaterEqual(len(toc.get_items()), 5)

    def test_latex_to_unicode(self):
        out = format_latex_to_unicode(r"\sigma = \sqrt{\frac{1}{N} \sum_{i=1}^N (x_i - \mu)^2}")
        for sym in ("σ", "√", "∑", "μ"):
            self.assertIn(sym, out)

    def test_cli_and_html_renderer_and_themes(self):
        self.assertGreaterEqual(len(THEMES), 6)
        doc = MarkdownDocument(self.sample_md)
        cli_out = CLIRenderer(doc).render()
        self.assertGreater(len(cli_out), 1000)

        res = MarkdownRenderer().render(self.sample_md)
        self.assertIn("html", res)
        self.assertGreater(len(res["html"]), 1000)

    def test_standalone_offline_html_export(self):
        with tempfile.TemporaryDirectory() as td:
            out_path = Path(td) / "out.html"
            export_to_html(self.sample_md, str(out_path), theme="github_dark")
            self.assertTrue(out_path.exists())
            html = out_path.read_text(encoding="utf-8")
            self.assertGreater(len(html), 500_000)
            self.assertIn("katex", html.lower())

    def test_bundled_assets_and_hygiene(self):
        for name in ("katex.min.js", "katex.min.css", "mermaid.min.js", "highlight.min.js", "highlight.min.css"):
            self.assertTrue((ROOT / "assets" / name).exists(), f"Missing {name}")
        self.assertTrue((ROOT / "NOTICE.md").exists())


if __name__ == "__main__":
    unittest.main()
