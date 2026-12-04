# Write a book in your browser

This template turns plain text chapters into a finished **PDF** and **EPUB**. You write in the GitHub editor, press save, and a few minutes later your book is ready to download. Nothing to install, nothing to pay for, no technical knowledge needed.

The template comes with a three-chapter sample book that explains itself. Build it first, read it, then replace it with your own.

## The five steps

### 1. Make your copy

Press the green **Use this template** button at the top of this page, then **Create a new repository**. Give it a name (your book's title works well). You can keep it **Private**. Press **Create repository**.

<!-- screenshot: docs/images/step-1-use-template.png — the "Use this template" button and the new-repository form -->

Your copy builds the sample book straight away. After two or three minutes a green tick appears next to the latest change on the repository page.

### 2. Fill in your details

Open the file `book.yaml`, press the pencil icon to edit it, and change the title, subtitle, author and year. Press **Commit changes**, then **Commit changes** again in the box that appears.

<!-- screenshot: docs/images/step-2-book-yaml.png — book.yaml open in the editor with the title line highlighted -->

Every setting in that file is explained in the sample book's third chapter, and in the comments in the file itself.

### 3. Write your chapters

Open the `manuscript` folder. Each file is one chapter, and they appear in the book in file-name order, so start the names with numbers: `01-introduction.md`, `02-the-first-step.md`, and so on.

- To edit a chapter, open it and press the pencil icon.
- To add a chapter, press **Add file**, then **Create new file**, and name it like the others.
- To delete the sample chapters, open each one and use the **...** menu, then **Delete file**.

The first line of every chapter is its title, written as `# Chapter Title`. The sample book's second chapter shows every other mark you can use: bold, lists, quotes, pictures, tables, links and page breaks.

To add pictures, open the `assets/images` folder, press **Add file**, then **Upload files**. Then mention the picture in your chapter as `![What the picture shows](assets/images/your-file.png)`. Picture file names must not contain spaces.

<!-- screenshot: docs/images/step-3-manuscript.png — the manuscript folder with the sample chapters and the Add file menu open -->

#### Already written it in Google Docs or Word?

You do not have to paste chapters one by one. Export the whole book (Google Docs: **File > Download > Markdown**; Word: save as **.docx**), open the `inbox` folder, press **Add file > Upload files**, and commit. Within a minute the export is split into one chapter file per heading, the pictures are saved to `assets/images`, and a build starts. The import run's summary (under **Actions**) lists the files it made and anything to check. Tips for a clean import:

- Use the Heading 1 style for chapter titles and Heading 2 for sections. Bold text that only looks like a heading stays a paragraph.
- Keep the book title and your name out of the body; they come from `book.yaml`.
- Insert a horizontal line (in Google Docs: **Insert > Horizontal line**) wherever you want a page break.
- Give pictures alt text; it becomes the caption.

### 4. Wait for the green tick

Every time you save a chapter, a picture or the settings file, your book is rebuilt. A yellow dot next to the latest change means it is working. A green tick means it is done. This takes between two and five minutes.

<!-- screenshot: docs/images/step-4-green-tick.png — the commit row with the green tick -->

### 5. Download your book

On the right-hand side of the repository page, under **Releases**, click **Latest**. Download `book.pdf`, `book.epub`, or both. Each new save replaces them, so this is always the newest version.

<!-- screenshot: docs/images/step-5-release.png — the Latest release with book.pdf and book.epub -->

## If the tick is red

A red cross means the build stopped before finishing. Click the cross, click **Details**, and read the summary at the top of the page. It names the file and the line and tells you what to change. The usual causes:

- An emoji or symbol in the text. The book fonts cannot print them. Use words.
- A picture mentioned in a chapter that is not in `assets/images`, or whose name is spelled differently (capital letters count).
- A chapter file that does not start with a `# Title` line, or that has two of them.
- A setting in `book.yaml` with a value the template does not know, such as `size: 6x8`.

Fix the line, save, and the build runs again by itself.

## Good to know

- **Private is fine.** A free GitHub account includes enough build time for roughly four hundred builds a month on a private repository. Public repositories have no limit.
- **Saving twice quickly is fine.** The older build is cancelled; only the newest runs.
- **Your words stay yours.** This template is published under the MIT licence; your book is not. Nothing is sent anywhere but your own repository.
- **Fonts.** The PDF uses Libertinus Serif, Inter and JetBrains Mono, all free under the SIL Open Font License. Their licences are in `theme/fonts/`.

Technical notes for people who want to change how the template works are in [MAINTAINERS.md](MAINTAINERS.md).
