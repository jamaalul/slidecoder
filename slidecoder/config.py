from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .errors import ConfigError

CONFIG_NAME = "deck.config.json"
DEFAULT_THEME = ["theme/fonts.css", "theme/tokens.css", "theme/base.css"]


@dataclass
class Project:
    root: Path
    title: str = "Untitled deck"
    width: int = 1280
    height: int = 720
    scale: float = 2.0
    tailwind_version: str = "4"
    slides: list[str] | None = None
    theme: list[str] | None = None

    @property
    def dist(self) -> Path:
        return self.root / "dist"

    def slide_paths(self) -> list[Path]:
        """Slides in order: the explicit list from the config, or slides/*.html sorted by name."""
        if self.slides:
            paths = [self.root / s for s in self.slides]
        else:
            paths = sorted((self.root / "slides").glob("*.html"))
        missing = [p for p in paths if not p.is_file()]
        if missing:
            names = ", ".join(str(p.relative_to(self.root)) for p in missing)
            raise ConfigError(f"Slide file not found: {names}")
        if not paths:
            raise ConfigError("No slides found. Add .html files to the slides/ folder.")
        return paths

    def theme_paths(self) -> list[Path]:
        paths = [self.root / t for t in (self.theme or DEFAULT_THEME)]
        missing = [p for p in paths if not p.is_file()]
        if missing:
            names = ", ".join(str(p.relative_to(self.root)) for p in missing)
            raise ConfigError(f"Theme file not found: {names}")
        return paths


def find_root(start: Path | None = None) -> Path:
    current = (start or Path.cwd()).resolve()
    for folder in [current, *current.parents]:
        if (folder / CONFIG_NAME).is_file():
            return folder
    raise ConfigError(
        f"No {CONFIG_NAME} found in {current} or any parent folder. "
        "Run 'slidecoder init <name>' to create a project."
    )


def _positive(value, name: str, kind=int):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        raise ConfigError(f"'{name}' must be a positive number (got {value!r})")
    return kind(value)


def load_project(start: Path | None = None) -> Project:
    root = find_root(start)
    try:
        # utf-8-sig tolerates the BOM that Windows editors sometimes add
        raw = json.loads((root / CONFIG_NAME).read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise ConfigError(f"{CONFIG_NAME} is not valid JSON: {exc}") from exc

    canvas = raw.get("canvas", {})
    export = raw.get("export", {})
    return Project(
        root=root,
        title=str(raw.get("title", "Untitled deck")),
        width=_positive(canvas.get("width", 1280), "canvas.width"),
        height=_positive(canvas.get("height", 720), "canvas.height"),
        scale=_positive(export.get("scale", 2), "export.scale", float),
        tailwind_version=str(raw.get("tailwind_version", "4")),
        slides=raw.get("slides") or None,
        theme=raw.get("theme") or None,
    )