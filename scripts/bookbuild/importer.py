"""Turn an exported manuscript (Google Docs Markdown, or a .docx) into chapter files.

The author uploads the export to inbox/. This module splits it into one file
per chapter in manuscript/, pulls embedded pictures out into assets/images/,
tidies the few things Google's export does that the build would reject, and
writes a plain-language report. It only uses the standard library.
"""
from __future__ import annotations

import base64
import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from .config import load_config
from .validate import is_emoji

SAMPLE_CHAPTERS = {"01-start-here.md", "02-writing-your-book.md", "03-when-you-are-ready.md"}
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
FENCE_RE = re.compile(r"^(```|~~~)")
REF_IMAGE_RE = re.compile(r"!\[([^\]]*)\]\[([^\]]+)\]")
INLINE_IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)]*)\)")
REF_DEF_RE = re.compile(r"^\[([^\]]+)\]:\s*<?([^>\s]+)>?\s*$")
DATA_URI_RE = re.compile(r"^data:image/([a-z0-9.+-]+);base64,(.+)$", re.I | re.S)
EXTENSIONS = {"png": "png", "jpeg": "jpg", "jpg": "jpg", "gif": "gif", "webp": "webp", "svg+xml": "svg"}


@dataclass
class ImportReport:
    source: str
    chapters: list[str] = field(default_factory=list)
    images: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    archived: list[str] = field(default_factory=list)

    def markdown(self) -> str:
        out = [f"## Imported `{self.source}`", ""]
        out.append(f"{len(self.chapters)} chapter file(s) written to `manuscript/`:")
        out += [f"- `{c}`" for c in self.chapters]
        if self.images:
            out += ["", f"{len(self.images)} picture(s) saved to `assets/images/`:"]
            out += [f"- `{i}`" for i in self.images]
        if self.archived:
            out += ["", "Moved out of the way (nothing is deleted):"]
            out += [f"- `{a}`" for a in self.archived]
        if self.notes:
            out += ["", "### What the import changed"] + [f"- {n}" for n in self.notes]
        if self.warnings:
            out += ["", "### Please check"] + [f"- {w}" for w in self.warnings]
        out += ["", "The book now builds from these files. Open `manuscript/` to edit them."]
        return "\n".join(out) + "\n"


def slugify(text: str, fallback: str = "chapter") -> str:
    text = re.sub(r"\\(.)", r"\1", text)                 # drop Google's backslash escapes
    text = re.sub(r"[*_`]+", "", text)                    # drop emphasis marks
    text = re.sub(r"[^A-Za-z0-9]+", "-", text.lower()).strip("-")
    return text[:40].rstrip("-") or fallback


def clean_heading_text(text: str) -> str:
    """`**1\\. Title**` -> `1. Title`; headings are already bold in the book."""
    text = text.strip()
    if text.startswith("**") and text.endswith("**") and len(text) > 4:
        text = text[2:-2].strip()
    return re.sub(r"\\([.!\-*_#()\[\]+])", r"\1", text)


def inbox_files(root: Path) -> list[Path]:
    inbox = root / "inbox"
    if not inbox.is_dir():
        return []
    return sorted(p for p in inbox.iterdir()
                  if p.suffix.lower() in (".md", ".docx") and not p.name.lower().startswith("readme")
                  and not p.name.startswith("."))


def docx_to_markdown(path: Path, workdir: Path) -> str:
    """Convert a .docx with Pandoc, extracting its pictures next to the result."""
    if shutil.which("pandoc") is None:
        raise RuntimeError("Pandoc is not installed, so .docx files cannot be imported here. "
                           "Export the document as Markdown instead.")
    out = workdir / "converted.md"
    # gfm-raw_html keeps pictures as ![alt](path) instead of <figure> HTML.
    subprocess.run(["pandoc", str(path), "-t", "gfm-raw_html", "--wrap=none",
                    f"--extract-media={workdir}", "-o", str(out)], check=True)
    return out.read_text(encoding="utf-8")


