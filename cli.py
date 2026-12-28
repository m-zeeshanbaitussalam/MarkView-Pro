"""
MarkView Pro - Terminal CLI Markdown Reader Application (v2.0)
Usage:
    python cli.py <file.md>
    python cli.py <file.md> --toc
    python cli.py <file.md> --stats
    python cli.py <file.md> --export output.html
    python cli.py <file.md> --serve
"""
import sys
import os
import argparse
import webbrowser
import time

# Ensure UTF-8 stdout on Windows console
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from parser import MarkdownDocument
from renderer_cli import CLIRenderer, FG_CYAN, FG_YELLOW, FG_GRAY, BOLD, RESET
from toc import TableOfContents
from exporter import export_to_html
from live_server import start_live_server, update_live_content


def main():
    parser = argparse.ArgumentParser(description="MarkView Pro - Modern Terminal Markdown Reader (v2.0)")
    parser.add_argument("file", help="Path to the Markdown (.md) file to read")
    parser.add_argument("--toc", action="store_true", help="Display Table of Contents")
    parser.add_argument("--stats", action="store_true", help="Display document statistics & reading time")
    parser.add_argument("--export", metavar="OUTPUT_HTML", help="Export document to styled standalone HTML")
    parser.add_argument("--serve", action="store_true", help="Launch live hot-reloading browser web server")
    parser.add_argument("--no-pager", action="store_true", help="Print entire document without pagination")

    args = parser.parse_args()

    if not os.path.exists(args.file):
        print(f"\033[31mError: File '{args.file}' not found.\033[0m", file=sys.stderr)
        sys.exit(1)

    try:
        with open(args.file, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
    except Exception as e:
        print(f"\033[31mError reading file: {e}\033[0m", file=sys.stderr)
        sys.exit(1)

    doc = MarkdownDocument(content)

    # 1. Live Server if requested
    if args.serve:
        url = start_live_server(port=8765)
        update_live_content(content, os.path.basename(args.file))
        print(f"\n{BOLD}{FG_CYAN}🚀 Live Web Server active at: {FG_YELLOW}{url}{RESET}")
        print(f"{FG_GRAY}Press Ctrl+C to terminate server...{RESET}\n")
        webbrowser.open(url)
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print(f"\n{FG_GRAY}Live server stopped.{RESET}")
        return

    # 2. Export HTML if requested
    if args.export:
        out_path = export_to_html(content, args.export, title=os.path.basename(args.file))
        print(f"{FG_CYAN}✔ Successfully exported to HTML: {BOLD}{out_path}{RESET}")
        return

    # 3. Display Stats if requested
    if args.stats:
        stats = doc.get_stats()
        print(f"\n{BOLD}{FG_CYAN}═══ DOCUMENT TELEMETRY: {os.path.basename(args.file)} ═══{RESET}")
        print(f"  {FG_YELLOW}Words:{RESET}        {stats['words']:,}")
        print(f"  {FG_YELLOW}Characters:{RESET}   {stats['characters']:,}")
        print(f"  {FG_YELLOW}Lines:{RESET}        {stats['lines']:,}")
        print(f"  {FG_YELLOW}Headings:{RESET}     {stats['headings']}")
        print(f"  {FG_YELLOW}Read Time:{RESET}    ~{stats['read_time_minutes']} min read\n")

    # 4. Display TOC if requested
    if args.toc:
        toc = TableOfContents(doc)
        print(f"\n{BOLD}{FG_CYAN}═══ TABLE OF CONTENTS: {os.path.basename(args.file)} ═══{RESET}")
        for item in toc.get_items():
            indent = "  " * (item.level - 1)
            print(f"{indent}{FG_YELLOW}H{item.level}{RESET} {FG_GRAY}•{RESET} {item.title}")
        print()

    # 5. Render Document
    if not (args.toc or args.stats):
        renderer = CLIRenderer(doc)
        rendered_output = renderer.render()
        print(rendered_output)


if __name__ == "__main__":
    main()
