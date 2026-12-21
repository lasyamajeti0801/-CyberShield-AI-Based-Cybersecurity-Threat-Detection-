"""Tests for CSV formula-injection sanitization."""
from reports.utils import sanitize_csv_cell


def test_sanitize_csv_cell_neutralizes_formula_prefixes():
    assert sanitize_csv_cell("=CMD|'/C calc'!A0") == "'=CMD|'/C calc'!A0"
    assert sanitize_csv_cell("+SUM(A1:A2)") == "'+SUM(A1:A2)"
    assert sanitize_csv_cell("@malicious") == "'@malicious"
    assert sanitize_csv_cell("Normal SOC Title") == "Normal SOC Title"
