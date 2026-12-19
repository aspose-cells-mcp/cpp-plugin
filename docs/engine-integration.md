# Context engine integration

[aspose-core-mcp/context-engine](https://github.com/aspose-core-mcp/context-engine)
[aspose-cells-mcp/cpp-server](https://github.com/aspose-cells-mcp/cpp-server)

Install and configure the context engine using its [public deployment guide](https://github.com/aspose-core-mcp/context-engine/blob/3345c541c50d9cd17139639c57e12afa9383e11d/DEPLOYMENT.md). The extractor itself has no runtime engine dependency, but ingestion orchestration and serving require a compatible engine implementing `adcs.extraction.v1` and the retrieval profile schema.

## Register the source checkout

Add the absolute path to this checkout's `plugin.json` to the engine catalog's `plugins` array. Preserve other catalog entries. The server catalog resolves its relative path from the `config/` directory.

```json
{
  "plugins": ["../plugins/cells-cpp/plugin.json"],
  "compositions": []
}
```

The [Cells C++ server](https://github.com/aspose-cells-mcp/cpp-server) supplies its own `config/product-platform-plugins.json`. Supply the following values to the engine ingestion CLI; use `adcs-platform-ingest` as documented in the [engine plugin guide](https://github.com/aspose-core-mcp/context-engine/blob/3345c541c50d9cd17139639c57e12afa9383e11d/docs/engine-only.md):

| Parameter | Value |
| --- | --- |
| Plugin ID | `aspose.cells.cpp` |
| `--catalog` | Absolute path to the engine catalog |
| `--workspace` | Plugin root for standalone sources, or `cpp-server/engine` for the server layout |
| `--python` | Absolute path to this checkout's `.venv/bin/python` |

On Windows the plugin interpreter is `.venv/Scripts/python.exe` under the plugin root. The server wrappers pass these paths automatically.

[Prepare sources](source-preparation.md) before validation. In the server layout, place the repositories under `engine/sources/` and the cache at `plugins/cells-cpp/sources/gist-examples.json`. Run from the server root after setup.

```powershell
.\scripts\ingest.ps1 --source-kind both --timeout 300
```

```sh
sh scripts/ingest.sh --source-kind both --timeout 300
```

Publish `docs` and `apiref` separately after validation. API publication requires PostgreSQL and `APIREF_STRUCTURED_STORE_ENABLED=true`.
 Validation can write engine operation metadata in the workspace; publishing requires a separate explicit `--publish` invocation and configured runtime stores. Follow the engine's deployment documentation for its storage and publication requirements.

## Retrieval serving

The server launchers set `ADCS_PRODUCT_PLUGIN_CATALOG` and `ADCS_RETRIEVAL_PLUGIN_CATALOG` to the same catalog. The manifest references `retrieval-profile.json`. Configure the engine's serving process to load the catalog; the existing integration supports `ADCS_RETRIEVAL_PLUGIN_CATALOG` with an absolute catalog path. The engine must support this profile's fields before enabling it. Reload or restart serving processes after profile updates to clear cached policies.

Extractor changes require re-extraction and publication of affected data. A service restart alone does not update stored symbols or excerpts. Retrieval-profile-only changes generally require a serving reload rather than reingestion.

## MCP and clients

Start the API through the server wrapper and connect to `/cells/cpp/mcp/v1/streamable-http`. Initialization returns `aspose-cells-cpp-mcp`. After publication, use `query_docs` for workbook creation guidance and `get_symbol` for `Aspose.Cells.Workbook.Save`. Check the C++ signatures and source links against the [extraction notes](extraction-notes.md).
