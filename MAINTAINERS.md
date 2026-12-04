# Maintainer notes

Authors never need this file. It is for whoever looks after the template.

## What is where

| Path | Purpose |
|---|---|
| `book.yaml` | The only file authors configure. Nine keys; see `scripts/bookbuild/config.py` for defaults and accepted values. |
| `manuscript/*.md` | One chapter per file, GitHub-flavoured Markdown, ordered by file name. The three shipped files are the author guide and double as the sample book. |
| `assets/images/` | Author pictures. `cover.png` and `sample-figure.png` are generated placeholders. |
| `theme/template.tex` | Pandoc LaTeX template. Light/dark colours, accent, fonts, headings, quotes, tables. |
| `docs/changing-the-look.md` | Author-facing guide to the `book.yaml` look settings and to swapping fonts and colours in the theme files. Keep it in step with the `% ----` section names in `template.tex`. |
| `theme/epub.css` | EPUB stylesheet. `{{accent}}` is substituted at build time. |
| `theme/looks/` | Alternative Pandoc LaTeX templates. `book.yaml`'s `template` key (default `theme/template.tex`) selects one; `theme/variables.yaml`, when present, is passed with `--metadata-file` for that template's own settings. `plain.tex` is `pandoc -D latex`, unchanged; `eisvogel.tex` is Eisvogel 3.5.1 verbatim (BSD-3, licence alongside), update it from its releases page. |
| `theme/filters/pagebreak.lua` | Turns a `---` horizontal rule into a page break for PDF and EPUB. |
| `theme/fonts/` | Libertinus Serif, Inter, JetBrains Mono (Regular, Bold, Italic, BoldItalic) with their OFL texts. |
| `scripts/build.py` | Entry point. `validate` or `build [--pdf] [--epub]`. |
| `scripts/import.py` | Entry point for the inbox importer; `scripts/bookbuild/importer.py` does the work. |
| `inbox/` | Where authors upload a Google Docs Markdown export or a .docx. Only `README.md` lives there permanently. |
| `archive/` | Where the importer moves processed uploads and any chapters it replaced. Not built. |
| `scripts/bookbuild/` | `config.py` (book.yaml to Pandoc options), `validate.py` (plain-language checks), `build.py` (assemble, run Pandoc). |
| `.github/workflows/build-book.yml` | The author-facing workflow: validate, build, upload artifact, update the `latest` release. |
| `.github/workflows/import-manuscript.yml` | Runs the importer on a push that touches `inbox/`, commits the result as github-actions[bot], then dispatches the build workflow. |
| `.github/workflows/template-ci.yml` | Unit tests and a sample build on PRs. Skipped outside `MindHiveTech/book-creator`. |

## How a build runs

1. `load_config` reads `book.yaml`. Every key has a default. Unknown keys warn; bad values error with the accepted choices.
2. `validate` walks `manuscript/*.md` and reports: missing or duplicate `# Title`, emoji and symbol characters (ranges in `EMOJI_RANGES`), `[IMAGE PLACEHOLDER:` and `download:` leftovers, missing images or images with spaces in the name, `---` directly under text (which Markdown would read as a heading underline), a missing cover image. Errors stop the build; the report is appended to the GitHub job summary.
3. `assemble` concatenates chapters into `build/book.md`.
4. Pandoc reads `gfm+smart+implicit_figures` and writes the PDF via `--pdf-engine=lualatex` with `theme/template.tex`, then the EPUB with `theme/epub.css`, `--split-level=1` and `--epub-cover-image` when a cover is set.
5. In Actions, the `release` job force-moves the `latest` tag, creates or edits the `latest` release and uploads both files with `--clobber`.

The build job runs inside `pandoc/extra:3.14` (Alpine, TeX Live, LuaLaTeX, plus the packages Eisvogel and most shared templates need, about 500 MB compressed). It has no Python, so the first step is `apk add python3 py3-yaml`. The standard template was written against the smaller `pandoc/latex` image and deliberately avoids `titlesec`, `fancyhdr`, `etoolbox` and `tcolorbox`, styling headings with `\@startsection` and `\@makechapterhead` and using `framed` for quotes and shaded code; keep it that way so the image could be swapped back. If you add a LaTeX package, check it is in the image first or add a `tlmgr install` step.

`\newcounter{none}` in the template is deliberate: Pandoc wraps caption-less tables in `\def\LTcaptype{none}` and longtable 2024+ steps a counter of that name.

## How an import runs

