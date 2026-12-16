from __future__ import annotations

from io import BytesIO

from pptx import Presentation
from pptx.util import Emu

from pathlib import Path

from .browser import open_page
from .build import build_project
from .config import Project
from .errors import BuildError
from .slides import load_slides

SHOW_JS = """async (i) => {
  window.__sc.show(i);
  await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  await document.fonts.ready;
  await new Promise(r => requestAnimationFrame(r));
}"""


def parse_slide_range(spec: str | None, count: int) -> list[int]:
    """'2-4' or '1,3,5' (1-based) -> sorted 0-based indices. None means all."""
    if not spec:
        return list(range(count))
    picked: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        try:
            if "-" in part:
                a, b = part.split("-", 1)
                lo, hi = int(a), int(b)
            else:
                lo = hi = int(part)
        except ValueError:
            raise BuildError(f"Invalid slide range '{spec}'. Use e.g. 2-4 or 1,3,5.") from None
        if lo < 1 or hi < lo or hi > count:
            raise BuildError(f"Slide range '{part}' is outside 1-{count}.")
        picked.update(range(lo - 1, hi))
    return sorted(picked)


def capture(html_path: Path, project: Project, indices: list[int]) -> list[bytes]:
    shots: list[bytes] = []
    with open_page(html_path, project.width, project.height, project.scale, "?export=1") as page:
        for i in indices:
            page.evaluate(SHOW_JS, i)
            shots.append(
                page.screenshot(
                    type="png",
                    clip={"x": 0, "y": 0, "width": project.width, "height": project.height},
                )
            )
    return shots


SLIDE_WIDTH_EMU = 12192000  # 13.333 inches, PowerPoint's standard widescreen width


def write_pptx(project: Project, slides, shots: list[bytes], out: Path) -> None:
    prs = Presentation()
    prs.slide_width = Emu(SLIDE_WIDTH_EMU)
    prs.slide_height = Emu(round(SLIDE_WIDTH_EMU * project.height / project.width))
    blank = prs.slide_layouts[6]

    for slide, png in zip(slides, shots):
        label = slide.title or f"Slide {slide.index}"
        pptx_slide = prs.slides.add_slide(blank)
        picture = pptx_slide.shapes.add_picture(
            BytesIO(png), 0, 0, width=prs.slide_width, height=prs.slide_height
        )
        picture.name = f"Slide {slide.index}: {label}"
        picture._element.nvPicPr.cNvPr.set("descr", label)  # alt text
        if slide.notes:
            pptx_slide.notes_slide.notes_text_frame.text = slide.notes

    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(out)


def export_project(
    project: Project,
    output: str | None = None,
    png_dir: str | None = None,
    slides_spec: str | None = None,
) -> Path:
    html_path = build_project(project, freeze=True)
    slides = load_slides(project)
    indices = parse_slide_range(slides_spec, len(slides))
    shots = capture(html_path, project, indices)

    if png_dir:
        folder = Path(png_dir)
        folder.mkdir(parents=True, exist_ok=True)
        for i, png in zip(indices, shots):
            (folder / f"slide-{i + 1:02d}.png").write_bytes(png)

    out = Path(output) if output else project.dist / "deck.pptx"
    write_pptx(project, [slides[i] for i in indices], shots, out)
    return out