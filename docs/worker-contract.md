# Worker contract

The worker accepts one JSON request on stdin, prints one JSON response on stdout, and exits. Launch it from a source checkout with `python -I worker.py`.

Required identity fields:

```json
{
  "contract": "adcs.extraction.v1",
  "plugin_id": "aspose.cells.cpp",
  "product_id": "aspose.cells",
  "language": "cpp",
  "source_kind": "apiref",
  "operation": "extract"
}
```

`source_kind` is `docs` or `apiref`. The remaining fields depend on the operation.

## Discovery

For `operation: discover`, supply `repo_root` and `source_prefix`. Use `english/cpp` for both sources as specified in [plugin.json](../plugin.json). Discovery uses the supplied prefix. The prefix must be a relative directory inside the repository. Discovery returns `result.files`, a sorted list of eligible Markdown paths relative to that repository. Missing content or an escaping prefix is an error.

## Extraction

Save this complete request as `request.json` outside the tracked files, for example in `artifacts/` under the plugin root. It uses inline Markdown from the [conversion operator fixture](../tests/fixtures/operator-bool.md).

```json
{
  "contract": "adcs.extraction.v1",
  "plugin_id": "aspose.cells.cpp",
  "product_id": "aspose.cells",
  "language": "cpp",
  "operation": "extract",
  "source_kind": "apiref",
  "repo_id": "aspose.cells.cpp.apiref",
  "product_family": "aspose",
  "source_path": "sources/api-reference/english/cpp/aspose.cells/workbook/operator_bool/_index.md",
  "relative_repo_path": "english/cpp/aspose.cells/workbook/operator_bool/_index.md",
  "source_prefix": "english/cpp",
  "layout_detection": {
    "layout_type": "doc_locale/programming_language/namespace"
  },
  "canonical_base_url": "https://reference.aspose.com/cells/cpp",
  "source_revision": "fixture",
  "raw_markdown": "\ufeff---\ntitle: Aspose::Cells::Workbook::operator bool method\nlinktitle: operator bool\nsecond_title: Aspose.Cells for C++ API Reference\ndescription: 'Aspose::Cells::Workbook::operator bool method. operator bool() in C++.'\ntype: docs\nweight: 400\nurl: /cpp/aspose.cells/workbook/operator_bool/\n---\n## Workbook::operator bool method\n\n\noperator bool()\n\n```cpp\nAspose::Cells::Workbook::operator bool() const\n```\n\n\n## ReturnValue\n\nReturns true if the implementation object is not nullptr. Otherwise, returns false"
}
```

From the plugin root, choose the command for your shell.

```sh
.venv/bin/python -I worker.py < artifacts/request.json
```

```powershell
Get-Content -Raw -Encoding UTF8 artifacts/request.json | .\.venv\Scripts\python.exe -I worker.py
```

The first symbol should have `member_fqn` equal to `Aspose.Cells.Workbook.operator bool`. For real content, supply the source revision and paths from the [prepared repository](source-preparation.md).

A successful response contains `contract`, `plugin_id`, `plugin_version`, and `result`. The result contains `page`, `normalized_document`, `chunk_records`, and `symbols` (empty for documentation extraction).

Errors return an `error` object with `type` and `message`, and exit status 1. A successful response exits with status 0. The worker is not a persistent JSON-lines or HTTP server.
