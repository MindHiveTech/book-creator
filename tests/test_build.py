import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from bookbuild.build import assemble, epub_stylesheet, main
from bookbuild.config import load_config

HAVE_TOOLS = shutil.which("pandoc") and shutil.which("lualatex")


def test_assemble_joins_in_order(book):
    (book / "manuscript" / "00-zero.md").write_text("# Zero\n\nFirst.", encoding="utf-8")
    out = assemble(book, book / "build")
    text = out.read_text(encoding="utf-8")
    assert text.startswith("# Zero\n\nFirst.\n")
    assert text.index("# Start Here") < text.index("# Writing Your Book")


def test_epub_css_gets_accent(book):
    cfg = load_config(book / "book.yaml")
    css = epub_stylesheet(book, book / "build", cfg).read_text(encoding="utf-8")
    assert "#2F6F8F" in css and "{{accent}}" not in css


def test_validate_command_fails_on_bad_book(book, capsys):
    (book / "manuscript" / "99-bad.md").write_text("no title\n", encoding="utf-8")
    assert main(["validate", "--root", str(book)]) == 1
    assert "no chapter title" in capsys.readouterr().out


@pytest.mark.skipif(not HAVE_TOOLS, reason="pandoc and lualatex are needed for a full build")
def test_full_build_produces_pdf_and_epub(book):
    assert main(["build", "--root", str(book)]) == 0
    assert (book / "dist" / "book.pdf").stat().st_size > 20_000
    assert (book / "dist" / "book.epub").stat().st_size > 5_000
