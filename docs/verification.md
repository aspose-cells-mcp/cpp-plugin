# Cells C++ plugin verification

Verified on 2026-12-09 with Python 3.12.10. This record concerns the standalone cpp-plugin, not a deployed MCP service.

## Sources

| Source | Branch | Prefix | Audited revision |
| --- | --- | --- | --- |
| aspose-cells-mcp/docs | master | english/cpp | 5174c38481fbc4d4b4f6d2fb790bfc6550145d09 |
| aspose-cells-mcp/reference | main | english/cpp | 0c59774bb4600a49a3de95445f2c43b0ba305e5e |

Prepared all 106 referenced Gist examples with recorded content hashes and revisions. No historical recovery was required. Source checkouts were clean. Extraction then ran offline, validating every response against the shared engine's ExtractionResponse schema.

## Final full-corpus audit

| Metric | Documentation | API reference |
| --- | ---: | ---: |
| Discovered and extracted Markdown pages | 646 | 10,792 |
| Chunks | 1,202 | 11,097 |
| API symbols / overload records | 0 | 12,751 |
| Extraction or schema failures | 0 | 0 |
| Missing API signatures | 0 | 0 |
| Retained foreign-language examples | 0 | 0 |

The documentation audit reports 54 explicitly labelled foreign-language blocks excluded from C++ retrieval. These are upstream content warnings, not failed pages. No API parsing warnings remain. The machine-readable report is saved locally at artifacts/corpus-audit.json and is Git-ignored.

## Fixes made during review

- Resolved 1,034 missing API signatures: encoded operator paths, conversion operators and an array typedef required Cells-specific handling.
- Preserved complete API tables containing escaped C++ Style template arguments; these previously triggered HTML style removal.
- Applied foreign-language filtering to both documentation and API references, including language aliases, without shifting API line numbers.
- Corrected the default source prefix to english/cpp and allowed Gist preparation to succeed for sources without shortcodes.
- Added real upstream regression fixtures for operators, a destructor, an array typedef and ImportTableOptions.

## Additional checks

- 16 standalone offline regression tests passed.
- Built and installed the wheel in an isolated environment.
- Verified both `python -I -m adcs_cells_cpp.worker` and the installed `adcs-cells-cpp-extract` console entry point against an operator fixture.
- Added installed-package verification to GitHub Actions and GitLab CI definitions. Hosted CI has not been run.

Reproduce with the [source preparation commands](source-preparation.md), then:

```text
python -m unittest discover -s tests -v
python -m pip install .
python scripts/verify_installation.py
python scripts/audit_sources.py --output artifacts/corpus-audit.json --engine-schema
```

The schema audit requires an environment with the shared context engine installed; regular extraction and regression tests do not. Downloaded corpora and the prepared Gist cache are not packaged in the wheel.

These checks establish extraction and packaging behavior for the recorded revisions. They do not establish SDK compilation, live index publication, embedding quality, or deployed retrieval quality. The Words plugin and the server's bundled Cells plugin were not changed during this standalone-plugin review.
