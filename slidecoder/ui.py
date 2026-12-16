from __future__ import annotations

import os
import sys
from typing import TextIO

BANNER_TOP = """\
   ███████╗██╗     ██╗██████╗ ███████╗
   ██╔════╝██║     ██║██╔══██╗██╔════╝
   ███████╗██║     ██║██║  ██║█████╗
   ╚════██║██║     ██║██║  ██║██╔══╝
   ███████║███████╗██║██████╔╝███████╗
   ╚══════╝╚══════╝╚═╝╚═════╝ ╚══════╝"""

BANNER_BOTTOM = """\
          ██████╗ ██████╗ ██████╗ ███████╗██████╗
         ██╔════╝██╔═══██╗██╔══██╗██╔════╝██╔══██╗
         ██║     ██║   ██║██║  ██║█████╗  ██████╔╝
         ██║     ██║   ██║██║  ██║██╔══╝  ██╔══██╗
         ╚██████╗╚██████╔╝██████╔╝███████╗██║  ██║
          ╚═════╝ ╚═════╝ ╚═════╝ ╚══════╝╚═╝  ╚═╝"""

_VT_ENABLED = False


def _enable_windows_vt() -> None:
    global _VT_ENABLED
    if _VT_ENABLED or sys.platform != "win32":
        return
    _VT_ENABLED = True
    try:
        import ctypes

        kernel32 = ctypes.windll.kernel32
        for handle_id in (-11, -12):  # STD_OUTPUT_HANDLE, STD_ERROR_HANDLE
            handle = kernel32.GetStdHandle(handle_id)
            mode = ctypes.c_uint()
            if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                kernel32.SetConsoleMode(handle, mode.value | 0x0004)
    except Exception:
        pass


def _ensure_utf8(stream: TextIO) -> None:
    if not (hasattr(stream, "isatty") and stream.isatty()):
        return
    encoding = getattr(stream, "encoding", "") or ""
    if encoding.lower().replace("-", "") != "utf8" and hasattr(stream, "reconfigure"):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def use_color(stream: TextIO | None = None) -> bool:
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("FORCE_COLOR"):
        return True
    target = sys.stdout if stream is None else stream
    if not (hasattr(target, "isatty") and target.isatty()):
        return False
    _enable_windows_vt()
    return True


def style(text: str, *codes: str, stream: TextIO | None = None) -> str:
    if not codes or not use_color(stream):
        return text
    return f"\033[{';'.join(codes)}m{text}\033[0m"


def bold(text: str, stream: TextIO | None = None) -> str:
    return style(text, "1", stream=stream)


def dim(text: str, stream: TextIO | None = None) -> str:
    return style(text, "2", stream=stream)


def cyan(text: str, stream: TextIO | None = None) -> str:
    return style(text, "36", stream=stream)


def bright_cyan(text: str, stream: TextIO | None = None) -> str:
    return style(text, "1", "96", stream=stream)


def green(text: str, stream: TextIO | None = None) -> str:
    return style(text, "1", "92", stream=stream)


def yellow(text: str, stream: TextIO | None = None) -> str:
    return style(text, "1", "93", stream=stream)


def red(text: str, stream: TextIO | None = None) -> str:
    return style(text, "1", "91", stream=stream)


def format_banner(version: str | None = None, stream: TextIO | None = None) -> str:
    target = sys.stdout if stream is None else stream
    _ensure_utf8(target)
    top = bright_cyan(BANNER_TOP, stream=target)
    bottom = cyan(BANNER_BOTTOM, stream=target)
    return f"\n{top}\n{bottom}\n"


def print_banner(version: str | None = None) -> None:
    print(format_banner(version=version))


def command_line(cmd: str) -> None:
    _ensure_utf8(sys.stdout)
    print(f"   {dim('$')} {bold(cmd)}\n")


def ok(msg: str) -> None:
    _ensure_utf8(sys.stdout)
    print(f"   {green('[ok]')}  {msg}")


def warn(msg: str) -> None:
    _ensure_utf8(sys.stdout)
    print(f"   {yellow('[warn]')}  {msg}")


def err(msg: str, *, stream: TextIO | None = None) -> None:
    target = sys.stdout if stream is None else stream
    _ensure_utf8(target)
    print(f"   {red('[error]')} {msg}", file=target)


def hint(msg: str) -> None:
    _ensure_utf8(sys.stdout)
    print(f"   {dim(msg)}")


def fatal(msg: str) -> None:
    _ensure_utf8(sys.stderr)
    print(f"{red('error:', stream=sys.stderr)} {msg}", file=sys.stderr)


def next_steps(items: list[tuple[str, str]]) -> None:
    _ensure_utf8(sys.stdout)
    print(f"\n   {bold('Next steps')}")
    width = max((len(cmd) for cmd, _ in items), default=0) + 4
    for cmd, desc in items:
        if desc:
            print(f"     {cyan(cmd.ljust(width))}{dim(desc)}")
        else:
            print(f"     {cyan(cmd)}")
    print()
