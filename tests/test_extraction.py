"""Offline C++ regressions; runnable without the engine or source checkouts."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from adcs_cells_cpp import gist_examples, worker

MANIFEST = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
FIXTURES = json.loads((ROOT / "tests/fixtures/manifest.json").read_text(encoding="utf-8"))


def request(name="workbook", *, raw=None, kind="apiref", tail=None):
    source = MANIFEST["sources"][kind]
    relative = source["prefix"] + "/" + (tail or FIXTURES[name]) + "/_index.md"
    return dict(contract=MANIFEST["contract"], plugin_id=MANIFEST["plugin_id"],
                product_id="aspose.cells", language="cpp", operation="extract", source_kind=kind,
                repo_id=source["repo_id"], product_family="aspose",
                source_path=source["path"] + "/" + relative, relative_repo_path=relative,
                source_prefix=source["prefix"], layout_detection=source["layout"],
                canonical_base_url=source["canonical_base_url"], source_revision="fixture-sha",
                raw_markdown=raw if raw is not None else
                (ROOT / "tests/fixtures" / (name + ".md")).read_text(encoding="utf-8"))


class CppExtractionTests(unittest.TestCase):
    def test_escaped_cpp_style_type_does_not_hide_following_content(self):
        output = worker.handle(request("import-table-options", tail="aspose.cells/importtableoptions"))
        self.assertIn("SetStyles", output["page"]["body_plain"])
        self.assertIn("SetTotalRows", output["page"]["body_plain"])
        self.assertIn("See Also", output["page"]["body_plain"])
        self.assertNotIn("HTML_EMBED_DETECTED", [w["code"] for w in output["page"]["parse_warnings"]])
        raw = '# Guide\n<style>\nbody {color: red}\n</style>\nVisible content.'
        output = worker.handle(request(kind="docs", tail="guide", raw=raw))
        self.assertNotIn("color: red", output["page"]["body_plain"])
        self.assertIn("Visible content", output["page"]["body_plain"])

    def test_cells_operator_and_destructor_declarations(self):
        cases = [
            ("operator-assign", "aspose.cells/workbook/operator_asm", "Aspose.Cells.Workbook.operator="),
            ("operator-bool", "aspose.cells/workbook/operator_bool", "Aspose.Cells.Workbook.operator bool"),
            ("operator-index", "aspose.cells/vector/operator[]", "Aspose.Cells.Vector.operator[]"),
            ("destructor", "aspose.cells/workbook/~workbook", "Aspose.Cells.Workbook.~Workbook"),
            ("operator-conversion", "aspose.cells/object/operator_system_sro_objptr", "Aspose.Cells.Object.operator System::ObjPtr"),
            ("typedef-array", "aspose.cells/uuid", "Aspose.Cells.UUID"),
        ]
        for fixture, path, expected in cases:
            with self.subTest(fixture=fixture):
                result = worker.handle(request(fixture, tail=path))
                self.assertEqual(result["symbols"][0]["member_fqn"], expected)
                self.assertTrue(result["symbols"][0]["signature"])

    def test_foreign_aliases_are_filtered_in_docs_and_api(self):
        for kind in ("docs", "apiref"):
            for language in ("py", "python", "js", "javascript", "ts", "typescript", "cs", "C#", "java", "visual-basic"):
                with self.subTest(kind=kind, language=language):
                    raw = ('---\ntitle: Aspose::Cells::Workbook::Save method\n---\n'
                           f'## Examples\n```{language}\nFOREIGN_EXAMPLE\n```\n'
                           '## Workbook::Save method\nSaves the workbook.\n'
                           '```cpp\nvoid Aspose::Cells::Workbook::Save(const U16String &fileName)\n```\n'
                           '| Parameter | Type | Description |\n| --- | --- | --- |\n'
                           '| fileName | const U16String & | Output file. |\n')
                    output = worker.handle(request(raw=raw, kind=kind, tail="aspose.cells/workbook/save"))
                    self.assertNotIn("FOREIGN_EXAMPLE", output["page"]["body_plain"])
                    self.assertEqual([b["language"] for b in output["page"]["code_blocks"]], ["cpp"])
                    if kind == "apiref":
                        symbol = output["symbols"][0]
                        self.assertTrue(symbol["signature"].startswith("void Aspose::Cells::Workbook::Save"))
                        self.assertEqual(symbol["payload"]["parameter_details"][0]["name"], "fileName")

    def test_gist_without_shortcodes_is_successful_offline(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "guide.md").write_text("# Guide\n```cpp\nWorkbook book;\n```", encoding="utf-8")
            with patch.object(gist_examples.subprocess, "run", side_effect=AssertionError("network")):
                result = gist_examples.prepare(root, root / "cache.json")
            self.assertEqual(result["references"], 0)
            self.assertEqual(result["downloaded"], 0)

    def test_default_source_prefix_is_cells_cpp(self):
        req = request()
        del req["source_prefix"]
        self.assertEqual(worker.handle(req)["normalized_document"]["document"]["canonical_url"],
                         "https://reference.aspose.com/cells/cpp/aspose.cells/workbook/")

    def test_cells_declarations(self):
        expected = {
            "workbook": "Aspose.Cells.Workbook",
            "workbook-workbook": "Aspose.Cells.Workbook.Workbook",
            "workbook-save": "Aspose.Cells.Workbook.Save",
            "workbook-calculateformula": "Aspose.Cells.Workbook.CalculateFormula",
            "cell-putvalue": "Aspose.Cells.Cell.PutValue",
            "cell-setformula": "Aspose.Cells.Cell.SetFormula",
            "worksheet": "Aspose.Cells.Worksheet",
            "saveformat": "Aspose.Cells.SaveFormat",
            "pdfsaveoptions": "Aspose.Cells.PdfSaveOptions",
            "cells-createrange": "Aspose.Cells.Cells.CreateRange",
        }
        for name, fqn in expected.items():
            with self.subTest(name=name):
                result = worker.handle(request(name))
                self.assertEqual(result["normalized_document"]["document"]["symbol_fqn"], fqn)
                self.assertTrue(result["symbols"])
                for symbol in result["symbols"]:
                    self.assertEqual(symbol["member_fqn"], fqn)
                    self.assertTrue(symbol["signature"])
                    self.assertEqual(symbol["language"], "cpp")
                    self.assertIn("/cells/cpp/", symbol["canonical_url"])

    def test_cells_save_overloads(self):
        symbols = worker.handle(request("workbook-save"))["symbols"]
        self.assertGreaterEqual(len(symbols), 6)
        self.assertEqual(len(symbols), len({s["signature"] for s in symbols}))
        self.assertEqual([p["name"] for p in symbols[0]["payload"]["parameter_details"]], ["fileName", "saveFormat"])
        self.assertIn("const U16String &", symbols[0]["signature"])
        self.assertIn("const char16_t *", symbols[1]["signature"])

    def test_missing_declaration_is_not_fabricated_from_example(self):
        text = '---\ntitle: Aspose::Cells::Workbook::Save method\n---\n## Examples\n```cpp\nauto doc = Aspose::Cells::Workbook();\ndoc.Save(u"x.pdf");\n```'
        output = worker.handle(request("workbook-save", raw=text))
        self.assertIsNone(output["symbols"][0]["signature"])
        self.assertEqual(len(output["symbols"][0]["payload"]["examples"]), 1)

    def test_canonical_urls_and_explicit_anchor(self):
        for override, expected in [
            ("/cpp/guide/?v=1#part", "https://docs.aspose.com/cells/cpp/guide/?v=1#part"),
            ("/cells/cpp/guide/", "https://docs.aspose.com/cells/cpp/guide/"),
            ("guide/", "https://docs.aspose.com/cells/cpp/guide/"),
        ]:
            raw = f'---\ntitle: Guide\nurl: {override}\n---\n# Guide {{#part}}\nHello.\n'
            result = worker.handle(request(kind="docs", tail="guide", raw=raw))
            self.assertEqual(result["normalized_document"]["document"]["canonical_url"], expected)
            self.assertEqual(result["chunk_records"][0]["section_anchor"], "#part")

    def test_docs_highlight_and_cpp_literals_survive(self):
        code = 'auto text = u"Caf\u00e9 \\n \\t \\.xlsx";\n#include <Aspose.Cells.Cpp/Workbook.h>'
        raw = '# Guide\n{{< highlight cpp >}}\n' + code + '\n{{< /highlight >}}'
        output = worker.handle(request(kind="docs", tail="guide", raw=raw))
        self.assertEqual(output["page"]["code_blocks"][0]["code"], code)
        self.assertEqual(output["page"]["code_blocks"][0]["language"], "cpp")
        api = worker.handle(request("workbook-save", raw='---\ntitle: Aspose::Cells::Workbook::Save method\n---\n## Examples\n```cpp\n' + code + '\n```'))
        self.assertEqual(api["symbols"][0]["payload"]["examples"][0], code)

    def test_isolated_worker_utf8_and_scope(self):
        req = request(kind="docs", tail="guide", raw='# Unicode\nCaf\u00e9 \u6587\u66f8')
        run = subprocess.run([sys.executable, "-I", "-X", "utf8=0", str(ROOT / "worker.py")],
                             input=json.dumps(req, ensure_ascii=False).encode(), capture_output=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("Caf\u00e9 \u6587\u66f8", run.stdout.decode("utf-8"))
        for key, value in [("language", "net"), ("product_id", "aspose.tex")]:
            with self.assertRaises(ValueError):
                worker.handle({**req, key: value})

    def test_discovery_is_confined_to_cpp(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for platform in ("cpp", "net"):
                (root / platform).mkdir()
                (root / platform / "_index.md").write_text("# Page", encoding="utf-8")
            req = {**request(), "operation": "discover", "repo_root": temp, "source_prefix": "cpp"}
            self.assertEqual(worker.handle(req)["files"], ["cpp/_index.md"])
            with self.assertRaises(ValueError):
                worker.handle({**req, "source_prefix": "../"})

    def test_cached_h_and_cpp_examples_offline_and_corruption(self):
        with tempfile.TemporaryDirectory() as temp:
            cache = Path(temp) / "gist.json"
            code = 'auto doc = Workbook(u"\u6587\u66f8.xlsx");'
            entry = dict(code=code, revision="a" * 40, sha256=hashlib.sha256(code.encode()).hexdigest())
            cache.write_text(json.dumps({"schema": 1, "examples": {"owner/abc/example.h": entry}}, ensure_ascii=False), encoding="utf-8")
            shortcode = '{{< gist "owner" "abc" "example.h" >}}'
            with patch.object(gist_examples.subprocess, "run", side_effect=AssertionError("offline")):
                self.assertIn("```cpp\n" + code, gist_examples.expand(shortcode, cache_path=cache))
            cache.write_text('{"schema": 1, "examples": {}}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Missing Gist"):
                gist_examples.expand(shortcode, cache_path=cache)
            entry["code"] = "corrupt"
            cache.write_text(json.dumps({"schema": 1, "examples": {"owner/abc/example.h": entry}}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "checksum"):
                gist_examples.expand(shortcode, cache_path=cache)

    def test_foreign_language_examples_are_not_served_as_cpp(self):
        raw = '# Guide\n```csharp\nvar doc = new Workbook();\n```\n```cpp\nauto doc = Workbook();\n```'
        result = worker.handle(request(kind="docs", tail="guide", raw=raw))
        self.assertNotIn("var doc", result["page"]["body_plain"])
        self.assertEqual([b["language"] for b in result["page"]["code_blocks"]], ["cpp"])
        self.assertEqual(result["page"]["parse_warnings"][0]["code"], "FOREIGN_LANGUAGE_EXAMPLE_EXCLUDED")

    def test_history_recovery_is_opt_in_and_records_exact_revision(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "page.md").write_text('{{< gist "owner" "abc" "missing.cpp" >}}', encoding="utf-8")
            cache = root / "cache.json"
            previous = '{"schema": 1, "examples": {}}'
            cache.write_text(previous, encoding="utf-8")
            with patch.object(gist_examples.subprocess, "run"), patch.object(
                gist_examples.subprocess, "check_output", side_effect=["a" * 40, "other.cpp\n"]
            ):
                with self.assertRaisesRegex(ValueError, "Missing Gist file"):
                    gist_examples.prepare(root, cache)
            self.assertEqual(cache.read_text(encoding="utf-8"), previous)
            with patch.object(gist_examples.subprocess, "run") as run, patch.object(
                gist_examples.subprocess, "check_output",
                side_effect=["a" * 40, "other.cpp\n", "b" * 40, b"auto x = 1;"],
            ):
                run.return_value.returncode = 0
                result = gist_examples.prepare(root, cache, resolve_history=True)
            entry = gist_examples.read_cache(cache)["examples"]["owner/abc/missing.cpp"]
            self.assertEqual(entry["revision"], "b" * 40)
            self.assertEqual(entry["head_revision_at_preparation"], "a" * 40)
            self.assertTrue(entry["resolved_from_history"])
            self.assertEqual(gist_examples.checked_code(entry), "auto x = 1;")
            self.assertEqual(len(result["historical_resolutions"]), 1)

    def test_prepare_reuses_cache_without_network(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "page.md").write_text('{{< gist "owner" "abc" "a.hpp" >}}', encoding="utf-8")
            cache = root / "cache.json"
            code = 'auto text = u"\u6587\u66f8";'
            entry = dict(code=code, revision="b" * 40, sha256=hashlib.sha256(code.encode()).hexdigest())
            cache.write_text(json.dumps({"schema": 1, "examples": {"owner/abc/a.hpp": entry}}, ensure_ascii=False), encoding="utf-8")
            with patch.object(gist_examples.subprocess, "run", side_effect=AssertionError("network")):
                result = gist_examples.prepare(root, cache)
            self.assertEqual(result["downloaded"], 0)


if __name__ == "__main__":
    unittest.main()
