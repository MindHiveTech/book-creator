"""Assemble the manuscript and run Pandoc for PDF and EPUB.

Usage (from the repository root):
    python3 scripts/build.py validate
    python3 scripts/build.py build [--pdf] [--epub] [--out dist]
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from .config import BookConfig, load_config
from .validate import chapter_files, has_errors, validate, write_summary

INPUT_FORMAT = "gfm+smart+implicit_figures"


def assemble(root: Path, build_dir: Path) -> Path:
    """Concatenate chapters in file-name order into build/book.md."""
    build_dir.mkdir(parents=True, exist_ok=True)
    parts = []
    for path in chapter_files(root / "manuscript"):
        parts.append(path.read_text(encoding="utf-8").rstrip() + "\n")
    out = build_dir / "book.md"
    out.write_text("\n\n".join(parts), encoding="utf-8")
    return out


def epub_stylesheet(root: Path, build_dir: Path, config: BookConfig) -> Path:
    build_dir.mkdir(parents=True, exist_ok=True)
    css = (root / "theme" / "epub.css").read_text(encoding="utf-8")
    css = css.replace("{{accent}}", f"#{config.accent_color}")
    out = build_dir / "epub.css"
    out.write_text(css, encoding="utf-8")
    return out


def common_args(root: Path, source: Path, config: BookConfig) -> list[str]:
    args = [
        "pandoc", str(source), "-f", INPUT_FORMAT,
        f"--resource-path={root}:{root / 'manuscript'}",
        f"--lua-filter={root / 'theme' / 'filters' / 'pagebreak.lua'}",
        "--top-level-division=chapter",
        *config.pandoc_metadata(root),
    ]
    # Extra settings for the PDF template (mainly for ready-made looks from
    # elsewhere, which have their own options). Absent in a fresh copy.
    variables = root / "theme" / "variables.yaml"
    if variables.is_file():
        args.append(f"--metadata-file={variables}")
    return args


def build_pdf(root: Path, source: Path, config: BookConfig, out: Path) -> None:
    cmd = common_args(root, source, config) + [
        "--pdf-engine=lualatex",
        f"--template={root / config.template}",
        "--syntax-highlighting=idiomatic",
        *config.pandoc_pdf_variables(root),
        "-o", str(out),
    ]
    run(cmd)


def build_epub(root: Path, source: Path, config: BookConfig, out: Path, css: Path) -> None:
    cmd = common_args(root, source, config) + [
        f"--css={css}", "--split-level=1", "-o", str(out),
    ]
    if config.cover_image:
        cmd.append(f"--epub-cover-image={root / config.cover_image}")
    run(cmd)


def run(cmd: list[str]) -> None:
    print("$", " ".join(cmd), flush=True)
    result = subprocess.run(cmd, text=True, capture_output=True)
    if result.stdout:
        print(result.stdout)
    if result.returncode != 0:
        print(result.stderr, file=sys.stderr)
        raise SystemExit(
            "Pandoc could not finish. The messages above come from Pandoc or LaTeX; "
            "the most common cause is a character or layout the book fonts cannot print."
        )
    elif result.stderr:
        print(result.stderr, file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="build.py", description=__doc__)
    parser.add_argument("command", choices=["validate", "build"])
    parser.add_argument("--root", default=".", help="repository root (default: current folder)")
    parser.add_argument("--out", default="dist", help="output folder (default: dist)")
    parser.add_argument("--pdf", action="store_true", help="build only the PDF")
    parser.add_argument("--epub", action="store_true", help="build only the EPUB")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    config = load_config(root / "book.yaml")
    problems = validate(root, config)
    for p in problems:
        print(f"{p.level.upper()}: {p}")

    if has_errors(problems):
        write_summary(problems, ok=False)
        return 1
    if args.command == "validate":
        print("Manuscript looks good.")
        return 0

    want_pdf = args.pdf or not args.epub
    want_epub = args.epub or not args.pdf
    build_dir = root / "build"
    out_dir = root / args.out
    out_dir.mkdir(parents=True, exist_ok=True)
    source = assemble(root, build_dir)
    outputs: list[str] = []

    if want_pdf:
        build_pdf(root, source, config, out_dir / "book.pdf")
        outputs.append("book.pdf")
    if want_epub:
        css = epub_stylesheet(root, build_dir, config)
        build_epub(root, source, config, out_dir / "book.epub", css)
        outputs.append("book.epub")

    for name in outputs:
        print(f"Wrote {out_dir / name}")
    write_summary(problems, ok=True, outputs=outputs)
    return 0
