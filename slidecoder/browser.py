from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path

from .errors import BuildError


@contextmanager
def open_page(html_path: Path, width: int, height: int, scale: float = 1.0, query: str = ""):
    """Open a local HTML file in headless Chromium and wait until the deck says it is ready."""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch()
        except Exception as exc:
            raise BuildError(
                "Could not start Chromium. Run this once: playwright install chromium\n"
                f"({exc})"
            ) from exc
        try:
            context = browser.new_context(
                viewport={"width": width, "height": height},
                device_scale_factor=scale,
            )
            page = context.new_page()
            page.goto(html_path.resolve().as_uri() + query, wait_until="load")
            try:
                page.wait_for_function("window.__SLIDECODER_READY__ === true", timeout=30000)
            except Exception as exc:
                raise BuildError(
                    "The deck did not finish loading in 30 seconds. "
                    "Check your internet connection (Tailwind CDN) and your image/font paths."
                ) from exc
            yield page
        finally:
            browser.close()