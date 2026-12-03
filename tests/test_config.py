from pathlib import Path

from bookbuild.config import DEFAULTS, load_config


def write(tmp_path: Path, text: str) -> Path:
    p = tmp_path / "book.yaml"
    p.write_text(text, encoding="utf-8")
    return p


def test_missing_file_uses_defaults(tmp_path):
    cfg = load_config(tmp_path / "book.yaml")
    assert cfg.ok
    assert cfg.title == DEFAULTS["title"]
    assert cfg.size == "6x9" and cfg.theme == "light" and cfg.toc is True
    assert any("missing" in w for w in cfg.warnings)


def test_sample_book_yaml_is_valid():
    cfg = load_config(Path(__file__).resolve().parents[1] / "book.yaml")
    assert cfg.ok and not cfg.warnings
    assert cfg.cover_image == "assets/images/cover.png"


def test_unknown_key_is_a_warning_not_an_error(tmp_path):
    cfg = load_config(write(tmp_path, "title: X\nfont: Comic Sans\n"))
    assert cfg.ok
    assert any("`font`" in w and "ignored" in w for w in cfg.warnings)


def test_broken_yaml_reports_line(tmp_path):
    cfg = load_config(write(tmp_path, "title: Fine\nsubtitle: this: breaks\n"))
    assert not cfg.ok
    assert "line 2" in cfg.errors[0]


def test_bad_size_theme_and_colour(tmp_path):
    cfg = load_config(write(tmp_path, "size: 6x8\ntheme: sepia\naccent_color: blue\n"))
    assert len(cfg.errors) == 3
    assert "6x9, letter, a4" in cfg.errors[0]
    assert "light or dark" in cfg.errors[1]
    assert "six hex digits" in cfg.errors[2]
    # falls back to defaults so later steps still have usable values
    assert cfg.size == "6x9" and cfg.theme == "light" and cfg.accent_color == "2F6F8F"


def test_colour_hash_and_case_are_normalised(tmp_path):
    cfg = load_config(write(tmp_path, 'accent_color: "#8f3a2f"\n'))
    assert cfg.ok and cfg.accent_color == "8F3A2F"


def test_toc_accepts_words(tmp_path):
    assert load_config(write(tmp_path, "toc: no\n")).toc is False
    assert load_config(write(tmp_path, "toc: false\n")).toc is False
    assert load_config(write(tmp_path, "toc: yes\n")).toc is True


def test_year_and_numbers_become_text(tmp_path):
    cfg = load_config(write(tmp_path, "year: 2026\ntitle: 1984\n"))
    assert cfg.year == "2026" and cfg.title == "1984"


def test_pandoc_options(tmp_path):
    cfg = load_config(write(tmp_path, "theme: dark\nsize: a4\ntoc: false\ncover_image: assets/images/cover.png\n"))
    meta = cfg.pandoc_metadata(tmp_path)
    assert "--toc" not in meta
    pdf = " ".join(cfg.pandoc_pdf_variables(tmp_path))
    assert "dark=true" in pdf and "geometry=a4paper" in pdf and "cover-image=" in pdf