def split_lines(text: str, promote_title: bool = True, title_slug: str | None = None
                ) -> tuple[list[tuple[int, str, list[str]]], list[str], list[str]]:
    """Split into (level, title, body_lines) per chapter, plus preamble and notes.

    Chapters are the heading-1 lines. A document with one heading-1 and
    several heading-2s is read as "book title, then chapters" when
    promote_title is set (the first import) or when that heading matches the
    title in book.yaml; otherwise the single heading-1 is one chapter.
    """
    lines = text.splitlines()
    notes: list[str] = []
    headings: list[tuple[int, int, str]] = []
    in_fence = False
    for i, line in enumerate(lines):
        if FENCE_RE.match(line.strip()):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING_RE.match(line)
        if m:
            headings.append((i, len(m.group(1)), m.group(2)))

    chapter_level = 1
    h1 = [h for h in headings if h[1] == 1]
    h2 = [h for h in headings if h[1] == 2]
    if len(h1) == 1 and len(h2) >= 2:
        title = clean_heading_text(h1[0][2])
        if promote_title or (title_slug and slugify(title) == title_slug):
            chapter_level = 2
            notes.append(f"The single top-level heading `{title}` was treated as the book title (set it in "
                         f"book.yaml) and the second-level headings became chapters.")
            lines[h1[0][0]] = ""

    cuts = [h[0] for h in headings if h[1] == chapter_level]
    if not cuts:
        return [], lines, notes + ["No chapter headings were found, so the whole file became one chapter."]

    preamble = lines[:cuts[0]]
    chapters = []
    for n, start in enumerate(cuts):
        end = cuts[n + 1] if n + 1 < len(cuts) else len(lines)
        title = clean_heading_text(HEADING_RE.match(lines[start]).group(2))
        body = lines[start + 1:end]
        if chapter_level == 2:  # promote every heading inside by one level
            body = [re.sub(r"^#(#{1,5}\s)", r"\1", b) for b in body]
        chapters.append((chapter_level, title, body))
    return chapters, preamble, notes


RULE_RE = re.compile(r"^\s*([-*_])(\s*\1){2,}\s*$")


def tidy(body: list[str]) -> tuple[list[str], list[str]]:
    """Normalise horizontal rules to `---` and give each one a blank line above.

    Word exports write rules as a long dash line; a `---` sitting directly
    under text would be read as a heading underline instead of a page break.
    """
    out: list[str] = []
    notes: list[str] = []
    for line in body:
        if RULE_RE.match(line):
            line = "---"
        if line == "---" and out and out[-1].strip():
            out.append("")
            notes.append("A page-break line (`---`) sat directly under text; a blank line was added above it.")
        out.append(line)
    return out, notes


def strip_image_defs(text: str) -> tuple[str, dict[str, str]]:
    """Pull `[image1]: <data:...>` definitions (Google's export) out of the text."""
    defs: dict[str, str] = {}
    kept: list[str] = []
    for line in text.splitlines():
        m = REF_DEF_RE.match(line)
        if m and (m.group(2).startswith("data:image/") or m.group(2).lower().endswith(tuple(EXTENSIONS.values()))):
            defs[m.group(1).lower()] = m.group(2)
        else:
            kept.append(line)
    return "\n".join(kept), defs


