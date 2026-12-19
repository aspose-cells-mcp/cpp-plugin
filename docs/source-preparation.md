# Source preparation

[plugin.json](../plugin.json) is authoritative for repository URLs, branches, prefixes, and layout metadata. Source paths are relative to the engine ingestion workspace; use this checkout as that workspace with the default manifest.

For standalone audits, run the following commands from the plugin root. For server ingestion, run the Git commands from the server's `engine/` directory instead. See [engine integration](engine-integration.md) for the workspace layout. Clone only when the destinations are absent.

On Windows use `New-Item -ItemType Directory -Force sources` in PowerShell in place of `mkdir -p sources`. The Git commands are the same.

```sh
mkdir -p sources
git clone --filter=blob:none --sparse --branch master https://github.com/aspose-cells-mcp/docs.git sources/documentation-current
git -C sources/documentation-current sparse-checkout set english/cpp
git clone --filter=blob:none --sparse --branch main https://github.com/aspose-cells-mcp/reference.git sources/api-reference
git -C sources/api-reference sparse-checkout set english/cpp
```

These public repositories provide the documentation and API reference source content for this plugin. Documentation uses the `master` branch and `english/cpp` prefix; API reference uses `main` and `english/cpp`. Citations continue to point to the published pages on `docs.aspose.com` and `reference.aspose.com`.

For existing checkouts, inspect each origin with `git remote -v`. Only change an origin if it should point to the corresponding public repository.

```sh
git -C sources/documentation-current remote set-url origin https://github.com/aspose-cells-mcp/docs.git
git -C sources/api-reference remote set-url origin https://github.com/aspose-cells-mcp/reference.git
```

Changing the plugin configuration or a Git remote does not refresh an already published index. Synchronize the sources, prepare the Gist cache, and run the normal ingestion and publication workflow to update indexed content. Preserve any local source changes before synchronization.

Expected standalone layout

```text
sources/
  documentation-current/english/cpp/
  api-reference/english/cpp/
  gist-examples.json
```

## Prepare Gist examples

From the plugin root, use the environment from the [quick start](../README.md#quick-start).

```sh
PYTHONPATH=src .venv/bin/python -m adcs_cells_cpp.gist_examples --source-root sources/documentation-current/english/cpp --cache sources/gist-examples.json --resolve-history
```

Windows PowerShell equivalent

```powershell
$env:PYTHONPATH = Join-Path $PWD 'src'
.\.venv\Scripts\python.exe -m adcs_cells_cpp.gist_examples --source-root sources/documentation-current/english/cpp --cache sources/gist-examples.json --resolve-history
```

For the server layout, run from the plugin root and replace the source root with `../../engine/sources/documentation-current/english/cpp`. Keep the cache in the plugin. The `--resolve-history` option searches older Gist revisions for missing filenames.

This explicit network step fetches referenced public Gist files and records pinned revisions and checksums. Existing valid entries are reused; `--refresh` updates them. Extraction itself uses the cache offline. Missing or corrupt referenced examples fail extraction rather than silently dropping code. Do not prepare the same cache concurrently.

Keep the default cache path when using the source worker: `--cache` changes the preparation destination, not the worker's lookup location.

## Reproducibility

Record `git rev-parse HEAD` and verify `git status --short` is clean in each source checkout before ingestion. Preserve the Gist cache with the ingestion records because documentation revisions alone do not pin external examples. Source corpora, caches, and generated output are excluded from this repository.

## Optional full-source audit

The [audit script](../scripts/audit_sources.py) reads plugin-local checkouts and requires clean Git working trees. Run one of the following commands from the plugin root.

```sh
.venv/bin/python scripts/audit_sources.py --output artifacts/corpus-audit.json
```

```powershell
.\.venv\Scripts\python.exe scripts/audit_sources.py --output artifacts/corpus-audit.json
```

To validate response schemas, run the same command with the engine interpreter and append `--engine-schema`. The audit runs offline after cache preparation. Review extraction failures, missing signatures and parser warnings. Compare counts only when the source revisions and Gist cache match.
