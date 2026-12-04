# Ready-made looks

A look is a Pandoc LaTeX template: one `.tex` file that decides how the PDF is typeset. The standard look is `theme/template.tex`. Any other `.tex` file in this folder can be chosen instead by adding one line to `book.yaml`:

```yaml
template: theme/looks/plain.tex
```

- `plain.tex` is Pandoc's own default template, unchanged: a classic, understated layout with no colour. It is here as a working example and as a fallback.

Looks from elsewhere go in this folder too; `docs/changing-the-look.md` explains where to find them and what to expect. Their own settings go in `theme/variables.yaml`, which the build passes to Pandoc when the file exists.
