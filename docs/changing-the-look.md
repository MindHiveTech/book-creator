# Changing the look of your book

There are two levels. The first is a handful of settings in `book.yaml` that are safe to change at any time. The second is the theme files, where the fonts and the exact colours live. That level is a step up, because the build has no plain-language checks for those files, but it is still a matter of editing one line and saving.

## Level one: the settings in `book.yaml`

Open `book.yaml`, press the pencil, change the value after the colon, press **Commit changes**, wait for the green tick and download the new PDF from **Releases**. Each of these affects the whole book.

**`theme`: `light` or `dark`.** Light is dark text on a white page; dark is light text on a dark slate page, which some people prefer for reading on a screen. This applies to the PDF only. E-readers choose their own colours for the EPUB, so a dark theme does not carry over there.

**`accent_color`: six letters and digits, in quotes.** This is the colour of chapter titles, section headings, links and the bar beside quotations, in both the PDF and the EPUB. Any colour picker on the web shows the six-character code; copy it without the `#`. Some that read well on a white page:

| Colour | Code |
|---|---|
| Calm blue (the default) | `"2F6F8F"` |
| Brick red | `"8F3A2F"` |
| Deep green | `"2F6F4A"` |
| Soft purple | `"5B3F8F"` |
| Charcoal | `"333333"` |

On the dark theme, lighter accents work better, for example `"E8C56A"` (gold) or `"7FB8D9"` (sky blue).

**`size`: `6x9`, `letter` or `a4`.** 6x9 inches is the common paperback size and reads well on tablets. Letter and A4 are for books people will print on office paper, in the Americas and elsewhere respectively.

**`cover_image`: a picture in `assets/images`.** It fills the first page of the PDF and is the cover of the EPUB. A portrait picture two units wide by three tall fits the 6x9 page exactly; other shapes are centred with the page colour around them. For store listings, make it at least 1600 pixels wide. Delete the line for no cover.

**`toc`: `true` or `false`.** Whether a contents page follows the title page.

## Level two: fonts and colours in the theme files

The PDF is styled by `theme/template.tex` and the EPUB by `theme/epub.css`. Both are code, so follow three rules: change one thing at a time, save, and wait for the tick before the next change. If the tick turns red, put the line back the way it was and save again. The error message under **Details** comes from the typesetting program and is not written for people, so do not try to read it; undoing the last change is the fix.

### The page and text colours

In `theme/template.tex`, find the block that starts with `% ---- Colours`. It holds two sets of five colours, one used when `theme` is `dark` and one when it is `light`:

| Name | What it colours |
|---|---|
| `PageColor` | The page itself |
| `TextColor` | Body text |
| `MutedColor` | Subtitle, year, quotations, small headings |
| `ShadeColor` | The background of code blocks |
| `RuleColor` | Table lines |

Each line looks like `\definecolor{TextColor}{HTML}{1F2933}`. Change only the six characters inside the last braces.

### The fonts

The book uses three fonts, all free under the SIL Open Font Licence and stored in `theme/fonts`:

| Role | Font | Files |
|---|---|---|
| Body text | Libertinus Serif | `LibertinusSerif-Regular.otf`, `-Bold`, `-Italic`, `-BoldItalic` |
| Headings and title page | Inter | `Inter-Regular.otf`, `-Bold`, `-Italic`, `-BoldItalic` |
| Code | JetBrains Mono | `JetBrainsMono-Regular.ttf`, `-Bold`, `-Italic`, `-BoldItalic` |

To swap one:

