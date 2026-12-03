# Maintainer notes

Authors never need this file. It is for whoever looks after the template.

## What is where

| Path | Purpose |
|---|---|
| `book.yaml` | The only file authors configure. Nine keys; see `scripts/bookbuild/config.py` for defaults and accepted values. |
| `manuscript/*.md` | One chapter per file, GitHub-flavoured Markdown, ordered by file name. The three shipped files are the author guide and double as the sample book. |
| `assets/images/` | Author pictures. `cover.png` and `sample-figure.png` are generated placeholders. |
| `theme/template.tex` | Pandoc LaTeX template. Light/dark colours, accent, fonts, headings, quotes, tables. |
| `theme/epub.css` | EPUB stylesheet. `{{accent}}` is substituted at build time. |
| `theme/filters/pagebreak.lua` | Turns a `---` horizontal rule into a page break for PDF and EPUB. |
| `theme/fonts/` | Libertinus Serif, Inter, JetBrains Mono (Regular, Bold, Italic, BoldItalic) with their OFL texts. |
| `scripts/build.py` | Entry point. `validate` or `build [--pdf] [--epub]`. |
| `scripts/bookbuild/` | `config.py` (book.yaml to Pandoc options), `validate.py` (plain-language checks), `build.py` (assemble, run Pandoc). |
| `.github/workflows/build-book.yml` | The author-facing workflow: validate, build, upload artifact, update the `latest` release. |
| `.github/workflows/template-ci.yml` | Unit tests and a sample build on PRs. Skipped outside `MindHiveTech/book-creator`. |

## How a build runs

1. `load_config` reads `book.yaml`. Every key has a default. Unknown keys warn; bad values error with the accepted choices.
2. `validate` walks `manuscript/*.md` and reports: missing or duplicate `# Title`, emoji and symbol characters (ranges in `EMOJI_RANGES`), `[IMAGE PLACEHOLDER:` and `download:` leftovers, missing images or images with spaces in the name, `---` directly under text (which Markdown would read as a heading underline), a missing cover image. Errors stop the build; the report is appended to the GitHub job summary.
3. `assemble` concatenates chapters into `build/book.md`.
4. Pandoc reads `gfm+smart+implicit_figures` and writes the PDF via `--pdf-engine=lualatex` with `theme/template.tex`, then the EPUB with `theme/epub.css`, `--split-level=1` and `--epub-cover-image` when a cover is set.
5. In Actions, the `release` job force-moves the `latest` tag, creates or edits the `latest` release and uploads both files with `--clobber`.

The build job runs inside `pandoc/latex:3.14` (Alpine, TeX Live, LuaLaTeX). It has no Python, so the first step is `apk add python3 py3-yaml`. The image lacks `titlesec`, `fancyhdr`, `etoolbox` and `tcolorbox`, which is why the template styles headings with `\@startsection` and `\@makechapterhead` and uses `framed` for quotes and shaded code. If you add a LaTeX package, check it is in the image's package list first or add a `tlmgr install` step.

`\newcounter{none}` in the template is deliberate: Pandoc wraps caption-less tables in `\def\LTcaptype{none}` and longtable 2024+ steps a counter of that name.

## Local build

Needs Pandoc 3.x and a TeX Live with LuaLaTeX. Python 3.10+ with PyYAML.

```bash
python3 scripts/build.py validate
python3 scripts/build.py build
pip install pyyaml pytest && pytest -q
```

Outputs land in `dist/`. The full-build test is skipped when Pandoc or LuaLaTeX is missing.

## Adding a `book.yaml` key

1. Add it to `KNOWN_KEYS` and `DEFAULTS` in `config.py`, with validation and a plain-sentence error.
2. Pass it to Pandoc in `pandoc_metadata` or `pandoc_pdf_variables`.
3. Use it in `template.tex` (as `$key$`) or `epub.css`.
4. Add a row to the table in `manuscript/03-when-you-are-ready.md` and a comment in `book.yaml`.
5. Add tests in `tests/test_config.py`.

## Before a release of the template

- `pytest -q` passes and the sample book builds in Actions.
- `grep -ri 'invisible team' .` returns nothing (CI also checks this).
- Screenshots for the README's five steps are in `docs/images/` and the HTML comments in `README.md` are replaced with image links. Take them in a fresh repository made from the template, on a clean account, at a browser width of about 1200 px.
- Someone outside the lab has completed the five steps from the README alone.

## Known limits (v1)

- One language (`lang=en`). Hyphenation for other languages needs the matching `babel` and `hyphen-*` packages, which the image includes for the major European languages.
- Wide tables are squeezed rather than rotated.
- No AI image generation, download bundles, ISBN or store upload. See the design spec in the MindHive vault, `docs/specs/book-template-repo.md`.
