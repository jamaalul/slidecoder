from __future__ import annotations

import shutil
from pathlib import Path

from .config import CONFIG_NAME
from .errors import SlidecoderError

TEMPLATES_DIR = Path(__file__).parent / "templates"
GITIGNORE = "dist/\n__pycache__/\n"


def available_templates() -> list[str]:
    return sorted(p.name for p in TEMPLATES_DIR.iterdir() if p.is_dir())


def init_project(name: str, template: str = "blank") -> Path:
    source = TEMPLATES_DIR / template
    if not source.is_dir():
        raise SlidecoderError(
            f"Unknown template '{template}'. Available: {', '.join(available_templates())}"
        )

    dest = Path(name)
    if dest.exists() and any(dest.iterdir()):
        raise SlidecoderError(f"'{dest}' already exists and is not empty.")

    shutil.copytree(source, dest, dirs_exist_ok=True)

    title = dest.resolve().name.replace("-", " ").replace("_", " ").title()
    config = dest / CONFIG_NAME
    config.write_text(
        config.read_text(encoding="utf-8").replace("__DECK_TITLE__", title),
        encoding="utf-8",
    )

    # Empty folders are not stored in package data, so create them here.
    (dest / "assets" / "images").mkdir(parents=True, exist_ok=True)
    (dest / "theme" / "fonts").mkdir(parents=True, exist_ok=True)
    (dest / ".gitignore").write_text(GITIGNORE, encoding="utf-8")
    return dest