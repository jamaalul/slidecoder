from __future__ import annotations

import html as html_lib
import http.server
import webbrowser
from pathlib import Path

from . import ui
from .assemble import LIVE_RELOAD
from .build import render_page
from .config import CONFIG_NAME, load_project
from .errors import SlidecoderError

WATCHED = ("slides", "components", "layouts", "theme", "assets")


def project_version(root: Path) -> str:
    """Changes whenever a watched file is added, removed or modified."""
    newest, count = 0.0, 0
    for sub in WATCHED:
        folder = root / sub
        if not folder.is_dir():
            continue
        for path in folder.rglob("*"):
            if path.is_file():
                newest = max(newest, path.stat().st_mtime)
                count += 1
    config = root / CONFIG_NAME
    if config.is_file():
        newest = max(newest, config.stat().st_mtime)
        count += 1
    return f"{newest}-{count}"


def error_page(message: str) -> str:
    return f"""<!doctype html>
<meta charset="utf-8">
<title>slidecoder error</title>
<style>
  body {{ margin: 0; padding: 40px; background: #1b1b1b; color: #f5f5f5; font: 15px/1.5 ui-monospace, Consolas, monospace; }}
  h1 {{ font-size: 18px; color: #ff7a59; }}
  pre {{ white-space: pre-wrap; }}
</style>
<h1>Could not render the deck</h1>
<pre>{html_lib.escape(message)}</pre>
<p>Fix the file and save. This page reloads by itself.</p>
{LIVE_RELOAD}
"""


def render_or_error(root: Path) -> str:
    try:
        return render_page(load_project(root), live_reload=True)
    except SlidecoderError as exc:
        return error_page(str(exc))
    except Exception as exc:  # a bug in a template or in slidecoder itself
        return error_page(f"{type(exc).__name__}: {exc}")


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
                return self._send(200, "text/html; charset=utf-8", render_or_error(root).encode("utf-8"))
            if path == "/__sc_version":
                return self._send(200, "text/plain", project_version(root).encode("utf-8"))
            return super().do_GET()

        def end_headers(self):
            self.send_header("Cache-Control", "no-store")
            super().end_headers()

        def log_message(self, *args):
            pass

    return Handler


def serve(root: Path, port: int = 8000, open_browser: bool = True) -> None:
    try:
        server = http.server.ThreadingHTTPServer(("127.0.0.1", port), make_handler(root))
    except OSError as exc:
        raise SlidecoderError(f"Could not start on port {port}: {exc}. Try --port 8001.") from exc
    url = f"http://127.0.0.1:{port}/"
    ui.ok(f"Serving {root}")
    print(f"   {ui.cyan(url)}")
    ui.hint("Press Ctrl+C to stop.")
    if open_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()