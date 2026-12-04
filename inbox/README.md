# Inbox: drop your exported manuscript here

Already written your book somewhere else? Put the exported file in this folder and it is turned into chapters for you.

1. **Google Docs:** File > Download > Markdown (.md). **Word:** save as .docx. (Google Docs can also download as .docx.)
2. In this folder press **Add file > Upload files**, choose the export, and press **Commit changes**.
3. Wait a minute. The file is split into one chapter per heading in `manuscript/`, the pictures are saved to `assets/images/`, and a book build starts. The upload itself is moved to `archive/`, so nothing is lost.
4. Open the **Actions** tab, click the latest **Import manuscript** run, and read its summary. It lists every chapter file and anything to check, such as pictures without a description.

Chapters come from your Heading 1 lines. If the document has only one Heading 1 (the book title) and several Heading 2s, the Heading 2s become the chapters.

Any chapters already in `manuscript/` are moved to `archive/` first. The untouched sample chapters are simply removed.
