from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml

from .config import Project
from .errors import SlideError

FRONT_MATTER = re.compile(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|\Z)", re.DOTALL)


@dataclass
class Slide:
    index: int  # 1-based
    path: Path
    title: str
    notes: str
    data: dict  # every other front-matter key, available inside the template
    body: str


def parse_slide(path: Path, index: int) -> Slide:
    text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    data: dict = {}
    body = text

    match = FRONT_MATTER.match(text)
    if match:
        try:
            data = yaml.safe_load(match.group(1)) or {}
        except yaml.YAMLError as exc:
            raise SlideError(f"{path.name}: invalid YAML front matter: {exc}") from exc
        if not isinstance(data, dict):
            raise SlideError(f"{path.name}: front matter must be 'key: value' pairs")
        # Keep line numbers aligned with the original file.
        body = "\n" * match.group(0).count("\n") + text[match.end():]

    return Slide(
        index=index,
        path=path,
        title=str(data.pop("title", "") or ""),
        notes=str(data.pop("notes", "") or "").strip(),
        data=data,
        body=body,
    )


def load_slides(project: Project) -> list[Slide]:
    return [parse_slide(p, i) for i, p in enumerate(project.slide_paths(), start=1)]