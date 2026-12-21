"""CSV sanitization utilities preventing spreadsheet formula injection."""
from typing import Any

FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def sanitize_csv_cell(value: Any) -> str:
    """Prefix potentially executable spreadsheet formula cells with a single quote."""
    text = "" if value is None else str(value)
    if text and text[0] in FORMULA_PREFIXES:
        return "'" + text
    return text
