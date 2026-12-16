import pytest

from slidecoder.config import find_root, load_project
from slidecoder.errors import ConfigError


def test_defaults(make_project):
    project = load_project(make_project())
    assert (project.width, project.height) == (1280, 720)
    assert project.scale == 2.0
    assert [p.name for p in project.slide_paths()] == ["01-a.html"]


def test_finds_root_from_subfolder(make_project):
    root = make_project()
    assert find_root(root / "slides") == root.resolve()


def test_rejects_bad_canvas(make_project):
    root = make_project({"canvas": {"width": -5}})
    with pytest.raises(ConfigError):
        load_project(root)


def test_missing_config(tmp_path):
    with pytest.raises(ConfigError):
        find_root(tmp_path)