def replace_images(root: Path, text: str, defs: dict[str, str], prefix: str, source_dir: Path,
                   report: ImportReport) -> str:
    """Save embedded or exported pictures as assets/images/<prefix>-<n> and rewrite the links.

    Pictures are numbered per chapter, so uploading the same chapter again
    overwrites its own pictures instead of adding new ones.
    """
    images_dir = root / "assets" / "images"
    images_dir.mkdir(parents=True, exist_ok=True)
    counter = [0]

    def save(target: str, alt: str) -> str | None:
        m = DATA_URI_RE.match(target)
        if m:
            ext = EXTENSIONS.get(m.group(1).lower())
            if not ext:
                return None
            data = base64.b64decode(re.sub(r"\s+", "", m.group(2)))
        else:
            candidates = [source_dir / target, root / target]
            found = next((c for c in candidates if c.is_file()), None)
            if found is None:
                return None
            ext = EXTENSIONS.get(found.suffix.lower().lstrip("."), found.suffix.lower().lstrip("."))
            data = found.read_bytes()
        counter[0] += 1
        name = f"{prefix}-{counter[0]}.{ext}"
        (images_dir / name).write_bytes(data)
        report.images.append(name)
        if ext == "svg":
            report.warnings.append(f"`{name}` is an SVG drawing, which the PDF cannot print. Replace it with a PNG.")
        if not alt.strip():
            report.warnings.append(f"`{name}` has no description. Add one between the square brackets "
                                   f"in `![ ](assets/images/{name})`, it becomes the caption.")
        return name

    def ref_sub(m: re.Match) -> str:
        target = defs.get(m.group(2).lower())
        if target is None:
            return m.group(0)
        name = save(target, m.group(1))
        return m.group(0) if name is None else f"![{m.group(1)}](assets/images/{name})"

    def inline_sub(m: re.Match) -> str:
        target = m.group(2).strip().strip("<>")
        if target.startswith("assets/images/"):
            return m.group(0)
        name = save(target, m.group(1))
        return m.group(0) if name is None else f"![{m.group(1)}](assets/images/{name})"

    text = REF_IMAGE_RE.sub(ref_sub, text)
    text = INLINE_IMAGE_RE.sub(inline_sub, text)
    # A .docx figure converts to the picture plus its caption as a paragraph;
    # the picture's description already becomes the caption, so drop the repeat.
    return re.sub(r"(!\[([^\]]+)\]\([^)]*\))\n\n\2\n", r"\1\n", text)


def trim_blank(lines: list[str]) -> list[str]:
    """Drop leading and trailing blank lines."""
    start, end = 0, len(lines)
    while start < end and not lines[start].strip():
        start += 1
    while end > start and not lines[end - 1].strip():
        end -= 1
    return lines[start:end]


def existing_chapters(manuscript: Path) -> list[Path]:
    manuscript.mkdir(exist_ok=True)
    return sorted(p for p in manuscript.iterdir() if p.suffix.lower() == ".md")


def chapter_slug(path: Path) -> str:
    """`03-the-middle.md` -> `the-middle`, so titles can be matched to files."""
    return re.sub(r"^\d+-", "", path.stem)


def chapter_number(path: Path) -> int | None:
    m = re.match(r"^(\d+)-", path.name)
    return int(m.group(1)) if m else None


def archive_files(root: Path, stamp: str, files: list[Path], report: ImportReport) -> None:
    if not files:
        return
    dest = root / "archive" / f"{stamp}-manuscript"
    dest.mkdir(parents=True, exist_ok=True)
    for p in files:
        shutil.move(str(p), dest / p.name)
        report.archived.append(f"manuscript/{p.name} -> archive/{dest.name}/{p.name}")


