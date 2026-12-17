<div align="center">

```text
   ███████╗██╗     ██╗██████╗ ███████╗   ██████╗ ██████╗ ██████╗ ███████╗██████╗
   ██╔════╝██║     ██║██╔══██╗██╔════╝  ██╔════╝██╔═══██╗██╔══██╗██╔════╝██╔══██╗
   ███████╗██║     ██║██║  ██║█████╗    ██║     ██║   ██║██║  ██║█████╗  ██████╔╝
   ╚════██║██║     ██║██║  ██║██╔══╝    ██║     ██║   ██║██║  ██║██╔══╝  ██╔══██╗
   ███████║███████╗██║██████╔╝███████╗  ╚██████╗╚██████╔╝██████╔╝███████╗██║  ██║
   ╚══════╝╚══════╝╚═╝╚═════╝ ╚══════╝    ╚═════╝ ╚═════╝ ╚═════╝ ╚══════╝╚═╝  ╚═╝
```

**Build slide decks with HTML, Tailwind CSS v4, and Jinja — preview live and export pixel-exact PPTX.**

![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![Tailwind CSS v4](https://img.shields.io/badge/tailwind-v4-06B6D4?logo=tailwindcss&logoColor=white)
![Playwright](https://img.shields.io/badge/playwright-chromium-2EAD33?logo=playwright&logoColor=white)
![PPTX Export](https://img.shields.io/badge/export-PPTX-D24726)

</div>

---

**Ever asked an AI to make you a PowerPoint and got pure slop back?** Overlapping text, boxes drifting off the slide, a layout that looks like it was arranged in the dark.

It's not entirely the AI's fault. Models have seen mountains of HTML and CSS, but far less hand-built PowerPoint code. And PowerPoint shapes are mostly placed by exact coordinates, so the AI has to guess where everything goes without seeing the result.

HTML has grid and flexbox. The AI describes *how* things should be arranged, and the browser does the math.

**So let your AI write what it's good at.** Build slides in HTML, preview them live, catch overflow with `slidecoder check`, and export a PPTX that looks just like your browser.

---

## Features

- **Web-native authoring** — Write slides in HTML with Tailwind CSS v4 utilities, Jinja layouts/macros, and YAML front matter.
- **Live-reloading dev server** — Instant browser reload on save, slide overview grid, and layout guides.
- **Offline-ready builds** — Uses Tailwind CDN during editing and freezes compiled CSS into a single self-contained `dist/deck.html`.
- **Pre-export linting** — `slidecoder check` catches missing assets, failed fonts, missing slide titles, and content overflowing the canvas.
- **Pixel-exact PPTX export** — Captures each slide via headless Chromium into `dist/deck.pptx` (with speaker notes preserved).

> [!NOTE]
> Each exported PPTX slide is a static, pixel-exact image of the rendered HTML slide (not editable PowerPoint shapes).

---

## Installation

Requires **Python 3.10+** and Chromium via Playwright.

```bash
git clone https://github.com/jamaalul/slidecoder
cd slidecoder
python -m venv .venv
```

Activate the virtual environment:

```powershell
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

Install `slidecoder` and Playwright's Chromium browser:

```bash
pip install -e .
playwright install chromium
```

### Use globally without activating `.venv`

- **PowerShell function** (recommended on Windows — keeps `PATH` clean): add to `$PROFILE`:
  ```powershell
  function slidecoder { & "C:\path\to\slidecoder\.venv\Scripts\slidecoder.exe" @args }
  ```
- **Or install with `uv` / `pipx`**:
  ```bash
  uv tool install -e .
  # or: pipx install -e .
  ```
- **Or add `.venv\Scripts` to your User `PATH`** (Windows PowerShell, then open a new terminal):
  ```powershell
  $bin = "$PWD\.venv\Scripts"
  $old = [Environment]::GetEnvironmentVariable("Path", "User")
  if ($old -notlike "*$bin*") {
      [Environment]::SetEnvironmentVariable("Path", "$old;$bin", "User")
  }
  ```

---

## Quick Start

```bash
slidecoder init my-deck
cd my-deck

# Optional: download a Google Font for offline use
slidecoder fonts add Inter --weights 300,400,500

# Start the live-reloading preview server (http://127.0.0.1:8000/)
slidecoder dev

# Lint slides before exporting
slidecoder check

# Build dist/deck.html and export dist/deck.pptx
slidecoder export
```

---

## CLI Reference

| Command | Description |
|---|---|
| `slidecoder init <name> [--template NAME]` | Scaffold a new slide project (use `.` for the current folder) |
| `slidecoder dev [--port N] [--no-open]` | Start the live-reloading preview server (default port `8000`) |
| `slidecoder build [--no-freeze]` | Build `dist/deck.html` as a single self-contained file |
| `slidecoder export [-o FILE] [--slides SPEC] [--png-dir DIR]` | Build and export `dist/deck.pptx` (e.g. `--slides 2-4` or `1,3,5`) |
| `slidecoder check` | Check for missing files, failed fonts, overflowing elements, and missing titles |
| `slidecoder fonts add <family> [--weights LIST]` | Download Google Font `.woff2` files into `theme/fonts/` and update `theme/fonts.css` |

---

## Writing Slides

Each file in `slides/` supports YAML front matter followed by Jinja/HTML:

```html
---
title: Numbers
notes: Speaker notes (exported into PPTX, hidden from the HTML view).
stats:
  - { value: "32", label: "Languages" }
---
{% extends "layouts/slide.html" %}
{% from "components/button.html" import button %}

{% block content %}
  {% for s in stats %}
    <p>{{ s.value }} — {{ s.label }}</p>
  {% endfor %}
  {% call button("filled") %}Click{% endcall %}
{% endblock %}
```

### Preview Shortcuts

| Key / Query | Action |
|---|---|
| `←` / `→` | Navigate between slides |
| `F` | Toggle fullscreen presentation mode |
| `G` | Toggle slide overview grid |
| `M` | Toggle layout guides |
| `?export=1` | Preview the exact viewport captured during export |

---

## Project Layout

```text
my-deck/
├── deck.config.json     # Title, canvas size, export scale, pinned Tailwind version
├── theme/
│   ├── tokens.css       # @theme design tokens (fonts, colors, spacing)
│   ├── base.css         # Base slide styles
│   ├── fonts.css        # @font-face rules (managed by `slidecoder fonts add`)
│   └── fonts/           # Local .woff2 font files
├── layouts/             # Parent Jinja templates (e.g. slide.html)
├── components/          # Reusable Jinja macros (e.g. button.html)
├── slides/              # One file per slide (YAML front matter + Jinja/HTML)
├── assets/
│   └── images/          # Local images (referenced as assets/images/...)
└── dist/                # Generated deck.html and deck.pptx
```

---

## Configuration

`deck.config.json` controls canvas dimensions, export resolution, theme stylesheets, and the pinned Tailwind CSS v4 version:

```json
{
  "title": "My Deck",
  "canvas": {
    "width": 1280,
    "height": 720
  },
  "export": {
    "scale": 2
  },
  "tailwind_version": "4.1.2",
  "theme": [
    "theme/fonts.css",
    "theme/tokens.css",
    "theme/base.css"
  ],
  "slides": []
}
```

- **Asset paths** in slides are relative to the project root (for example `assets/images/logo.png`).
- **Tailwind version**: pin an exact `X.Y.Z` version in `deck.config.json` so builds remain reproducible.
- **PowerPoint file lock**: close `dist/deck.pptx` in PowerPoint before running `slidecoder export` again.

---

## Development

Install development dependencies and run the test suite:

```bash
pip install -e ".[dev]"
pytest
```
