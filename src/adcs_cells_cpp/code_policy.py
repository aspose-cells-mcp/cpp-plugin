"""Exclude explicitly foreign SDK examples without shifting source line numbers."""

import re

from adcs_cells_cpp.hugo_parser import HugoParseWarning


FOREIGN_LANGUAGES = frozenset({
    "csharp", "cs", "c#", "vb", "vbnet", "visual-basic", "java",
    "python", "py", "javascript", "js", "typescript", "ts",
})


def filter_examples(text):
    warnings = []

    def replace(match):
        language = match[1].casefold()
        if language not in FOREIGN_LANGUAGES:
            return match[0]
        warnings.append(HugoParseWarning(
            code="FOREIGN_LANGUAGE_EXAMPLE_EXCLUDED",
            message=f"Source example labelled {language} omitted from C++ extraction; review upstream.",
            line_hint=text[:match.start()].count("\n") + 1,
        ))
        return f"[Source example labelled {language} omitted from C++ extraction.]" + "\n" * match[0].count("\n")

    # Match complete blocks, including C++ blocks, so text inside a code example
    # is never interpreted as a separate Markdown opening fence.
    filtered = re.sub(r"^```([^\s`]*)[^\n]*\n.*?^```[ \t]*$", replace, text,
                      flags=re.M | re.S)
    return filtered, tuple(warnings)
