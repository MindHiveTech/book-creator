from pathlib import Path

from bookbuild.build import common_args
from bookbuild.config import load_config
from bookbuild.validate import validate


def errors(book):
    return [str(p) for p in validate(book, load_config(book / "book.yaml")) if p.level == "error"]


def test_default_template(book):
    cfg = load_config(book / "book.yaml")
    assert cfg.template == "theme/template.tex"
    assert not errors(book)


def test_bundled_looks_are_accepted(book):
    for look in ("plain", "eisvogel"):
        (book / "book.yaml").write_text(f"template: theme/looks/{look}.tex\n", encoding="utf-8")
        assert load_config(book / "book.yaml").template == f"theme/looks/{look}.tex"
        assert not errors(book), look


def test_missing_template_file_is_a_plain_error(book):
    (book / "book.yaml").write_text("template: theme/looks/nope.tex\n", encoding="utf-8")
    msgs = errors(book)
    assert any("no file there" in m for m in msgs)


def test_template_must_be_tex_inside_repo(book):
    (book / "book.yaml").write_text("template: ../outside.tex\n", encoding="utf-8")
    assert any("not a .tex file inside this repository" in m for m in errors(book))
    (book / "book.yaml").write_text("template: theme/epub.css\n", encoding="utf-8")
    assert any("not a .tex file inside this repository" in m for m in errors(book))


def test_variables_file_is_passed_when_present(book):
    cfg = load_config(book / "book.yaml")
    src = book / "build" / "book.md"
    assert not any(a.startswith("--metadata-file=") for a in common_args(book, src, cfg))
    (book / "theme" / "variables.yaml").write_text("titlepage: true\n", encoding="utf-8")
    assert any(a.endswith("theme/variables.yaml") for a in common_args(book, src, cfg))
