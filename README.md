# Aspose.Cells for C++ Extraction Plugin

Prepare Aspose.Cells for C++ documentation and API references for retrieval through the Aspose context engine and MCP server.

This Python package discovers Markdown sources, extracts documentation and C++ examples, produces semantic chunks and structured API symbols, and supplies a declarative retrieval profile. Its runtime uses only the Python standard library; it does not import the context engine or other plugins.

## Project family

Publication organization: [aspose-cells-mcp](https://github.com/aspose-cells-mcp).

| Project | Role | Repository |
| --- | --- | --- |
| cpp-plugin | Extraction and retrieval configuration (this repository) | [aspose-cells-mcp/cpp-plugin](https://github.com/aspose-cells-mcp/cpp-plugin) |
| aspose-context-engine-core | Ingestion, indexing, storage, and retrieval integration | [aspose-core-mcp/context-engine](https://github.com/aspose-core-mcp/context-engine) |
| Aspose.Cells for C++ MCP server | Exposes retrieval and API tools to clients | [aspose-cells-mcp/cpp-server](https://github.com/aspose-cells-mcp/cpp-server) |

The [worker contract](docs/worker-contract.md) includes a runnable request. The worker reads one `adcs.extraction.v1` JSON request from standard input and writes one JSON response. The MCP server handles client connections.

## Quick start

Use Python 3.12 or newer. Git is required to prepare external source repositories and Gist examples. Run these commands from the plugin root.

```sh
python3.12 -m venv .venv
PYTHONPATH=src .venv/bin/python -m unittest discover -s tests -v
```

On Windows, use PowerShell.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The tests run the [isolated worker](worker.py) with [local fixtures](tests/fixtures/), including C++ examples and `Workbook.Save` overloads. They require no engine, source downloads, credentials or network access.

## Prepare real sources and integrate

1. Follow [source preparation](docs/source-preparation.md) to prepare [documentation](https://github.com/aspose-cells-mcp/docs) from `master` and [API references](https://github.com/aspose-cells-mcp/reference) from `main`. Both use `english/cpp`.
2. Prepare the Gist cache with `adcs_cells_cpp.gist_examples` before extracting pages that reference external examples. See [extraction notes](docs/extraction-notes.md).
3. Follow [engine integration](docs/engine-integration.md) to register `plugin.json` in the engine catalog and validate extraction before publishing indexed content.
4. Deploy the [Cells C++ MCP server](https://github.com/aspose-cells-mcp/cpp-server) and connect your client.

The [engine integration guide](https://github.com/aspose-core-mcp/context-engine/blob/3345c541c50d9cd17139639c57e12afa9383e11d/docs/engine-only.md) covers ingestion. In a server checkout, source repositories live under `engine/sources/` and the cache lives at `plugins/cells-cpp/sources/gist-examples.json`.

## Repository layout

| Path | Purpose |
| --- | --- |
| `plugin.json` | Plugin identity, source locations, worker command, and retrieval-profile path |
| `worker.py` | Isolated source-checkout launcher |
| `src/adcs_cells_cpp/` | Extraction, normalization, chunking, symbol, and Gist-cache implementation |
| `retrieval-profile.json` | Product-specific retrieval preferences and namespace exclusions |
| `tests/` | Unit and fixture-based regression tests |
| `scripts/audit_sources.py` | Audit plugin-local documentation and API sources |
| `scripts/verify_installation.py` | Verify the installed module and console command |
| `docs/` | Extraction behavior and verification records |

## Package installation

Use a standalone virtual environment with pip. The server creates its own plugin environment without pip.

```sh
.venv/bin/python -m pip install .
.venv/bin/python scripts/verify_installation.py
```

The verification script tests the installed module and `.venv/bin/adcs-cells-cpp-extract`. The distribution is named `adcs-cells-cpp-extractor`; the import namespace is `adcs_cells_cpp` and the plugin identity is `aspose.cells.cpp`. These stable integration names are independent of the public repository name.

Use a source checkout for engine integration. The wheel does not bundle `plugin.json`, `retrieval-profile.json`, source corpora, or the prepared Gist cache. Building a wheel also requires the setuptools build dependency declared in `pyproject.toml`.

## Development and license

See [extraction notes](docs/extraction-notes.md) and [full-source audit instructions](docs/source-preparation.md#optional-full-source-audit). [GitHub Actions](.github/workflows/tests.yml) runs the regression suite and checks the installed package and console command on Python 3.12.

Licensed under [MIT](LICENSE), preserving Aspose Pty Ltd attribution. Downloaded documentation and examples retain their upstream terms and attribution.
