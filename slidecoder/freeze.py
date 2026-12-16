from __future__ import annotations

from pathlib import Path

from .browser import open_page
from .config import Project
from .errors import BuildError

EXTRACT_JS = r"""() => Array.from(document.querySelectorAll('style'))
  .filter(s => s.getAttribute('type') !== 'text/tailwindcss' && !s.hasAttribute('data-slidecoder'))
  .map(s => s.textContent)
  .join('\n')"""


def freeze_tailwind(html_path: Path, project: Project) -> str:
    """Load a CDN-based page once and return the CSS that Tailwind generated."""
    with open_page(html_path, project.width, project.height) as page:
        css = page.evaluate(EXTRACT_JS)
    if len(css) < 200:
        raise BuildError(
            "Tailwind did not generate any CSS. The CDN script probably could not load; "
            "check your internet connection."
        )
    return css