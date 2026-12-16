from __future__ import annotations

import re
import sys
from html import escape
from pathlib import Path

from .assemble import assemble
from .config import CONFIG_NAME, Project
from .render import make_env, render_slide
from .slides import Slide, load_slides
from .inline import inline_assets
from .freeze import freeze_tailwind


def render_sections(project: Project, slides: list[Slide], env) -> str:
    """Render every slide into <section class="sc-slide"> ... </section>."""
    out = []
    for slide in slides:
        body = render_slide(env, slide, project)
        label = escape(slide.title or f"Slide {slide.index}", quote=True)
        out.append(
            f'<section class="sc-slide" data-index="{slide.index}" data-title="{label}">\n'
            f"{body}\n</section>"
        )
    return "\n".join(out)


def warn_if_unpinned(project: Project) -> None:
    if not re.fullmatch(r"\d+\.\d+\.\d+", project.tailwind_version):
        print(
            f"warning: tailwind_version '{project.tailwind_version}' is not an exact version. "
            f'Pin one (for example "4.1.2") in {CONFIG_NAME} so builds stay reproducible.',
            file=sys.stderr,
        )


def build_project(project: Project, freeze: bool = True) -> Path:
    slides = load_slides(project)
    sections = render_sections(project, slides, make_env(project))
    warn_if_unpinned(project)
    project.dist.mkdir(exist_ok=True)
    out = project.dist / "deck.html"

    cdn_html = inline_assets(assemble(project, sections, tailwind="cdn"), project.root)
    if not freeze:
        out.write_text(cdn_html, encoding="utf-8")
        return out

    pre = project.dist / "_pre.html"
    pre.write_text(cdn_html, encoding="utf-8")
    try:
        css = freeze_tailwind(pre, project)
    finally:
        pre.unlink(missing_ok=True)

    final = assemble(project, sections, tailwind="frozen", frozen_css=css)
    out.write_text(inline_assets(final, project.root), encoding="utf-8")
    return out

def render_page(project: Project, *, live_reload: bool = False) -> str:
    """The dev-server page: CDN Tailwind, assets served by URL (not inlined)."""
    slides = load_slides(project)
    sections = render_sections(project, slides, make_env(project))
    return assemble(project, sections, tailwind="cdn", live_reload=live_reload)