def import_file(root: Path, path: Path, stamp: str | None = None) -> ImportReport:
    stamp = stamp or datetime.now(timezone.utc).strftime("%Y%m%d-%H%M")
    report = ImportReport(source=path.relative_to(root).as_posix())
    manuscript = root / "manuscript"
    existing = existing_chapters(manuscript)
    fresh = {p.name for p in existing} <= SAMPLE_CHAPTERS   # nothing of the author's yet
    title_slug = slugify(load_config(root / "book.yaml").title)
    book_slug = slugify(path.stem, "book")

    with tempfile.TemporaryDirectory() as tmp:
        workdir = Path(tmp)
        if path.suffix.lower() == ".docx":
            text = docx_to_markdown(path, workdir)
            source_dir = workdir
        else:
            text = path.read_text(encoding="utf-8")
            source_dir = path.parent
        text, defs = strip_image_defs(text)
        chapters, preamble, notes = split_lines(text, promote_title=fresh, title_slug=title_slug)
        report.notes += notes

        def write_chapter(name: str, title: str, body: list[str], prefix: str) -> None:
            body_text = replace_images(root, "\n".join(body), defs, prefix, source_dir, report)
            body_lines, fixes = tidy(body_text.splitlines())
            (manuscript / name).write_text(f"# {title}\n\n" + "\n".join(body_lines).strip() + "\n",
                                           encoding="utf-8")
            report.chapters.append(name)
            report.notes += fixes

        if len(chapters) == 1 and not fresh:
            # One chapter: update the chapter with the same title, or add it at the end.
            _, title, body = chapters[0]
            if any(l.strip() for l in preamble):
                body = trim_blank(preamble) + [""] + trim_blank(body)
                report.notes.append("Text above the chapter heading was kept at the top of the chapter.")
            slug = slugify(title)
            match = next((p for p in existing if chapter_slug(p) == slug), None)
            if match is not None:
                archive_files(root, stamp, [match], report)
                write_chapter(match.name, title, body, slug)
                report.notes.append(f"`{match.name}` was replaced, because the upload's chapter title matches "
                                    f"it. The other chapters were not touched.")
            else:
                numbers = [n for n in (chapter_number(p) for p in existing) if n is not None]
                nxt = max(numbers, default=0) + 1
                name = f"{str(nxt).zfill(max(2, len(str(nxt))))}-{slug}.md"
                write_chapter(name, title, body, slug)
                report.notes.append(f"`{name}` was added after the existing chapters, because no chapter had "
                                    f"that title. Rename the file to change its place in the book.")
        else:
            # Whole book: everything already in manuscript/ is replaced.
            if fresh:
                for p in existing:
                    p.unlink()
                if existing:
                    report.notes.append("The three sample chapters were removed.")
            else:
                archive_files(root, stamp, existing, report)
            width = 3 if len(chapters) >= 100 else 2
            if not chapters:
                preamble = []  # the whole text becomes the one chapter below
            if any(l.strip() for l in preamble):
                write_chapter("00-front-matter.md", "Front Matter", preamble, "front-matter")
                report.notes.append("Text before the first chapter heading went into `00-front-matter.md`. "
                                    "Rename its title, or delete the file if it is not needed.")
            if not chapters:
                write_chapter(f"{'1'.zfill(width)}-{book_slug}.md", path.stem, text.splitlines(), book_slug)
            for n, (_, title, body) in enumerate(chapters, start=1):
                write_chapter(f"{str(n).zfill(width)}-{slugify(title)}.md", title, body, slugify(title))

    report.notes = sorted(set(report.notes), key=report.notes.index)
    emoji_lines = [(c, i) for c in report.chapters
                   for i, l in enumerate((manuscript / c).read_text(encoding="utf-8").splitlines(), 1)
                   if any(is_emoji(ch) for ch in l)]
    for c, i in emoji_lines[:20]:
        report.warnings.append(f"`{c}` line {i} contains an emoji or symbol the book cannot print. "
                               f"The build will stop until it is replaced with words.")

    archive = root / "archive"
    archive.mkdir(exist_ok=True)
    shutil.move(str(path), archive / f"{stamp}-{path.name}")
    report.archived.append(f"{report.source} -> archive/{stamp}-{path.name}")
    return report


def write_summary(reports: list[ImportReport]) -> str:
    text = "\n".join(r.markdown() for r in reports) if reports else "## Nothing to import\n\nNo .md or .docx file was found in `inbox/`.\n"
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as fh:
            fh.write(text)
    return text


def main(argv: list[str] | None = None) -> int:
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", help="exports to import (default: everything in inbox/)")
    parser.add_argument("--root", default=".")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    files = [Path(f).resolve() for f in args.files] or inbox_files(root)
    reports = []
    for path in files:
        try:
            reports.append(import_file(root, path))
        except RuntimeError as exc:
            print(f"ERROR: {path.name}: {exc}")
            write_summary(reports)
            return 1
    print(write_summary(reports))
    return 0
