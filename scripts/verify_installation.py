"""Verify the installed package and console script using a real API fixture.

Run after `python -m pip install .` with the same environment's Python.
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
source = manifest["sources"]["apiref"]
relative = source["prefix"] + "/aspose.cells/workbook/operator_bool/_index.md"
request = dict(
    contract=manifest["contract"], plugin_id=manifest["plugin_id"],
    product_id=manifest["product_id"], language="cpp", operation="extract",
    source_kind="apiref", repo_id=source["repo_id"], product_family="aspose",
    source_path=source["path"] + "/" + relative, relative_repo_path=relative,
    source_prefix=source["prefix"], layout_detection=source["layout"],
    canonical_base_url=source["canonical_base_url"], source_revision="installation-fixture",
    raw_markdown=(ROOT / "tests/fixtures/operator-bool.md").read_text(encoding="utf-8"),
)
console = Path(sys.executable).parent / (
    "adcs-cells-cpp-extract.exe" if sys.platform == "win32" else "adcs-cells-cpp-extract"
)
for command in ([sys.executable, "-I", "-m", "adcs_cells_cpp.worker"], [str(console)]):
    result = subprocess.run(command, input=json.dumps(request), text=True,
                            encoding="utf-8", capture_output=True, check=True)
    payload = json.loads(result.stdout)
    assert payload["plugin_id"] == manifest["plugin_id"]
    assert payload["result"]["symbols"][0]["member_fqn"] == "Aspose.Cells.Workbook.operator bool"
    assert payload["result"]["symbols"][0]["signature"]
print("Installed Cells C++ module and console entry point verified")
