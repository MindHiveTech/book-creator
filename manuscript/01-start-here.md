# Start Here

You are reading the sample book that comes with this template. It built itself, from the three files in the `manuscript` folder, the moment this repository was created. That is the whole idea: you write, you save, and a finished book appears.

This chapter explains what to do next. The second chapter shows every kind of formatting you can use. The third explains the settings file and what happens when you publish. When you are ready, delete these three files and write your own.

## How your book comes together

Each file in the `manuscript` folder is one chapter. Files are placed in the book in alphabetical order, which is why their names start with numbers: `01-start-here.md`, `02-writing-your-book.md`, and so on. To add a chapter, add a file. To reorder chapters, rename the files.

The first line of every chapter file is its title, written with a single `#` and a space:

```markdown
# The Day Everything Changed
```

Everything under that line, until the end of the file, belongs to that chapter.

## The five steps

1. **Make your copy.** On the template page, press **Use this template** and give your book a name. The copy can be private.
2. **Fill in the settings.** Open `book.yaml`, change the title, subtitle, author and year, and press **Commit changes**.
3. **Write.** Open the `manuscript` folder and edit the chapter files, or add new ones. Put pictures in `assets/images`. If the book already exists in Google Docs, Word or another program, export it and upload the export to the `inbox` folder instead; chapter three explains how.
4. **Wait for the tick.** Every time you save, the book rebuilds. A green tick next to the latest change means it worked. This takes a few minutes.
5. **Download.** On the right side of the repository page, under **Releases**, open **Latest** and download `book.pdf` or `book.epub`.

Nothing needs to be installed on your computer, and there is nothing to pay for.

## A note on writing in the browser

The GitHub editor is a plain text box. It does not have bold buttons or font menus. Instead you type small marks, like `**bold**` or `## A Heading`, and the build turns them into the formatting you see here. The next chapter lists all of them. There are fewer than a dozen, and you will know them by heart after one chapter of your own.
