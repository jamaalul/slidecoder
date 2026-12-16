import json

import pytest


@pytest.fixture
def make_project(tmp_path):
    def _make(config=None, slides=None, files=None):
        cfg = {"title": "Test deck", **(config or {})}
        (tmp_path / "deck.config.json").write_text(json.dumps(cfg), encoding="utf-8")
        for name, text in (slides or {"01-a.html": "<p>a</p>"}).items():
            path = tmp_path / "slides" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        for name, text in (files or {}).items():
            path = tmp_path / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        return tmp_path

    return _make