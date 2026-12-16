from __future__ import annotations

from jinja2 import (
    Environment,
    FileSystemLoader,
    StrictUndefined,
    TemplateError,
    TemplateSyntaxError,
)

from .config import Project
from .errors import RenderError
from .slides import Slide


def make_env(project: Project) -> Environment:
    return Environment(
        loader=FileSystemLoader(str(project.root)),
        autoescape=True,
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )


def _template_line(exc: BaseException) -> int | None:
    """Jinja rewrites tracebacks so template frames carry template line numbers."""
    tb = exc.__traceback__
    line = None
    while tb is not None:
        if tb.tb_frame.f_code.co_filename == "<template>":
            line = tb.tb_lineno
        tb = tb.tb_next
    return line


def render_slide(env: Environment, slide: Slide, project: Project) -> str:
    context = {
        **slide.data,
        "title": slide.title,
        "notes": slide.notes,
        "slide": {"index": slide.index, "file": slide.path.name},
        "deck": {"title": project.title, "width": project.width, "height": project.height},
    }
    try:
        return env.from_string(slide.body).render(**context)
    except TemplateSyntaxError as exc:
        where = exc.filename or exc.name or slide.path.name
        raise RenderError(f"{where}, line {exc.lineno}: {exc.message}") from exc
    except TemplateError as exc:
        line = _template_line(exc)
        at = f", line {line}" if line else ""
        raise RenderError(f"{slide.path.name}{at}: {exc}") from exc