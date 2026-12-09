"""Cells/C++ API reference extraction; separate from docs theme policy."""

from dataclasses import replace
from adcs_cells_cpp.hugo_parser import HugoMarkdownParser
from adcs_cells_cpp.code_policy import filter_examples


def extract(request):
    text, excluded = filter_examples(request["raw_markdown"].removeprefix("\ufeff"))
    page = HugoMarkdownParser().parse_document(
        **{
            key: request[key]
            for key in (
                "repo_id",
                "source_path",
                "source_kind",
                "product_id",
                "product_family",
                "relative_repo_path",
                "layout_detection",
            )
        },
        raw_markdown=text,
    )
    return replace(page, parse_warnings=(*page.parse_warnings, *excluded))
