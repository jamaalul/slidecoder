from __future__ import annotations

import http.server
import webbrowser
from pathlib import Path

from .build import render_page
from .config import load_project
from .errors import SlidecoderError


def make_handler(root: Path):
    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(root), **kwargs)

        def _send(self, status: int, content_type: str, body: bytes) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            path = self.path.split("?", 1)[0]
            if path in ("/", "/index.html"):
                html = render_page(load_project(root))
                return self._send(200, "text/html; charset=utf-8", html.encode("utf-8"))
            return super().do_GET()

        def end_headers(self):
            self.send_header("Cache-Control", "no-store")
            super().end_headers()

        def log_message(self, *args):
            pass  # keep the terminal quiet

    return Handler


def serve(root: Path, port: int = 8000, open_browser: bool = True) -> None:
    try:
        server = http.server.ThreadingHTTPServer(("127.0.0.1", port), make_handler(root))
    except OSError as exc:
        raise SlidecoderError(f"Could not start on port {port}: {exc}. Try --port 8001.") from exc
    url = f"http://127.0.0.1:{port}/"
    print(f"Serving {root}\n  {url}\nPress Ctrl+C to stop.")
    if open_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()