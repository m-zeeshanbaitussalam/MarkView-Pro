"""
MarkView Pro Ultra - Live Browser Hot-Reload Web Server
Provides a high-performance local HTTP server with Server-Sent Events (SSE)
for live browser preview and instant file synchronization.
"""
import http.server
import socketserver
import threading
import time
import os
import sys
import json
import webbrowser
from typing import Optional

from html_renderer import MarkdownRenderer
from viewer_template import get_viewer_html


class LiveServerState:
    def __init__(self):
        self.filepath: Optional[str] = None
        self.markdown_content = ""
        self.version = 0
        self.running = False
        self.server: Optional[socketserver.TCPServer] = None
        self.port = 8765
        self.renderer = MarkdownRenderer()
        self.last_mtime = 0.0

    def load_file(self, path: str):
        self.filepath = os.path.abspath(path)
        if os.path.exists(self.filepath):
            self.last_mtime = os.path.getmtime(self.filepath)
            with open(self.filepath, "r", encoding="utf-8") as f:
                self.markdown_content = f.read()
            self.version += 1

    def update(self, content: str):
        self.markdown_content = content
        self.version += 1


_state = LiveServerState()


class LiveRequestHandler(http.server.BaseHTTPRequestHandler):
    """Handles requests for viewer HTML, live updates, and SSE events."""

    def log_message(self, format, *args):
        pass  # Suppress console logging spam

    def do_GET(self):
        # 1. Server-Sent Events (SSE) stream for live updates
        if self.path == "/events":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Connection", "keep-alive")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()

            client_version = _state.version
            try:
                while _state.running:
                    # Check disk file modification if tracking a file
                    if _state.filepath and os.path.exists(_state.filepath):
                        mtime = os.path.getmtime(_state.filepath)
                        if mtime > _state.last_mtime:
                            _state.last_mtime = mtime
                            with open(_state.filepath, "r", encoding="utf-8") as f:
                                _state.markdown_content = f.read()
                            _state.version += 1

                    if _state.version != client_version:
                        client_version = _state.version
                        rendered = _state.renderer.render(_state.markdown_content)
                        payload = json.dumps({
                            "version": client_version,
                            "html": rendered["html"],
                            "toc": rendered["toc"],
                            "stats": rendered["stats"],
                            "title": rendered["title"],
                            "markdown": _state.markdown_content,
                        })
                        msg = f"event: update\ndata: {payload}\n\n"
                        self.wfile.write(msg.encode("utf-8"))
                        self.wfile.flush()

                    time.sleep(0.4)
            except (BrokenPipeError, ConnectionResetError):
                pass
            return

        # 2. Main Page Viewer
        if self.path in ("/", "/index.html"):
            rendered = _state.renderer.render(_state.markdown_content)
            html_text = get_viewer_html(
                initial_md=_state.markdown_content,
                rendered_data=rendered,
                file_path=_state.filepath,
                is_standalone_export=False,
                theme="github_dark",
                view_mode="reader",
            )
            # Inject live SSE client script before </body>
            sse_script = """
            <script>
                // Live Server-Sent Events connection
                const evtSource = new EventSource('/events');
                evtSource.addEventListener('update', (e) => {
                    const data = JSON.parse(e.data);
                    loadNewDocument(data);
                });
            </script>
            """
            html_text = html_text.replace("</body>", f"{sse_script}</body>")
            encoded = html_text.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)
            return

        # 404 Fallback
        self.send_response(404)
        self.end_headers()

    def do_POST(self):
        # Save endpoint
        if self.path == "/api/save":
            content_len = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_len).decode("utf-8")
            data = json.loads(body)
            new_md = data.get("markdown", "")
            if _state.filepath:
                with open(_state.filepath, "w", encoding="utf-8") as f:
                    f.write(new_md)
                _state.last_mtime = os.path.getmtime(_state.filepath)
            _state.update(new_md)

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"success": True}).encode("utf-8"))
            return


class ThreadedTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True


def start_live_server(filepath: Optional[str] = None, port: int = 8765, open_browser: bool = True) -> str:
    """Launches the live server in a background thread."""
    if filepath:
        _state.load_file(filepath)
    else:
        sample_path = os.path.join(os.path.dirname(__file__), "sample.md")
        if os.path.exists(sample_path):
            _state.load_file(sample_path)
        else:
            _state.markdown_content = "# MarkView Pro Ultra\nLive server running."

    _state.port = port
    _state.running = True

    try:
        _state.server = ThreadedTCPServer(("127.0.0.1", port), LiveRequestHandler)
    except OSError:
        # Fallback to alternate port
        _state.port = port + 1
        _state.server = ThreadedTCPServer(("127.0.0.1", _state.port), LiveRequestHandler)

    server_thread = threading.Thread(target=_state.server.serve_forever)
    server_thread.daemon = True
    server_thread.start()

    url = f"http://127.0.0.1:{_state.port}"
    if open_browser:
        webbrowser.open(url)
    return url


def update_live_content(content: str, title: Optional[str] = None):
    """Updates live server markdown content dynamically."""
    _state.update(content)



def stop_live_server():
    """Stops the live server."""
    _state.running = False
    if _state.server:
        _state.server.shutdown()
        _state.server.server_close()
        _state.server = None


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else "sample.md"
    port = 8765
    url = start_live_server(target, port=port, open_browser=True)
    print(f"[*] MarkView Live Server running at: {url}")
    print("[*] Press Ctrl+C to terminate.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping server...")
        stop_live_server()


if __name__ == "__main__":
    main()