1. Choose a font with an open licence. [Google Fonts](https://fonts.google.com) is the usual source; every font there is free to use in a book. Download the family and pick the four **static** files named Regular, Bold, Italic and BoldItalic (ignore the "variable" file).
2. Make sure the file names follow the pattern `FamilyName-Regular.ttf`, `FamilyName-Bold.ttf`, `FamilyName-Italic.ttf`, `FamilyName-BoldItalic.ttf`, with no spaces. Rename them on your computer if needed. Upload the four files, and the licence file that came with them, to `theme/fonts` with **Add file > Upload files**.
3. In `theme/template.tex`, find the block that starts with `% ---- Fonts`. For body text change `\setmainfont{LibertinusSerif}` to `\setmainfont{FamilyName}`, and `Extension=.otf` to `.ttf` if your files end in `.ttf`. Headings are `\setsansfont` and code is `\setmonofont`, in the same way.
4. Save, wait for the tick, and download the PDF.

Some fonts come only as Regular and Bold. Then also delete the `ItalicFont=*-Italic, BoldItalicFont=*-BoldItalic` part of that font's lines; italic words will print upright in that font.

### Sizes and spacing

Also in `theme/template.tex`:

- Body text size is `11pt` on the first line, `\documentclass[11pt,oneside,openany]{book}`. `10pt` and `12pt` are the other choices.
- Chapter title size is the `26` in `\fontsize{26}{32}`, in the block that starts with `% ---- Headings`. The second number is the line height and should stay about a fifth larger.
- Space between paragraphs is `\setlength{\parskip}{0.6em}`. `0.4em` tightens the page and `1em` loosens it. Keep some gap: the template does not indent first lines, so with no gap paragraphs run together. The number always needs a unit after it.

### The EPUB

`theme/epub.css` is a short stylesheet. The `{{accent}}` marker is replaced by your accent colour at build time, so leave it as it is. The fonts named there are only suggestions: e-readers substitute their own, and most let the reader pick. The parts worth touching are the `h1` and `h2` lines (chapter and section headings) and `blockquote` (quotations).

## Level three: a ready-made look from somewhere else

You do not have to design a look yourself. The PDF is typeset by Pandoc, a widely used tool, and people share Pandoc templates that give a whole book a finished design in one go. Pick one, put it in the `theme/looks` folder, and point `book.yaml` at it.

### Where to look

- **Eisvogel** ([github.com/Wandmalfarbe/pandoc-latex-template](https://github.com/Wandmalfarbe/pandoc-latex-template)) is the most used one: a clean modern design with a coloured title page and a book mode. Free to use (BSD licence) and kept up to date with current Pandoc.
- **Pandoc's own list of user-contributed templates** ([github.com/jgm/pandoc/wiki/User-contributed-templates](https://github.com/jgm/pandoc/wiki/User-contributed-templates)) has sections for books, theses and reports. Quality and upkeep vary, so prefer ones that have been updated recently and say which licence they use.
- **The Typora theme gallery** ([theme.typora.io](https://theme.typora.io/)) is a different kind of resource: about two hundred looks for the Typora writing app, each one a short stylesheet. They cannot be dropped into the PDF build, but they are a good way to find a combination of fonts and colours you like, and their stylesheets are close enough to `theme/epub.css` that a technical friend can carry one across. The look of this template's predecessor started life as two of them, Drake and Scrolls.

Whatever you choose, check its licence. Anything marked MIT, BSD, Apache or Creative Commons is fine to use in a book you sell. If a theme shows no licence at all, ask its author before using it.

### How to use a Pandoc template

1. Download the template's `.tex` file (Eisvogel's is `eisvogel.latex`; rename it so it ends in `.tex`). Upload it to `theme/looks` with **Add file > Upload files**.
2. Add one line to `book.yaml`: `template: theme/looks/eisvogel.tex` (your file's name). Save.
3. Most templates have settings of their own, such as a title-page colour or a background picture. Put those in a new file called `theme/variables.yaml`, one `name: value` per line, using the names from the template's own instructions. The build passes that file to Pandoc whenever it exists.
4. Wait for the tick and download the PDF.

What to expect: the title, author, year, page size and contents page from `book.yaml` carry over, because every Pandoc template understands those. The `theme`, `accent_color` and `cover_image` settings belong to the standard look and are ignored by other templates; use the template's own settings instead. Page breaks (`---`) and pictures work the same. The EPUB is not affected at all; it keeps using `theme/epub.css`.

If the tick turns red after switching, the template may need a LaTeX package the build does not have, or it may be written for an older Pandoc. Remove the `template` line from `book.yaml` to go back to the standard look, and ask on the template's own page.

The folder already contains one alternative, `theme/looks/plain.tex`: Pandoc's default design, plain black text with no colour, for people who want the most conventional page possible.

## If you get lost

The original of every theme file is on the template page: [theme/template.tex](https://github.com/MindHiveTech/book-creator/blob/main/theme/template.tex) and [theme/epub.css](https://github.com/MindHiveTech/book-creator/blob/main/theme/epub.css). Open the file there, press the copy icon above it, then replace the whole contents of your copy and save. Your book is unaffected; only the styling returns to the default.

Anything beyond this page, such as page headers with the chapter name, numbered chapters, or a different title page, means changing the template itself. The notes in `MAINTAINERS.md` are the starting point for that, and the template's own page is where to ask.
