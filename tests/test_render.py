import pytest

from slidecoder.config import load_project
from slidecoder.errors import RenderError
from slidecoder.render import make_env, render_slide
from slidecoder.scaffold import init_project
from slidecoder.slides import load_slides


def _render_first(root):
    project = load_project(root)
    slide = load_slides(project)[0]
    return render_slide(make_env(project), slide, project)


def test_front_matter_and_macro(make_project):
    root = make_project(
        slides={"01-a.html": "---\nname: World\n---\n{% from 'components/hi.html' import hi %}{{ hi(name) }}"},
        files={"components/hi.html": "{% macro hi(n) %}Hello {{ n }}{% endmacro %}"},
    )
    assert "Hello World" in _render_first(root)


def test_undefined_variable_names_the_slide(make_project):
    root = make_project(slides={"01-a.html": "{{ nope }}"})
    with pytest.raises(RenderError) as err:
        _render_first(root)
    assert "01-a.html" in str(err.value)


def test_values_are_escaped(make_project):
    root = make_project(slides={"01-a.html": "---\nv: '<300ms'\n---\n{{ v }}"})
    assert "&lt;300ms" in _render_first(root)


def test_blank_template_renders(tmp_path):
    dest = init_project(str(tmp_path / "demo"))
    project = load_project(dest)
    env = make_env(project)
    for slide in load_slides(project):
        assert render_slide(env, slide, project).strip()


def test_assembled_html_includes_fullscreen_mode(make_project):
    from slidecoder.assemble import assemble

    root = make_project()
    project = load_project(root)
    html = assemble(project, '<section class="sc-slide">hi</section>', tailwind="frozen")
    assert 'id="sc-fs"' in html
    assert "toggleFullscreen" in html
    assert "sc-present" in html