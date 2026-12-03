from pathlib import Path

from bookbuild.config import load_config
from bookbuild.validate import chapter_files, has_errors, validate, write_summary


def run(book: Path):
    return validate(book, load_config(book / "book.yaml"))


def errors(problems):
    return [str(p) for p in problems if p.level == "error"]


def chapter(book: Path, name: str, text: str) -> Path:
    p = book / "manuscript" / name
    p.write_text(text, encoding="utf-8")
    return p


def test_sample_book_is_clean(book):
    problems = run(book)
    assert not has_errors(problems), errors(problems)


def test_chapter_order_is_by_file_name(book):
    chapter(book, "10-last.md", "# Last\n")
    chapter(book, "00-first.md", "# First\n")
    names = [p.name for p in chapter_files(book / "manuscript")]
    assert names[0] == "00-first.md" and names[-1] == "10-last.md"


def test_empty_manuscript(book):
    for p in (book / "manuscript").iterdir():
        p.unlink()
    msgs = errors(run(book))
    assert len(msgs) == 1 and "no chapter files" in msgs[0]


def test_broken_book_yaml(book):
    (book / "book.yaml").write_text("title: [unclosed\n", encoding="utf-8")
    msgs = errors(run(book))
    assert any("book.yaml could not be read" in m for m in msgs)


def test_missing_image_names_file_and_line(book):
    chapter(book, "04-x.md", "# X\n\nText.\n\n![Alt](assets/images/nope.png)\n")
    msgs = errors(run(book))
    assert any("04-x.md, line 5" in m and "does not exist" in m for m in msgs)


def test_image_with_space_in_name(book):
    chapter(book, "04-x.md", "# X\n\n![Alt](assets/images/my pic.png)\n")
    assert any("contains a space" in m for m in errors(run(book)))


def test_leftover_placeholder_and_download_link(book):
    chapter(book, "04-x.md", "# X\n\n[IMAGE PLACEHOLDER: a chart]\n\n[Sheet](download:sheet.xlsx)\n")
    msgs = errors(run(book))
    assert any("line 3" in m and "IMAGE PLACEHOLDER" in m for m in msgs)
    assert any("line 5" in m and "download:" in m for m in msgs)


def test_emoji_fails_with_line(book):
    chapter(book, "04-x.md", "# X\n\nDone ✅ and \U0001F600\n")
    msgs = errors(run(book))
    assert len(msgs) == 1 and "line 3" in msgs[0] and "U+2705" in msgs[0]


def test_plain_punctuation_is_fine(book):
    chapter(book, "04-x.md", "# X\n\nCafé — “quotes” and 20€, naïve résumé.\n")
    assert not has_errors(run(book))


def test_missing_or_duplicate_title(book):
    chapter(book, "04-x.md", "Some text first.\n\n# Title\n")
    chapter(book, "05-y.md", "# One\n\n# Two\n")
    chapter(book, "06-z.md", "No heading at all.\n")
    msgs = errors(run(book))
    assert any("04-x.md" in m and "not the first thing" in m for m in msgs)
    assert any("05-y.md, line 3" in m and "more than one" in m for m in msgs)
    assert any("06-z.md" in m and "no chapter title" in m for m in msgs)


def test_page_break_directly_under_text(book):
    chapter(book, "04-x.md", "# X\n\nLast line.\n---\n\nNext.\n")
    msgs = errors(run(book))
    assert any("line 4" in m and "empty line above" in m for m in msgs)


def test_page_break_with_blank_line_is_fine(book):
    chapter(book, "04-x.md", "# X\n\nLast line.\n\n---\n\nNext.\n")
    assert not has_errors(run(book))


def test_headings_inside_code_fences_are_ignored(book):
    chapter(book, "04-x.md", "# X\n\n```markdown\n# Not a title\n---\n```\n")
    assert not has_errors(run(book))


def test_cover_image_missing(book):
    (book / "book.yaml").write_text("cover_image: assets/images/none.png\n", encoding="utf-8")
    assert any("cover_image" in m for m in errors(run(book)))


def test_unnumbered_file_is_only_a_warning(book):
    chapter(book, "extra.md", "# Extra\n")
    problems = run(book)
    assert not has_errors(problems)
    assert any(p.level == "warning" and "extra.md" in str(p) for p in problems)


def test_summary_goes_to_github_step_summary(book, tmp_path, monkeypatch):
    chapter(book, "04-x.md", "No title\n")
    summary = tmp_path / "summary.md"
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary))
    report = write_summary(run(book), ok=False)
    assert "The build stopped" in report and "Please fix" in report
    assert summary.read_text(encoding="utf-8") == report
