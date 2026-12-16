import pytest

from slidecoder.config import load_project
from slidecoder.errors import SlideError
from slidecoder.slides import load_slides


def test_front_matter(make_project):
    root = make_project(slides={
        "01-a.html": "---\ntitle: Hello\nnotes: Say hi\ncolor: red\n---\n<p>body</p>\n"
    })
    slide = load_slides(load_project(root))[0]
    assert slide.title == "Hello"
    assert slide.notes == "Say hi"
    assert slide.data == {"color": "red"}
    assert "<p>body</p>" in slide.body


def test_line_numbers_are_preserved(make_project):
    root = make_project(slides={"01-a.html": "---\ntitle: X\n---\nline4\nline5\n"})
    body = load_slides(load_project(root))[0].body
    assert body.split("\n")[3] == "line4"


def test_no_front_matter(make_project):
    root = make_project(slides={"01-a.html": "<p>plain</p>"})
    slide = load_slides(load_project(root))[0]
    assert slide.title == "" and slide.data == {}


def test_bad_yaml(make_project):
    root = make_project(slides={"01-a.html": "---\ntitle: [oops\n---\nx"})
    with pytest.raises(SlideError):
        load_slides(load_project(root))