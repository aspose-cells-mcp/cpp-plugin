# Extraction behavior

## Scope and canonical citations

[The manifest](../plugin.json) selects `english/cpp` for both source repositories. The worker checks the product and language fields and rejects extracted pages whose layout does not identify C++. Discovery uses the caller's relative prefix, so pass the manifest value.

Documentation citations use [docs.aspose.com/cells/cpp](https://docs.aspose.com/cells/cpp/) and API citations use [reference.aspose.com/cells/cpp](https://reference.aspose.com/cells/cpp/). Explicit heading IDs can identify sections within a page.

## API symbols and code examples

Native signatures preserve `::`. Lookup identifiers use dots, as in `Aspose.Cells.Workbook.Save`. Overloads share a lookup name and retain distinct signatures. The extractor uses source declarations and keeps example code separate.

- Resolve encoded paths such as `operator_bool` and `operator_asm` using the source title or link title.
- Preserve conversion operators, array typedefs, template members and destructors.
- Keep escaped template types such as `Vector<Style>` in API tables.
- Exclude explicitly labeled foreign-language code blocks while preserving line numbers for overload parameters and remarks.

See [the worker contract](worker-contract.md) for a runnable operator example and [source preparation](source-preparation.md#optional-full-source-audit) for the full-corpus audit.

## Gist examples

[Prepare the Gist cache](source-preparation.md#prepare-gist-examples) before extraction. The worker reads cached files offline and reports missing or corrupt referenced examples. Pages without Gist shortcodes need no downloads.

## Retrieval profile

The [retrieval profile](../retrieval-profile.json) has no excluded namespaces. Its four ranking rules prefer the following symbols when the listed terms match.

| Terms | Preferred symbols |
| --- | --- |
| PDF | `Aspose.Cells.Workbook.Save`, `Aspose.Cells.PdfSaveOptions` |
| calculate, formula | `Aspose.Cells.Workbook.CalculateFormula`, `Aspose.Cells.Cell.SetFormula` |
| cell, value | `Aspose.Cells.Cell.PutValue` |
| range | `Aspose.Cells.Cells.CreateRange` |

See [engine integration](engine-integration.md#retrieval-serving) for profile reload and publication guidance.
