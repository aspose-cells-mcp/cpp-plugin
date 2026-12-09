"""Cells/C++ documentation theme policy; owned by this plugin."""

import re
from dataclasses import replace

from adcs_cells_cpp.gist_examples import expand
from adcs_cells_cpp.hugo_parser import HugoMarkdownParser
from adcs_cells_cpp.code_policy import filter_examples


def extract(request):
    text = request["raw_markdown"].removeprefix("\ufeff")
    text = expand(text)
    # Convert paired Hugo highlight shortcodes to fenced examples before parsing.
    # Unknown shortcodes retain the parser's explicit warnings.
    text = re.sub(
        r'{{[<%]\s*highlight\s+["\']?([\w#+-]+)["\']?[^{}]*[>%]}}',
        lambda match: "```" + match[1],
        text,
    )
    text = re.sub(r"{{[<%]\s*/highlight\s*[>%]}}", "```", text)
    text, excluded = filter_examples(text)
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
