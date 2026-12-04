import base64
import shutil
from pathlib import Path

import pytest

from bookbuild.importer import clean_heading_text, import_file, inbox_files, slugify, split_lines
from bookbuild.validate import has_errors, validate
from bookbuild.config import load_config

ROOT = Path(__file__).resolve().parents[1]
PNG_B64 = base64.b64encode((ROOT / "assets" / "images" / "sample-figure.png").read_bytes()).decode()


def google_export(with_preamble=True) -> str:
    pre = "Words before any chapter\\!\n\n" if with_preamble else ""
    return (
        f"{pre}# **1\\. The Beginning**\n\nHello\\! Line one.  \nLine two.\n\n![][image1]\n\n"
        "Right above a rule\n---\n\nAfter.\n\n## Inside section\n\n"
        "# Chapter Two: What's *next*\n\n![Described][image2]\n\n```\n# not a heading\n```\n\n"
        f"[image1]: <data:image/png;base64,{PNG_B64}>\n\n[image2]: <data:image/png;base64,{PNG_B64}>\n"
    )


def test_slug_and_heading_cleanup():
    assert slugify("**1\\. The Beginning**") == "1-the-beginning"
    assert slugify("What's *next* (and why)?") == "what-s-next-and-why"
    assert clean_heading_text("**1\\. The Beginning**") == "1. The Beginning"


def test_split_promotes_h2_when_single_h1():
    chapters, preamble, notes = split_lines("# Book Title\n\nintro\n\n## One\n\na\n\n### Sub\n\n## Two\n\nb\n")
    assert [c[1] for c in chapters] == ["One", "Two"]
    assert "## Sub" in chapters[0][2]
    assert any("book title" in n for n in notes)
    assert "intro" in "\n".join(preamble)


def test_split_ignores_headings_in_code_fences():
    chapters, _, _ = split_lines("# A\n\n```\n# not one\n```\n\n# B\n")
    assert [c[1] for c in chapters] == ["A", "B"]


def test_import_google_export(book):
    (book / "inbox").mkdir()
    (book / "inbox" / "My Great Book.md").write_text(google_export(), encoding="utf-8")
    report = import_file(book, book / "inbox" / "My Great Book.md", stamp="20260101-0000")

    names = sorted(p.name for p in (book / "manuscript").iterdir())
    assert names == ["00-front-matter.md", "01-1-the-beginning.md", "02-chapter-two-what-s-next.md"]
    assert "The three sample chapters were removed." in report.notes

    ch1 = (book / "manuscript" / "01-1-the-beginning.md").read_text(encoding="utf-8")
    assert ch1.startswith("# 1. The Beginning\n\n")
    assert "![](assets/images/1-the-beginning-1.png)" in ch1
    assert "Right above a rule\n\n---\n" in ch1
    assert "[image1]:" not in ch1
    assert (book / "assets" / "images" / "1-the-beginning-1.png").read_bytes()[:4] == b"\x89PNG"
    assert report.images == ["1-the-beginning-1.png", "chapter-two-what-s-next-1.png"]
    assert any("has no description" in w for w in report.warnings)
    assert not any("chapter-two-what-s-next-1.png" in w and "description" in w for w in report.warnings)

    # the export itself is archived, nothing is left in the inbox
    assert not (book / "inbox" / "My Great Book.md").exists()
    assert (book / "archive" / "20260101-0000-My Great Book.md").exists()

    # the result passes the manuscript checks
    problems = validate(book, load_config(book / "book.yaml"))
    assert not has_errors(problems), [str(p) for p in problems]


def test_import_archives_edited_chapters(book):
    (book / "manuscript" / "05-mine.md").write_text("# Mine\n\nKeep me.\n", encoding="utf-8")
    (book / "inbox").mkdir()
    (book / "inbox" / "new.md").write_text("# One\n\ntext\n\n# Two\n\nmore\n", encoding="utf-8")
    report = import_file(book, book / "inbox" / "new.md", stamp="20260101-0000")
    assert sorted(p.name for p in (book / "manuscript").iterdir()) == ["01-one.md", "02-two.md"]
    archived = book / "archive" / "20260101-0000-manuscript"
    assert sorted(p.name for p in archived.iterdir()) == ["01-start-here.md", "02-writing-your-book.md",
                                                           "03-when-you-are-ready.md", "05-mine.md"]
    assert any("05-mine.md" in a for a in report.archived)


def test_import_without_headings_makes_one_chapter(book):
    (book / "inbox").mkdir()
    (book / "inbox" / "notes.md").write_text("Just text.\n\nMore text.\n", encoding="utf-8")
    report = import_file(book, book / "inbox" / "notes.md", stamp="20260101-0000")
    assert report.chapters == ["01-notes.md"]
    assert (book / "manuscript" / "01-notes.md").read_text(encoding="utf-8").startswith("# notes\n")


def test_import_reports_emoji(book):
    (book / "inbox").mkdir()
    (book / "inbox" / "e.md").write_text("# One\n\nDone ✅\n", encoding="utf-8")
    report = import_file(book, book / "inbox" / "e.md", stamp="20260101-0000")
    assert any("line 3" in w and "emoji" in w for w in report.warnings)


def test_inbox_skips_readme(book):
    (book / "inbox").mkdir()
    (book / "inbox" / "README.md").write_text("how to\n", encoding="utf-8")
    (book / "inbox" / "a.md").write_text("# A\n", encoding="utf-8")
    assert [p.name for p in inbox_files(book)] == ["a.md"]


