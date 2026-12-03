-- A line containing only `---` is a page break in both the PDF and the EPUB.
-- Pandoc reads `---` as a horizontal rule; this filter turns every rule into
-- a page break for the output format being written.
function HorizontalRule()
  if FORMAT:match('latex') then
    return pandoc.RawBlock('latex', '\\newpage')
  elseif FORMAT:match('epub') or FORMAT:match('html') then
    return pandoc.RawBlock('html', '<div class="page-break"></div>')
  end
  return nil
end
