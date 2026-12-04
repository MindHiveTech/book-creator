# Ready-made looks

A look is a Pandoc LaTeX template: one `.tex` file that decides how the PDF is typeset. The standard look is `theme/template.tex`. Any other `.tex` file in this folder can be chosen instead by adding one line to `book.yaml`:

```yaml
template: theme/looks/eisvogel.tex
```

| File | What it is |
|---|---|
| `eisvogel.tex` | Eisvogel 3.5.1 by Pascal Wagler and contributors, the most widely used Pandoc template: a coloured title page, running headers, clean modern type. BSD licence, see `LICENSE-eisvogel.txt`. Its own settings go in `theme/variables.yaml`; `docs/changing-the-look.md` has a starter set. |
| `plain.tex` | Pandoc's own default template, unchanged: a classic, understated layout with no colour. Here as a working example and a fallback. |

Looks from elsewhere go in this folder too. Their own settings go in `theme/variables.yaml`, which the build passes to Pandoc when the file exists.
