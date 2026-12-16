from __future__ import annotations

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


def export_project(project: Project, png_dir: str | None = None, slides_spec: str | None = None) -> Path:
    html_path = build_project(project, freeze=True)
    slides = load_slides(project)
    indices = parse_slide_range(slides_spec, len(slides))
    shots = capture(html_path, project, indices)

    folder = Path(png_dir) if png_dir else project.dist / "png"
    folder.mkdir(parents=True, exist_ok=True)
    for i, png in zip(indices, shots):
        (folder / f"slide-{i + 1:02d}.png").write_bytes(png)
    return folder