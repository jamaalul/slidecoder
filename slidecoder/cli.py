from __future__ import annotations

import argparse
import sys

from pathlib import Path

from . import __version__, ui
from .errors import SlidecoderError


def _todo(name: str) -> int:
    print(f"'{name}' is not implemented yet.")
    return 1


# --- command handlers ----------

def _created_files(dest: Path) -> list[str]:
    files = [p.relative_to(dest).as_posix() for p in dest.rglob("*") if p.is_file()]
    priority = {"deck.config.json": 0}
    return sorted(files, key=lambda name: (priority.get(name, 1), name))


def cmd_init(args) -> int:
    from .scaffold import init_project

    dest = init_project(args.name, args.template)
    ui.print_banner(__version__)
    cmd = f"slidecoder init {args.name}"
    if args.template != "blank":
        cmd += f" --template {args.template}"
    ui.command_line(cmd)
    for rel in _created_files(dest):
        ui.ok(rel)

    steps: list[tuple[str, str]] = []
    if args.name != ".":
        steps.append((f"cd {args.name}", ""))
    steps.extend([
        ("slidecoder dev", "edit with live reload"),
        ("slidecoder check", "lint before export"),
        ("slidecoder export", "render to PPTX"),
    ])
    ui.next_steps(steps)
    return 0


def cmd_dev(args) -> int:
    from .config import load_project
    from .devserver import serve

    project = load_project()
    serve(project.root, port=args.port, open_browser=not args.no_open)
    return 0


def cmd_build(args) -> int:
    from .build import build_project
    from .config import load_project

    out = build_project(load_project(), freeze=not args.no_freeze)
    ui.ok(f"Built {out}")
    return 0


def cmd_export(args) -> int:
    from .config import load_project
    from .export import export_project

    out = export_project(
        load_project(),
        output=args.output,
        png_dir=args.png_dir,
        slides_spec=args.slides,
    )
    ui.ok(f"Wrote {out}")
    if args.png_dir:
        ui.ok(f"Saved PNGs to {args.png_dir}")
    return 0


def cmd_check(args) -> int:
    from .check import check_project
    from .config import load_project

    return check_project(load_project())


def cmd_fonts_add(args) -> int:
    from .config import load_project
    from .errors import FontError
    from .fonts import add_font

    try:
        weights = [int(w) for w in args.weights.split(",") if w.strip()]
    except ValueError:
        raise FontError("--weights must be numbers like 300,400,500") from None
    count = add_font(load_project(), args.family, weights)
    ui.ok(f"Added {count} font file(s) for {args.family}")
    ui.hint('Make sure theme/tokens.css lists it, e.g. --font-sans: "' + args.family + '", ui-sans-serif, system-ui;')
    return 0


# --- parser -------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="slidecoder",
        description="Build HTML + Tailwind + Jinja slide decks and export them to PPTX.",
    )
    parser.add_argument("--version", action="version", version=f"slidecoder {__version__}")
    sub = parser.add_subparsers(dest="command", metavar="<command>")

    p = sub.add_parser("init", help="create a new slide project")
    p.add_argument("name", help="folder to create (use . for the current folder)")
    p.add_argument("--template", default="blank", help="blank or elevenlabs (default: blank)")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("dev", help="live-reloading preview server")
    p.add_argument("--port", type=int, default=8000)
    p.add_argument("--no-open", action="store_true", help="do not open the browser")
    p.set_defaults(func=cmd_dev)

    p = sub.add_parser("build", help="build dist/deck.html (single self-contained file)")
    p.add_argument("--no-freeze", action="store_true", help="keep the Tailwind CDN script (faster, needs internet)")
    p.set_defaults(func=cmd_build)

    p = sub.add_parser("export", help="build, then export dist/deck.pptx")
    p.add_argument("-o", "--output", help="output .pptx path (default: dist/deck.pptx)")
    p.add_argument("--slides", help="subset of slides, e.g. 2-4 or 1,3,5")
    p.add_argument("--png-dir", help="also keep the slide PNGs in this folder")
    p.set_defaults(func=cmd_export)

    p = sub.add_parser("check", help="find problems before exporting")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("fonts", help="manage local fonts")
    fonts_sub = p.add_subparsers(dest="fonts_command", metavar="<action>", required=True)
    add = fonts_sub.add_parser("add", help="download a Google Font for offline use")
    add.add_argument("family", help='e.g. "Inter"')
    add.add_argument("--weights", default="400", help="comma-separated, e.g. 300,400,500")
    add.set_defaults(func=cmd_fonts_add)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        parser.print_help()
        return 0
    try:
        return args.func(args) or 0
    except SlidecoderError as exc:
        ui.fatal(str(exc))
        return 1


if __name__ == "__main__":
    sys.exit(main())