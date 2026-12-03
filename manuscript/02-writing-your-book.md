# Writing Your Book

This chapter is a working example of every kind of formatting the template understands. Open `manuscript/02-writing-your-book.md` in the editor and compare it with this page.

## Paragraphs and emphasis

Write paragraphs as you normally would. Leave one empty line between paragraphs. A single line break inside a paragraph is ignored, so you can break long lines wherever you like.

Use `*one star*` for *italic*, `**two stars**` for **bold**, and backticks for `a short piece of code or a file name`.

## Headings

A chapter title uses one `#`. Sections inside a chapter use `##`, and smaller headings use `###`. Only one line in each file may start with a single `#`.

### A smaller heading

Smaller headings are useful for a step inside a section, like this one.

## Lists

Bulleted lists start each line with a dash:

- Keep the line short.
- Leave an empty line before the list begins.
- Indent with two spaces to nest a point.
  - Like this one.

Numbered lists start each line with a number and a full stop. The numbers do not need to be in order; the build sorts that out.

1. Decide what the book is for.
2. Write the chapter titles first.
3. Fill in one chapter a day.

## Quotes

Start a line with `>` to set it as a quote:

> The secret of getting ahead is getting started. The secret of getting started is breaking your complex overwhelming tasks into small manageable tasks, and then starting on the first one.

## Pictures

Upload a picture to the `assets/images` folder, then place it with an exclamation mark, a description in square brackets, and the path in round brackets:

```markdown
![A simple diagram of the writing process](assets/images/sample-figure.png)
```

The description becomes the caption under the picture and is read aloud by screen readers.

![A simple diagram of the writing process](assets/images/sample-figure.png)

File names must not contain spaces. Use `my-picture.png`, not `my picture.png`. PNG and JPG both work.

## Links and footnotes

Put the link text in square brackets and the address in round brackets: `[the GitHub guides](https://docs.github.com)` becomes [the GitHub guides](https://docs.github.com). In the printed PDF the text is coloured; in the EPUB it is a tappable link.

Footnotes work too.[^1] Write `[^1]` in the text, then put the note on its own line anywhere in the file, starting with `[^1]:`.

[^1]: This is the footnote. It appears at the bottom of the page in the PDF and at the end of the chapter in the EPUB.

## Tables

Tables are drawn with vertical bars and a row of dashes under the header:

```markdown
| Day | Task              | Minutes |
|-----|-------------------|---------|
| 1   | Outline           | 30      |
| 2   | Draft chapter one | 60      |
```

| Day | Task              | Minutes |
|-----|-------------------|---------|
| 1   | Outline           | 30      |
| 2   | Draft chapter one | 60      |
| 3   | Read it aloud     | 20      |

Keep tables narrow. Three or four short columns fit a 6x9 page; a wide table will be squeezed.

## Page breaks

To force the next text onto a new page, put three dashes on a line by themselves, with an empty line above and below:

```markdown
The last line of a section.

---

The first line on the new page.
```

Every chapter already starts on a new page, so you only need this inside a chapter.

---

## What to avoid

Two things stop the build on purpose, because the book fonts cannot print them.

**Emoji and picture symbols.** Checkmarks, stars, hearts and faces are not available in the fonts the book uses. If one slips in, the build stops and tells you the file and line. Use words instead.

**Pasted formatting from Word or Google Docs.** Copy text, not formatting. If you paste from a word processor and the build complains about a strange character, retype that character.

Anything else that is plain text is fine, including accents, dashes, curly quotes and currency symbols.
