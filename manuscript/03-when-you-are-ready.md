# Settings and Publishing

Everything about how the book looks lives in one small file called `book.yaml`, at the top of the repository. This chapter walks through it, then explains what happens when you save.

## The settings file

Each line is a name, a colon, and a value. Change only the part after the colon.

| Setting        | What it does                                          | Choices                        |
|----------------|-------------------------------------------------------|--------------------------------|
| `title`        | The title on the cover page and in the file details   | Any text, in quotes            |
| `subtitle`     | A second line under the title                         | Any text, or leave empty       |
| `author`       | Your name as it should appear                         | Any text                       |
| `year`         | Shown under your name on the title page               | A year, or leave empty         |
| `size`         | Page size of the PDF                                  | `6x9`, `letter` or `a4`        |
| `theme`        | Dark text on white, or light text on dark             | `light` or `dark`              |
| `accent_color` | Colour of chapter titles, headings and links          | Six hex digits, in quotes      |
| `cover_image`  | A picture for the first page and the EPUB cover       | A file in `assets/images`      |
| `toc`          | Whether to include a table of contents                | `true` or `false`              |

If you remove a line, the book uses a sensible default for it. If you misspell a value, the build stops and tells you which line to fix.

### Choosing a colour

The accent colour is written as six letters and digits, the way web designers write colours. A few that work well on a white page:

- `"2F6F8F"` is the calm blue used in this sample.
- `"8F3A2F"` is a warm brick red.
- `"2F6F4A"` is a deep green.
- `"5B3F8F"` is a soft purple.

Any colour picker on the web will show you the six-character code for a colour you like. Keep the quotes around it.

The fonts and the exact page colours live in the `theme` folder rather than in the settings file. A page in your repository, `docs/changing-the-look.md`, explains how to change them one line at a time.

### Your cover

The template ships with a plain placeholder cover so you can see where it goes. To use your own, upload a picture to `assets/images`, then change the `cover_image` line to its name. A portrait picture at least 1600 pixels wide looks sharp on every screen. For a 6x9 book, make it two units wide by three units tall.

To publish without a cover, delete the `cover_image` line.

## Bringing in a book you have already written

If the manuscript already exists in Google Docs or Word, you do not need to paste it chapter by chapter. Export the whole document (Google Docs: **File > Download > Markdown**; Word: save as **.docx**), open the `inbox` folder on the repository page, press **Add file**, then **Upload files**, and commit. A minute later the export has been split into one chapter file per heading, the pictures are in `assets/images`, and a build is running.

The import works best when chapter titles use the Heading 1 style, sections use Heading 2, the book title and your name are left out of the body, pictures have alt text, and a horizontal line marks each place you want a page break. The summary of the import run, under **Actions**, lists every file it created and anything worth checking.

## Making changes later

Once your chapters are in the `manuscript` folder there are two good ways to change them, and the size of the change decides which.

For small changes, edit in the browser. Open the chapter, press the pencil icon, change the words, and press **Commit changes**. A **Preview** tab next to **Edit** shows how the formatting will look before you save. Fixing a typo or adding a paragraph needs no formatting marks at all.

For a bigger rewrite, keep working where you wrote the book, export the whole thing again, and upload the new export to `inbox` just as you did the first time. The chapters are replaced with the new version and the old ones are moved to the `archive` folder, so nothing is lost.

If you keep one document per chapter, you can export only the chapter you changed and upload that. A file with a single chapter heading replaces the chapter with the same title and leaves the others alone; a title that does not exist yet becomes a new chapter at the end of the book.

Choose one home for your words, though. If you edit a chapter in the browser and later upload a fresh export from your word processor, the browser edits are not in the new version. They are still in `archive`, but you would have to copy them across by hand. Most people keep the word processor as the master copy until the book is finished, then switch to the browser for the final tidying.

## What happens when you save

Each time you press **Commit changes** on a chapter, a picture or the settings file, a small robot in the background does four things:

1. Reads your settings and checks every chapter for anything it cannot print.
2. Joins the chapters together in file-name order.
3. Typesets the PDF and packs the EPUB.
4. Attaches both files to the **Latest** release on your repository page.

While it works, a yellow dot shows next to your latest change. When it finishes, the dot becomes a green tick. The whole thing usually takes between two and five minutes.

If you save twice in quick succession, the first build is cancelled and only the newest one runs, so your minutes are never wasted on an out-of-date version.

## If the tick is red

A red cross means the build stopped. Click the cross, then click **Details**, and read the summary at the top of the page. It names the file and the line and says what to change. The common causes are:

- an emoji or symbol in the text;
- a picture that is mentioned in a chapter but is not in `assets/images`, or whose name is spelled differently;
- a chapter file without a `# Title` on its first line, or with two of them;
- a settings line with a misspelled value, such as `size: 6x8`.

Fix the line, save again, and the robot tries again by itself.

## Sharing the book

The files under **Releases** are yours to send anywhere: attach the PDF to an email, upload the EPUB to a store, or put either on your website. Each new save replaces them, so the link to **Latest** always points at the newest version.

That is everything. Delete these three sample chapters, write your first `# Chapter One`, and press save.
