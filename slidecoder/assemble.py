from __future__ import annotations

from html import escape
from pathlib import Path

from .config import Project

STATIC = Path(__file__).parent / "static"
CDN = "https://cdn.jsdelivr.net/npm/@tailwindcss/browser@{version}"

LIVE_RELOAD = """<script data-slidecoder>
(() => {
  let version = null;
  setInterval(async () => {
    try {
      const text = await (await fetch("/__sc_version", { cache: "no-store" })).text();
      if (version === null) version = text;
      else if (text !== version) location.reload();
    } catch (e) { /* server restarting */ }
  }, 500);
})();
</script>"""


def _static(name: str) -> str:
    return (STATIC / name).read_text(encoding="utf-8")


def assemble(
    project: Project,
    sections: str,
    *,
    tailwind: str = "cdn",
    frozen_css: str = "",
    live_reload: bool = False,
) -> str:
    """Return a complete HTML document.

    tailwind="cdn":    Tailwind browser build + your theme CSS (generates CSS in the browser)
    tailwind="frozen": a plain <style> with CSS that was generated earlier
    """
    if tailwind == "cdn":
        theme = "\n\n".join(p.read_text(encoding="utf-8") for p in project.theme_paths())
        tailwind_block = (
            f'<script data-tailwind-cdn src="{CDN.format(version=project.tailwind_version)}"></script>\n'
            f'<style type="text/tailwindcss">\n{theme}\n</style>'
        )
    else:
        tailwind_block = f"<style data-slidecoder data-frozen>\n{frozen_css}\n</style>"

    reload_tag = LIVE_RELOAD if live_reload else ""

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(project.title)}</title>
<style data-slidecoder>
{_static("viewer.css")}
</style>
{tailwind_block}
</head>
<body>
<div id="sc-stage">
<div id="sc-deck" data-width="{project.width}" data-height="{project.height}" style="width:{project.width}px;height:{project.height}px">
{sections}
</div>
</div>
<div class="sc-ui sc-chrome">
  <span id="sc-counter"></span>
  <button id="sc-fs" type="button" title="Present fullscreen (F)" aria-label="Toggle fullscreen">
    <svg viewBox="0 0 16 16" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
      <path d="M2.5 6V2.5H6M10 2.5h3.5V6M13.5 10v3.5H10M6 13.5H2.5V10"/>
    </svg>
  </button>
</div>
<div id="sc-grid" class="sc-chrome"></div>
<script data-slidecoder>
{_static("viewer.js")}
</script>
{reload_tag}
</body>
</html>
"""