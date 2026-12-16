# slidecoder

Build slide decks with HTML, Tailwind CSS v4 and Jinja, preview them live, and export them to PPTX.
Each PPTX slide is a static, pixel-exact image of the HTML slide (not editable).

## Install

```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .
playwright install chromium
```

## Quick start

```
slidecoder init my-deck
cd my-deck
slidecoder fonts add Inter --weights 300,400,500
slidecoder dev          # live preview at http://127.0.0.1:8000/
slidecoder check        # find problems
slidecoder export       # dist/deck.pptx (also builds dist/deck.html)
```

## Commands

| Command | What it does |
|---|---|
| `init <name> [--template blank\|elevenlabs]` | Scaffold a project |
| `dev [--port N] [--no-open]` | Live-reloading preview |
| `build [--no-freeze]` | Single self-contained `dist/deck.html` |
| `export [-o FILE] [--slides 2-4] [--png-dir DIR]` | Build, then write the PPTX |
| `check` | Missing files, failed fonts, overflowing content, missing titles |
| `fonts add <family> --weights 300,400` | Download a Google Font for offline use |

## Project layout

```
deck.config.json   title, canvas size, export scale, pinned Tailwind version
theme/             tokens.css (@theme), base.css, fonts.css, fonts/
components/        Jinja macros
layouts/           parent templates
slides/            one file per slide: YAML front matter + Jinja/HTML
assets/            images
dist/              generated output
```

## Writing a slide

```html
---
title: Numbers
notes: Speaker notes (go into the PPTX, not the HTML).
stats:
  - { value: "32", label: "Languages" }
---
{% extends "layouts/slide.html" %}
{% from "components/button.html" import button %}

{% block content %}
  {% for s in stats %}<p>{{ s.value }}</p>{% endfor %}
  {% call button("filled") %}Click{% endcall %}
{% endblock %}
```

Preview keys: arrows (navigate), `G` (overview), `M` (guides). Add `?export=1` to the URL to see exactly what the exporter captures.

## Notes

- Tailwind runs from the CDN while editing; `build` freezes its CSS so the result works offline.
- Asset paths are relative to the project root (for example `assets/images/logo.png`).
- Close the PPTX in PowerPoint before exporting again.