@pytest.mark.skipif(shutil.which("pandoc") is None, reason="pandoc needed for .docx")
def test_import_docx(book, tmp_path):
    import subprocess
    src = tmp_path / "src.md"
    src.write_text("# Title\n\n## One\n\n![Pic](assets/images/sample-figure.png)\n\n## Two\n\ntext\n", encoding="utf-8")
    (book / "inbox").mkdir()
    subprocess.run(["pandoc", str(src), f"--resource-path={book}", "-o", str(book / "inbox" / "From Word.docx")], check=True)
    report = import_file(book, book / "inbox" / "From Word.docx", stamp="20260101-0000")
    assert report.chapters == ["01-one.md", "02-two.md"]
    assert report.images == ["one-1.png"]
    assert "![Pic](assets/images/one-1.png)" in (book / "manuscript" / "01-one.md").read_text(encoding="utf-8")


def real_book(book: Path) -> None:
    """A manuscript the author has already imported or edited (not the samples)."""
    for p in (book / "manuscript").iterdir():
        p.unlink()
    (book / "manuscript" / "01-the-start.md").write_text("# The Start\n\nold start\n", encoding="utf-8")
    (book / "manuscript" / "02-the-middle.md").write_text("# The Middle\n\nold middle\n", encoding="utf-8")
    (book / "manuscript" / "03-the-end.md").write_text("# The End\n\nold end\n", encoding="utf-8")


def test_single_chapter_upload_replaces_matching_chapter(book):
    real_book(book)
    (book / "inbox").mkdir()
    (book / "inbox" / "middle v2.md").write_text(
        f"# **The Middle**\n\nnew middle\n\n## A section\n\n## Another\n\n![Pic][image1]\n\n"
        f"[image1]: <data:image/png;base64,{PNG_B64}>\n", encoding="utf-8")
    report = import_file(book, book / "inbox" / "middle v2.md", stamp="20260101-0000")
    assert sorted(p.name for p in (book / "manuscript").iterdir()) == ["01-the-start.md", "02-the-middle.md", "03-the-end.md"]
    middle = (book / "manuscript" / "02-the-middle.md").read_text(encoding="utf-8")
    assert "new middle" in middle and "## A section" in middle   # sections were not promoted to chapters
    assert "![Pic](assets/images/the-middle-1.png)" in middle
    assert (book / "manuscript" / "01-the-start.md").read_text(encoding="utf-8") == "# The Start\n\nold start\n"
    assert any("02-the-middle.md` was replaced" in n for n in report.notes)
    assert (book / "archive" / "20260101-0000-manuscript" / "02-the-middle.md").read_text(encoding="utf-8") == "# The Middle\n\nold middle\n"
    assert not (book / "archive" / "20260101-0000-manuscript" / "01-the-start.md").exists()


def test_single_new_chapter_is_added_at_the_end(book):
    real_book(book)
    (book / "inbox").mkdir()
    (book / "inbox" / "epilogue.md").write_text("A note above.\n\n# Epilogue\n\nlast words\n", encoding="utf-8")
    report = import_file(book, book / "inbox" / "epilogue.md", stamp="20260101-0000")
    assert sorted(p.name for p in (book / "manuscript").iterdir()) == ["01-the-start.md", "02-the-middle.md", "03-the-end.md", "04-epilogue.md"]
    text = (book / "manuscript" / "04-epilogue.md").read_text(encoding="utf-8")
    assert text.startswith("# Epilogue\n\nA note above.\n\nlast words")
    assert any("04-epilogue.md` was added" in n for n in report.notes)
    assert not (book / "archive" / "20260101-0000-manuscript").exists()


def test_whole_book_reupload_replaces_everything(book):
    real_book(book)
    (book / "inbox").mkdir()
    (book / "inbox" / "book.md").write_text("# The Start\n\nv2\n\n# The End\n\nv2\n", encoding="utf-8")
    import_file(book, book / "inbox" / "book.md", stamp="20260101-0000")
    assert sorted(p.name for p in (book / "manuscript").iterdir()) == ["01-the-start.md", "02-the-end.md"]
    assert sorted(p.name for p in (book / "archive" / "20260101-0000-manuscript").iterdir()) == ["01-the-start.md", "02-the-middle.md", "03-the-end.md"]


def test_title_heading_is_promoted_after_first_import_only_when_it_matches_book_yaml(book):
    real_book(book)
    (book / "book.yaml").write_text('title: "My Memoir"\n', encoding="utf-8")
    (book / "inbox").mkdir()
    (book / "inbox" / "whole.md").write_text("# My Memoir\n\n## The Start\n\nv3\n\n## The End\n\nv3\n", encoding="utf-8")
    import_file(book, book / "inbox" / "whole.md", stamp="20260101-0000")
    assert sorted(p.name for p in (book / "manuscript").iterdir()) == ["01-the-start.md", "02-the-end.md"]


def test_first_import_of_one_chapter_book_replaces_samples(book):
    (book / "inbox").mkdir()
    (book / "inbox" / "short.md").write_text("# Only Chapter\n\ntext\n", encoding="utf-8")
    report = import_file(book, book / "inbox" / "short.md", stamp="20260101-0000")
    assert sorted(p.name for p in (book / "manuscript").iterdir()) == ["01-only-chapter.md"]
    assert "The three sample chapters were removed." in report.notes
