"""Check the manuscript before Pandoc runs and explain problems in plain sentences.

Every problem names the file, the line (when there is one), what is wrong and
what to change. Errors stop the build; warnings do not.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

from .config import BookConfig

IMAGE_RE = re.compile(r"!\[[^\]]*\]\(([^)]*)\)")
PLACEHOLDER_RE = re.compile(r"\[IMAGE PLACEHOLDER:", re.IGNORECASE)
DOWNLOAD_LINK_RE = re.compile(r"\]\(\s*download:")
H1_RE = re.compile(r"^#\s+\S")
FENCE_RE = re.compile(r"^(```|~~~)")
ORDER_PREFIX_RE = re.compile(r"^\d+")

# Characters LuaLaTeX cannot typeset with the bundled fonts. The build fails
# on these on purpose: a cryptic LaTeX error is worse than a clear sentence.
EMOJI_RANGES = (
    (0x1F000, 0x1FAFF),  # emoji, pictographs, symbols
    (0x2600, 0x27BF),    # misc symbols, dingbats (checkmarks, stars, hearts)
    (0x2B00, 0x2BFF),    # arrows and misc symbols
    (0xFE00, 0xFE0F),    # variation selectors (the invisible emoji modifier)
    (0x200D, 0x200D),    # zero-width joiner used inside emoji sequences
)


@dataclass
class Problem:
    level: str          # "error" or "warning"
    file: str
    line: int | None
    message: str
    fix: str

    def __str__(self) -> str:
        where = self.file if self.line is None else f"{self.file}, line {self.line}"
        return f"{where}: {self.message} {self.fix}".strip()


def is_emoji(ch: str) -> bool:
    cp = ord(ch)
    return any(lo <= cp <= hi for lo, hi in EMOJI_RANGES)


def validate(root: Path, config: BookConfig) -> list[Problem]:
    problems: list[Problem] = []
    for msg in config.errors:
        problems.append(Problem("error", "book.yaml", None, msg, ""))
    for msg in config.warnings:
        problems.append(Problem("warning", "book.yaml", None, msg, ""))

    if config.cover_image and not (root / config.cover_image).is_file():
        problems.append(Problem(
            "error", "book.yaml", None,
            f"`cover_image` points to `{config.cover_image}`, but there is no file there.",
            "Upload the image to assets/images/ and use its exact file name, or delete the "
            "cover_image line to build without a cover.",
        ))

    template = (root / config.template)
    if not config.template.endswith(".tex") or ".." in config.template.split("/"):
        problems.append(Problem(
            "error", "book.yaml", None,
            f"`template` is `{config.template}`, which is not a .tex file inside this repository.",
            "Point it at a file such as theme/looks/plain.tex, or delete the line to use the standard look.",
        ))
    elif not template.is_file():
        problems.append(Problem(
            "error", "book.yaml", None,
            f"`template` points to `{config.template}`, but there is no file there.",
            "Check the folder and file name (capital letters count), or delete the line to use the standard look.",
        ))

    manuscript = root / "manuscript"
    chapters = chapter_files(manuscript)
    if not chapters:
        problems.append(Problem(
            "error", "manuscript/", None,
            "There are no chapter files in the manuscript folder.",
            "Add at least one file ending in .md, for example manuscript/01-introduction.md.",
        ))
        return problems

    for path in chapters:
        problems.extend(check_chapter(root, path))
    return problems


def chapter_files(manuscript: Path) -> list[Path]:
    if not manuscript.is_dir():
        return []
    return sorted(p for p in manuscript.iterdir()
                  if p.suffix.lower() == ".md" and not p.name.startswith("."))


def check_chapter(root: Path, path: Path) -> list[Problem]:
    rel = path.relative_to(root).as_posix()
    problems: list[Problem] = []

    if not ORDER_PREFIX_RE.match(path.name):
        problems.append(Problem(
            "warning", rel, None,
            "The file name does not start with a number, so its place in the book is unpredictable.",
            "Rename it like 01-introduction.md, 02-first-chapter.md.",
        ))

    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        problems.append(Problem(
            "error", rel, None, "The file is not plain UTF-8 text.",
            "Open it in the GitHub editor, copy the text into a new .md file, and delete this one.",
        ))
        return problems

    lines = text.splitlines()
    h1_lines: list[int] = []
    first_content_line: int | None = None
    in_fence = False
    prev_nonblank = False

    for n, line in enumerate(lines, start=1):
        stripped = line.strip()
        if FENCE_RE.match(stripped):
            in_fence = not in_fence
            prev_nonblank = True
            continue

        for ch in line:
            if is_emoji(ch):
                problems.append(Problem(
                    "error", rel, n,
                    f"The character `{ch}` (U+{ord(ch):04X}) is an emoji or symbol the book fonts cannot print.",
                    "Replace it with words or remove it.",
                ))
                break

        if not in_fence:
            if PLACEHOLDER_RE.search(line):
                problems.append(Problem(
                    "error", rel, n, "There is an `[IMAGE PLACEHOLDER: ...]` note in the text.",
                    "Replace it with a real image: upload the file to assets/images/ and write "
                    "![Short description](assets/images/your-file.png).",
                ))
            if DOWNLOAD_LINK_RE.search(line):
                problems.append(Problem(
                    "error", rel, n, "There is a `download:` link, which this template does not support.",
                    "Use a normal web link instead, for example [Worksheet](https://example.com/worksheet.pdf).",
                ))
            if stripped and first_content_line is None:
                first_content_line = n
            if H1_RE.match(line):
                h1_lines.append(n)
            if stripped == "---" and prev_nonblank:
                problems.append(Problem(
                    "error", rel, n,
                    "The page-break marker `---` sits directly under a line of text, so it would turn that "
                    "text into a heading instead of breaking the page.",
                    "Add an empty line above the `---`.",
                ))
            for match in IMAGE_RE.finditer(line):
                problems.extend(check_image(root, rel, n, image_target(match.group(1))))

        prev_nonblank = bool(stripped)

    if not h1_lines:
        problems.append(Problem(
            "error", rel, None, "The file has no chapter title.",
            "Make the first line `# Your Chapter Title` (one # and a space).",
        ))
    else:
        if first_content_line != h1_lines[0]:
            problems.append(Problem(
                "error", rel, h1_lines[0],
                "The chapter title is not the first thing in the file.",
                "Move the `# Title` line to the top, above any other text.",
            ))
        if len(h1_lines) > 1:
            problems.append(Problem(
                "error", rel, h1_lines[1],
                "The file has more than one `# Title` line, but each file is one chapter.",
                "Use `## Section Title` for sections inside the chapter, or move the text into a new file.",
            ))
    return problems


def image_target(inner: str) -> str:
    """The path part of an image link, without an optional "title" or <angle brackets>."""
    target = inner.strip()
    if '"' in target:
        target = target.split('"', 1)[0].strip()
    return target.strip("<>")


def check_image(root: Path, rel: str, line: int, target: str) -> list[Problem]:
    if re.match(r"^[a-z]+://", target):
        return [Problem(
            "warning", rel, line, f"The image `{target}` is loaded from the web.",
            "The book will look better and build faster if you upload it to assets/images/ instead.",
        )]
    if " " in target or "%20" in target:
        return [Problem(
            "error", rel, line, f"The image file name `{target}` contains a space.",
            "Rename the file with dashes instead of spaces, for example my-diagram.png, "
            "and update the link.",
        )]
    candidates = [root / target, root / "manuscript" / target]
    if not any(c.is_file() for c in candidates):
        return [Problem(
            "error", rel, line, f"The image `{target}` does not exist.",
            "Upload it to assets/images/ and write the link as assets/images/the-file-name.png, "
            "checking that capital letters and the extension match exactly.",
        )]
    return []


def has_errors(problems: list[Problem]) -> bool:
    return any(p.level == "error" for p in problems)


def write_summary(problems: list[Problem], ok: bool, outputs: list[str] | None = None) -> str:
    """Render a Markdown report and append it to the GitHub job summary if we are in Actions."""
    lines: list[str] = []
    errors = [p for p in problems if p.level == "error"]
    warnings = [p for p in problems if p.level == "warning"]
    if ok:
        lines.append("## Your book built successfully")
        if outputs:
            lines.append("")
            lines.append("Files: " + ", ".join(f"`{o}`" for o in outputs))
            lines.append("")
            lines.append("Download them from **Releases** on the repository home page.")
    else:
        lines.append("## The build stopped")
        lines.append("")
        lines.append("Fix the points below, save, and the build runs again by itself.")
    if errors:
        lines.append("")
        lines.append("### Please fix")
        lines += [f"- {p}" for p in errors]
    if warnings:
        lines.append("")
        lines.append("### Worth a look (the build continues)")
        lines += [f"- {p}" for p in warnings]
    report = "\n".join(lines) + "\n"
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as fh:
            fh.write(report)
    return report
