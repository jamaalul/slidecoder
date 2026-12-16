from __future__ import annotations

from . import ui
from .assemble import assemble
from .browser import open_page
from .build import render_sections
from .config import Project
from .inline import inline_assets
from .render import make_env
from .slides import load_slides

FONTS_JS = """() => Array.from(document.fonts).filter(f => f.status === 'error').map(f => f.family)"""

SLIDE_JS = """(i) => {
  window.__sc.show(i);
  const slide = document.querySelectorAll('.sc-slide')[i];
  const box = slide.getBoundingClientRect();
  const overflow = [];
  slide.querySelectorAll('*').forEach((el) => {
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) return;
    if (r.left < box.left - 1 || r.top < box.top - 1 || r.right > box.right + 1 || r.bottom > box.bottom + 1) {
      const cls = typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\\s+/)[0] : '';
      overflow.push(el.tagName.toLowerCase() + cls);
    }
  });
  const broken = Array.from(slide.querySelectorAll('img'))
    .filter((im) => !im.complete || im.naturalWidth === 0)
    .map((im) => (im.getAttribute('src') || '').slice(0, 60));
  return { overflow: overflow.slice(0, 5), broken: broken };
}"""


def check_project(project: Project) -> int:
    problems: list[tuple[str, str]] = []  # (level, message)

    slides = load_slides(project)
    for slide in slides:
        if not slide.title:
            problems.append(("warn", f"slide {slide.index} ({slide.path.name}): no title in front matter"))

    sections = render_sections(project, slides, make_env(project))
    missing: list[str] = []
    html = inline_assets(assemble(project, sections, tailwind="cdn"), project.root, missing)
    for ref in missing:
        problems.append(("error", f"file not found: {ref}"))

    project.dist.mkdir(exist_ok=True)
    tmp = project.dist / "_check.html"
    tmp.write_text(html, encoding="utf-8")
    try:
        with open_page(tmp, project.width, project.height, 1.0, "?export=1") as page:
            for family in page.evaluate(FONTS_JS):
                problems.append(("error", f"font failed to load: {family}"))
            for i, slide in enumerate(slides):
                result = page.evaluate(SLIDE_JS, i)
                for src in result["broken"]:
                    problems.append(("error", f"slide {slide.index}: image failed to load: {src}"))
                if result["overflow"]:
                    names = ", ".join(result["overflow"])
                    problems.append(("warn", f"slide {slide.index}: content extends past the canvas ({names})"))
    finally:
        tmp.unlink(missing_ok=True)

    if not problems:
        ui.ok(f"{len(slides)} slide(s) checked, no problems found.")
        return 0
    for level, message in problems:
        if level == "warn":
            ui.warn(message)
        else:
            ui.err(message)
    return 1 if any(level == "error" for level, _ in problems) else 0