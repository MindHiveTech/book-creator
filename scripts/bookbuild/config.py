"""Load book.yaml and turn it into Pandoc options.

Every key has a default so an untouched template builds. Unknown keys are
reported as warnings and ignored. Bad values are reported as plain-language
errors that name the key and the accepted values.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

KNOWN_KEYS = ("title", "subtitle", "author", "year", "size", "theme",
              "accent_color", "cover_image", "toc", "template")

SIZES = {
    # name: (geometry options)
    "6x9": ["paperwidth=6in", "paperheight=9in", "margin=0.75in",
            "top=0.9in", "bottom=0.9in"],
    "letter": ["letterpaper", "margin=1in"],
    "a4": ["a4paper", "margin=2.5cm"],
}
THEMES = ("light", "dark")

DEFAULTS = {
    "title": "My Book",
    "subtitle": "",
    "author": "Author Name",
    "year": "",
    "size": "6x9",
    "theme": "light",
    "accent_color": "2F6F8F",
    "cover_image": "",
    "toc": True,
    "template": "theme/template.tex",
}


@dataclass
class BookConfig:
    title: str
    subtitle: str
    author: str
    year: str
    size: str
    theme: str
    accent_color: str  # six hex digits, no leading '#'
    cover_image: str   # path relative to repo root, or ''
    toc: bool
    template: str = "theme/template.tex"  # Pandoc LaTeX template, relative to repo root
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors

    def pandoc_metadata(self, root: Path) -> list[str]:
        """Pandoc command-line options shared by the PDF and EPUB builds."""
        opts = ["-M", f"title={self.title}", "-M", f"author={self.author}",
                "-M", "lang=en"]
        if self.subtitle:
            opts += ["-M", f"subtitle={self.subtitle}"]
        if self.year:
            opts += ["-M", f"date={self.year}"]
        if self.toc:
            opts += ["--toc", "--toc-depth=2"]
        return opts

    def pandoc_pdf_variables(self, root: Path) -> list[str]:
        opts = ["-V", f"accent={self.accent_color}",
                "-V", f"fontsdir={(root / 'theme' / 'fonts').resolve()}/"]
        if self.theme == "dark":
            opts += ["-V", "dark=true"]
        for g in SIZES[self.size]:
            opts += ["-V", f"geometry={g}"]
        if self.cover_image:
            opts += ["-V", f"cover-image={(root / self.cover_image).resolve()}"]
        return opts


def _as_text(value) -> str:
    if value is None:
        return ""
    return str(value).strip()


def load_config(path: Path) -> BookConfig:
    """Read book.yaml. Never raises on bad content; look at .errors instead."""
    warnings: list[str] = []
    errors: list[str] = []
    data: dict = {}

    if not path.exists():
        warnings.append(f"{path.name} is missing, so the book uses default settings.")
    else:
        try:
            loaded = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as exc:
            line = _yaml_error_line(exc)
            where = f"line {line}" if line else "somewhere in the file"
            errors.append(
                f"{path.name} could not be read ({where}). Check that every line "
                f"looks like `key: value` and that any text with a colon is in quotes."
            )
            loaded = {}
        if not isinstance(loaded, dict):
            errors.append(f"{path.name} must be a list of `key: value` lines.")
            loaded = {}
        data = loaded

    for key in data:
        if key not in KNOWN_KEYS:
            warnings.append(
                f"{path.name}: `{key}` is not a setting this template knows, so it was ignored. "
                f"Known settings: {', '.join(KNOWN_KEYS)}."
            )

    merged = {**DEFAULTS, **{k: v for k, v in data.items() if k in KNOWN_KEYS}}

    size = _as_text(merged["size"]).lower() or DEFAULTS["size"]
    if size not in SIZES:
        errors.append(f"{path.name}: `size` is `{merged['size']}`. Use one of: 6x9, letter, a4.")
        size = DEFAULTS["size"]

    theme = _as_text(merged["theme"]).lower() or DEFAULTS["theme"]
    if theme not in THEMES:
        errors.append(f"{path.name}: `theme` is `{merged['theme']}`. Use light or dark.")
        theme = DEFAULTS["theme"]

    accent = _as_text(merged["accent_color"]).lstrip("#").upper() or DEFAULTS["accent_color"]
    if not re.fullmatch(r"[0-9A-F]{6}", accent):
        errors.append(
            f"{path.name}: `accent_color` is `{merged['accent_color']}`. Use six hex digits "
            f"such as \"2F6F8F\" (put it in quotes)."
        )
        accent = DEFAULTS["accent_color"]

    toc = merged["toc"]
    if isinstance(toc, str):
        toc = toc.strip().lower() in ("true", "yes", "on", "1")
    toc = bool(toc)

    title = _as_text(merged["title"]) or DEFAULTS["title"]
    author = _as_text(merged["author"]) or DEFAULTS["author"]

    return BookConfig(
        title=title,
        subtitle=_as_text(merged["subtitle"]),
        author=author,
        year=_as_text(merged["year"]),
        size=size,
        theme=theme,
        accent_color=accent,
        cover_image=_as_text(merged["cover_image"]).replace("\\", "/"),
        toc=toc,
        template=_as_text(merged["template"]).replace("\\", "/") or DEFAULTS["template"],
        warnings=warnings,
        errors=errors,
    )


def _yaml_error_line(exc: yaml.YAMLError) -> int | None:
    mark = getattr(exc, "problem_mark", None)
    if mark is not None:
        return mark.line + 1
    return None
