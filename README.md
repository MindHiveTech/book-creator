# Write a book in your browser

This template turns the chapters of your book into a finished **PDF** and **EPUB**. You keep your words in a folder on a website called GitHub, press save, and a few minutes later the book is ready to download. There is nothing to install, nothing to pay for, and you do not need to know anything about how it works underneath.

You can write here from scratch, or bring a book you have already written in Google Docs, Word or anywhere else that can export a document.

## Getting started

There are four steps. Each one is a few clicks, and each has a link to GitHub's own help page if you want to see it in more detail.

### 1. Get your own copy

GitHub stores files in named folders it calls **repositories**. This page is a template repository; you make your own copy of it and that copy becomes your book.

- If you do not have a GitHub account yet, make a free one: [Creating an account on GitHub](https://docs.github.com/en/get-started/start-your-journey/creating-an-account-on-github).
- At the top of this page press the green **Use this template** button, then **Create a new repository**. Give it a name (your book's title works well), choose **Private** if you do not want anyone else to see it, and press **Create repository**. Help page: [Creating a repository from a template](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-repository-from-a-template).

![The Use this template button on the template page, with Create a new repository in its menu](docs/images/step-1-use-template.png)

![The Create a new repository form with the name my-first-book filled in and Private chosen](docs/images/step-1-new-repository.png)

Your copy starts building the sample book straight away. After a minute or two a green tick appears next to the latest change on the page. That tick is how you will always know a build worked.

### 2. Tell it about your book

Open the file called `book.yaml`. It is a short list of settings: title, subtitle, author, year, page size and a few more. Press the pencil icon to edit it, change the words after the colons, then press **Commit changes** twice. "Commit changes" is GitHub's name for Save. Help page: [Editing files](https://docs.github.com/en/repositories/working-with-files/managing-files/editing-files).

![book.yaml open in the editor, with the title line selected and the Commit changes button at the top right](docs/images/step-2-book-yaml.png)

Every setting is explained in the third chapter of the sample book and in the notes inside the file itself.

### 3. Bring in your words

Your chapters live in the `manuscript` folder, one file per chapter. There are two ways to fill it.

**If the book already exists somewhere else** (Google Docs, Word, Pages, Scrivener, anything that can export a document), export the whole book as a Word file (.docx) or, from Google Docs, as Markdown (.md), using **File > Download**. Then open the `inbox` folder here, press **Add file > Upload files**, choose the export, and press **Commit changes**. About a minute later the book has been split into chapter files for you, the pictures have been saved, and a build is running. The `inbox` folder's own page explains the details. Help pages: [Adding a file to a repository](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository), [Download a file from Google Docs](https://support.google.com/docs/answer/49114).

**If you are starting fresh**, open the `manuscript` folder, open one of the three sample chapters, press the pencil icon, and replace the words with your own. To add a chapter, press **Add file > Create new file** and name it like the others: `04-your-chapter-name.md`. The numbers set the order. Help page: [Creating new files](https://docs.github.com/en/repositories/working-with-files/managing-files/creating-new-files).

![The manuscript folder with the three sample chapters and the Add file menu open, showing Create new file and Upload files](docs/images/step-3-manuscript.png)

### 4. Get your book

Every time you save a chapter, a picture or the settings file, the book is rebuilt. A yellow dot next to the latest change means it is working; a green tick means it is done. On the right-hand side of the repository page, under **Releases**, click **Latest** and download `book.pdf`, `book.epub`, or both. Each new save replaces them, so **Latest** is always the newest version. Help page: [About releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases).

![The repository page after a build, with a green tick next to the latest change](docs/images/step-4-green-tick.png)

![The Latest release page listing book.epub and book.pdf under Assets](docs/images/step-5-release.png)

That is the whole process. The rest of this page is for when you come back to make changes.

## Words you will meet

| Word | What it means here |
|---|---|
| **Repository** | A named folder on GitHub. Your copy of this template is one. People shorten it to "repo". |
| **Commit changes** | Save. GitHub keeps every version you ever saved, so nothing is lost by saving. |
| **Markdown** | The way formatting is written in a chapter file: a few plain-text marks such as `**bold**` or `## A heading` instead of buttons. The second chapter of the sample book shows all of them. Learn more: [Basic writing and formatting syntax](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax), or the [Markdown Guide](https://www.markdownguide.org/basic-syntax/). |
| **Actions** | The tab where you can watch a build run, and read its summary when something needs fixing. |
| **The tick** | Green means the last build worked, yellow means it is running, red means it stopped and the summary says why. |
| **Release** | The place on the repository page where the finished PDF and EPUB are kept. |
| **Inbox** | The folder you upload an exported manuscript into. **Archive** is where the upload, and any chapters it replaced, are moved afterwards. |

## Making changes later

Your words now live in the `manuscript` folder, one file per chapter. There are two good ways to change them. Pick the one that matches the size of the change.

**For small changes, edit in the browser.** Open the chapter, press the pencil icon, change the words, and press **Commit changes**. There is a **Preview** tab next to **Edit** that shows how the formatting will look. For a typo or a new paragraph you need no formatting marks at all; for a heading, a list or a quote you need the handful shown in the sample book's second chapter. Help page: [Editing files](https://docs.github.com/en/repositories/working-with-files/managing-files/editing-files).

**For a bigger rewrite, keep writing where you wrote the book.** Make the changes in your word processor, export the whole book again, and upload the new export to `inbox` just like the first time. The chapters are replaced with the new version and the old ones are moved to `archive`, so nothing is lost.

**For one chapter at a time, upload just that chapter.** If you keep one document per chapter, export the chapter you changed and upload it to `inbox`. A file with a single chapter heading replaces the chapter with the same title and leaves the others alone; a title that does not exist yet is added as a new chapter at the end.

**One rule:** choose one home for your words. If you edit a chapter in the browser and later re-upload the whole book from your word processor, the browser edits are not in the new version. They are kept in `archive`, but you would have to copy them across by hand. Most people either keep the word processor as the master copy until the book is finished and then switch to the browser, or switch to the browser as soon as the first import is in.

**Pictures.** Upload them to `assets/images` (**Add file > Upload files**). Picture file names must not contain spaces. Then mention the picture in your chapter as `![What the picture shows](assets/images/your-file.png)`; the words in the square brackets become the caption.

**Removing the sample chapters.** If you started fresh and still have them, open each one, use the **...** menu, then **Delete file**. Help page: [Deleting files in a repository](https://docs.github.com/en/repositories/working-with-files/managing-files/deleting-files-in-a-repository).

**Changing the look.** Light or dark page, accent colour, page size, cover and whether there is a contents page are all settings in `book.yaml`, safe to change at any time. The fonts and the exact colours live in the `theme` folder and are a step up: one line at a time, and the tick tells you if it went wrong. A second complete design, Eisvogel, is included and switches on with one line, and other ready-made looks can be dropped in the same way. [Changing the look of your book](docs/changing-the-look.md) walks through all of it.

**If you would like a bigger editor with a live preview**, press the full stop key (`.`) while looking at your repository. GitHub opens its browser-based editor in a new tab, with the file list on the left and a preview you can open next to the text. It needs no installation and saves back to the same place. Help page: [Using VS Code for the Web from GitHub](https://docs.github.com/en/codespaces/the-githubdev-web-based-editor). It is optional; the pencil icon does everything you need.

## If the tick is red

A red cross means the build stopped before finishing. Click the cross, click **Details**, and read the summary at the top of the page. It names the file and the line and tells you what to change, in plain sentences. The usual causes:

- An emoji or symbol in the text. The book fonts cannot print them. Use words.
- A picture mentioned in a chapter that is not in `assets/images`, or whose name is spelled differently (capital letters count).
- A chapter file that does not start with a `# Title` line, or that has two of them.
- A setting in `book.yaml` with a value the template does not know, such as `size: 6x8`.

Fix the line, save, and the build runs again by itself.

## Good to know

- **Private is fine.** A free GitHub account includes enough build time for roughly a thousand builds a month on a private repository, and public repositories have no limit. Details: [GitHub's plans](https://docs.github.com/en/get-started/learning-about-github/githubs-plans) and [GitHub Actions billing](https://docs.github.com/en/billing/managing-billing-for-your-products/about-billing-for-github-actions). You can change between private and public at any time: [Setting repository visibility](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility).
- **Saving twice quickly is fine.** The older build is cancelled; only the newest runs.
- **Your words stay yours.** This template is published under the MIT licence; your book is not. Nothing is sent anywhere but your own repository.
- **Fonts.** The PDF uses Libertinus Serif, Inter and JetBrains Mono, all free under the SIL Open Font License. Their licences are in `theme/fonts/`.
- **Selling the book.** The PDF is ready to send or sell as it is. The EPUB is the format Kindle Direct Publishing, Apple Books and Kobo accept; each store has its own cover-size rules, which are outside what this template does.

Technical notes for people who want to change how the template works are in [MAINTAINERS.md](MAINTAINERS.md).
