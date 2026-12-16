import pytest

from slidecoder import cli, ui


def test_help_has_no_banner(capsys, monkeypatch):
    monkeypatch.delenv("FORCE_COLOR", raising=False)
    monkeypatch.setenv("NO_COLOR", "1")
    rc = cli.main([])
    out = capsys.readouterr().out
    assert rc == 0
    assert "███████╗██╗     ██╗██████╗ ███████╗" not in out
    assert "usage: slidecoder" in out


def test_init_prints_decorated_output(tmp_path, capsys, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("NO_COLOR", "1")
    rc = cli.main(["init", "my-deck"])
    out = capsys.readouterr().out

    assert rc == 0
    assert "███████╗██╗     ██╗██████╗ ███████╗" in out
    assert "$ slidecoder init my-deck" in out
    assert "[ok]  deck.config.json" in out
    assert "[ok]  theme/tokens.css" in out
    assert "[ok]  slides/01-cover.html" in out
    assert "Next steps" in out
    assert "cd my-deck" in out
    assert "slidecoder dev" in out
    assert "slidecoder check" in out
    assert "slidecoder export" in out
    assert (tmp_path / "my-deck" / "deck.config.json").is_file()


def test_force_color_emits_ansi(capsys, monkeypatch):
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.setenv("FORCE_COLOR", "1")
    ui.ok("done")
    out = capsys.readouterr().out
    assert "\033[" in out
    assert "[ok]" in out


def test_error_prints_to_stderr(tmp_path, capsys, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("NO_COLOR", "1")
    rc = cli.main(["init", "my-deck", "--template", "nonexistent"])
    err = capsys.readouterr().err
    assert rc == 1
    assert "error:" in err
