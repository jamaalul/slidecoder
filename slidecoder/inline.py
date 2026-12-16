from __future__ import annotations

import base64
import mimetypes
import re
from pathlib import Path
from urllib.parse import unquote

mimetypes.add_type("font/woff2", ".woff2")
mimetypes.add_type("font/woff", ".woff")
mimetypes.add_type("image/svg+xml", ".svg")
mimetypes.add_type("image/webp", ".webp")

CSS_URL = re.compile(r"""url\(\s*(["']?)([^)"']+)\1\s*\)""")
IMG_SRC = re.compile(r"""(<(?:img|source)\b[^>]*?\bsrc\s*=\s*)(["'])([^"']+)\2""", re.IGNORECASE)
SKIP_PREFIXES = ("data:", "http:", "https:", "//", "#", "/__")


def _to_data_uri(ref: str, root: Path, missing: list[str] | None) -> str | None:
    if ref.startswith(SKIP_PREFIXES):
        return None
    clean = unquote(ref.split("?", 1)[0].split("#", 1)[0]).lstrip("/")
    path = root / clean
    if not path.is_file():
        if missing is not None:
            missing.append(ref)
        else:
            print(f"warning: file not found, left as-is: {ref}")
        return None
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{data}"


def inline_assets(html: str, root: Path, missing: list[str] | None = None) -> str:
    """Replace project-relative file references with data URIs.

    References are relative to the project root, e.g. assets/images/logo.png
    or theme/fonts/inter-400-latin.woff2. Remote URLs are left alone.
    If `missing` is given, unresolved references are collected there instead of printed.
    """

    def css_sub(match: re.Match) -> str:
        uri = _to_data_uri(match.group(2).strip(), root, missing)
        return match.group(0) if uri is None else f'url("{uri}")'

    def img_sub(match: re.Match) -> str:
        uri = _to_data_uri(match.group(3), root, missing)
        if uri is None:
            return match.group(0)
        return f"{match.group(1)}{match.group(2)}{uri}{match.group(2)}"

    html = CSS_URL.sub(css_sub, html)
    return IMG_SRC.sub(img_sub, html)