1. A push touching `inbox/` (other than its README) starts `import-manuscript.yml` on a plain `ubuntu-latest` runner, which has Pandoc preinstalled.
2. `import_file` reads each `.md` or `.docx` in `inbox/`. A `.docx` is first converted with `pandoc -t gfm-raw_html --extract-media`.
3. The text is split at Heading 1 lines (outside code fences). If there is exactly one Heading 1 and two or more Heading 2s, and either nothing of the author's is in `manuscript/` yet or that heading matches the title in `book.yaml`, the Heading 1 is dropped as the book title and the Heading 2s become chapters, with every heading inside promoted one level. Text before the first chapter becomes `00-front-matter.md`.
4. An upload with one chapter and an existing manuscript is a chapter update: the chapter whose file slug (`03-the-middle.md` -> `the-middle`) equals the slug of the uploaded title is archived and rewritten under the same name; if none matches, the chapter is appended with the next number. An upload with several chapters, or no headings, replaces the whole manuscript.
5. Pictures are pulled out per chapter: Google's Markdown export embeds them as `![][image1]` plus `[image1]: <data:image/png;base64,...>` definitions; Pandoc's .docx conversion writes them as files. Both end up in `assets/images/` named `<chapter-slug>-<n>.<ext>`, so re-uploading a chapter overwrites its own pictures, and the links are rewritten.
6. Each chapter is written as `NN-<slug>.md`. Bold markers and Google's backslash escapes are removed from the title line only. Horizontal rules are normalised to `---` and given a blank line above. Replaced chapters go to `archive/<stamp>-manuscript/`; untouched sample chapters are deleted. The upload is moved to `archive/<stamp>-<name>`.
7. The workflow commits as `github-actions[bot]`. A commit made with `GITHUB_TOKEN` does not trigger other workflows, so it runs `gh workflow run build-book.yml` explicitly, which is why the job needs `actions: write`.

The importer deliberately keeps Google's backslash escapes and trailing double-space line breaks in body text: they render correctly and removing them can change meaning. Emoji are not removed either; they are listed in the import summary and the build then stops on them with file and line.

## Local build

Needs Pandoc 3.x and a TeX Live with LuaLaTeX. Python 3.10+ with PyYAML.

```bash
python3 scripts/build.py validate
python3 scripts/build.py build
python3 scripts/import.py          # processes inbox/
pip install pyyaml pytest && pytest -q
```

Outputs land in `dist/`. If a local build fails at the very end with `cannot find file ''` while embedding fonts, LuaTeX's font cache holds an entry for a font folder that no longer exists (for example a deleted test copy of the repo). Run `luaotfload-tool --cache=erase` and build again. CI never hits this because each run starts with an empty cache. The full-build test is skipped when Pandoc or LuaLaTeX is missing.

## Alternative templates

`book.yaml` accepts `template: <path>.tex` inside the repository. The build still passes the standard look's variables (`accent`, `dark`, `fontsdir`, `geometry`, `cover-image`), which other templates ignore, plus the usual Pandoc metadata (`title`, `author`, `date`, `toc`). Anything a third-party template needs beyond that goes in `theme/variables.yaml`. The validator checks that the file exists and is a `.tex` file in the repository; it does not check that the template compiles. `theme/looks/plain.tex` is Pandoc's default template and is the reference for what a working template must define (`\tightlist`, `\pandocbounded`, the `Shaded` environment, `listings` support).

## Adding a `book.yaml` key

1. Add it to `KNOWN_KEYS` and `DEFAULTS` in `config.py`, with validation and a plain-sentence error.
2. Pass it to Pandoc in `pandoc_metadata` or `pandoc_pdf_variables`.
3. Use it in `template.tex` (as `$key$`) or `epub.css`.
4. Add a row to the table in `manuscript/03-when-you-are-ready.md` and a comment in `book.yaml`.
5. Add tests in `tests/test_config.py`.

## Before a release of the template

- `pytest -q` passes and the sample book builds in Actions.
- `grep -ri 'invisible team' .` returns nothing (CI also checks this).
- The README screenshots in `docs/images/` still match GitHub's interface. Retake them in a fresh copy of the template at a browser width of about 1280 px if GitHub has changed; `docs/images/README.md` lists each view.
- Someone outside the lab has completed the five steps from the README alone.

## Known limits (v1)

- One language (`lang=en`). Hyphenation for other languages needs the matching `babel` and `hyphen-*` packages, which the image includes for the major European languages.
- Wide tables are squeezed rather than rotated.
- No AI image generation, download bundles, ISBN or store upload. See the design spec in the MindHive vault, `docs/specs/book-template-repo.md`.
