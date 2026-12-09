# Cells C++ extraction

The independent Python worker adapts the Words C++ parser and chunking contract to Aspose.Cells. Native signatures retain `::`; lookup names use dots. Foreign-language code examples are excluded. Gist shortcodes require the prepared offline cache; missing examples fail explicitly.

Regression fixtures use real Cells Workbook, Worksheet, Cell, SaveFormat, PdfSaveOptions and range pages. Retrieval rules target PDF export, formulas, cell values and ranges. No Words mail merge or watermark APIs are registered.

Both upstream sources use english/cpp. Full-corpus extraction needs separately downloaded sources and prepared Gists. Publication and live retrieval additionally require configured engine stores. See verification.md for the audited revisions.

## Cells-specific parsing

- Match native operator declarations to their source titles/link titles. Hugo paths such as operator_asm and operator_bool are URL slugs, not API names.
- Preserve conversion operators, array typedef declarations, template members and destructors.
- Exclude explicitly labelled foreign SDK examples from both documentation and API pages, preserving source line numbers for overload-local parameters and remarks.
- Preserve escaped C++ template types such as Vector <Style> in API tables; these are not HTML style elements.
- A source with no Gist shortcodes can complete preparation offline with an empty cache. Existing referenced examples still require valid cached content and revisions.
