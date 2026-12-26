from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

import pandas as pd
import pytest

from src.reader import read_file
from src.rules import ColumnRule, validate


def test_requirements_example():
    data = pd.DataFrame(
        [
            ["A001", "Produto A", "10", "5.50"],
            ["A002", "", "0", "12.00"],
            ["A003", "Produto C", "-3", "texto"],
            ["A001", "Produto A", "10", "5.50"],
        ],
        columns=["codigo", "nome", "quantidade", "preco"],
        index=[9, 9, 0, -1],
        dtype=object,
    )
    original = data.copy(deep=True)
    errors = validate(data, {
        "nome": ColumnRule(required=True),
        "quantidade": ColumnRule(kind="integer", minimum=0),
        "preco": ColumnRule(kind="decimal", minimum=0),
    })
    assert [(e.record, e.column, e.rule) for e in errors] == [
        (1, None, "duplicate"),
        (2, "nome", "required"),
        (3, "quantidade", "range"),
        (3, "preco", "type"),
        (4, None, "duplicate"),
    ]
    assert all(e.description.strip() for e in errors)
    pd.testing.assert_frame_equal(data, original, check_exact=True)


def test_multiple_duplicate_groups_and_unmodified_identifiers():
    data = pd.DataFrame({
        "id": ["01", "01", "01", "1", "01", "01", "01"],
        "value": ["x", None, "x", "x", None, "x", " x"],
    }, dtype=object)
    assert [e.record for e in validate(data, {})] == [1, 2, 3, 5, 6]


def test_empty_table():
    assert validate(pd.DataFrame(columns=["x"]), {"x": ColumnRule(required=True)}) == []


@pytest.mark.parametrize("value", [None, pd.NA, pd.NaT, float("nan"), "", "   ", "\t\n"])
def test_missing_only_reports_required(value):
    data = pd.DataFrame({"x": [value]}, dtype=object)
    for required in (False, True):
        rule = ColumnRule(required=required, kind="decimal", minimum=1)
        errors = validate(data, {"x": rule})
        assert [e.rule for e in errors] == (["required"] if required else [])


@pytest.mark.parametrize("kind, value", [
    ("text", "0007"), ("text", " NA "), ("integer", "+001"),
    ("integer", "-1"), ("integer", 0), ("integer", 2.0),
    ("decimal", "0"), ("decimal", "-0.01"), ("decimal", Decimal("0.12")),
    ("date", "2024-02-29"), ("date", date(2024, 1, 1)),
    ("date", datetime(2025, 1, 2, 12)),
])
def test_valid_types(kind, value):
    data = pd.DataFrame({"x": [value]}, dtype=object)
    assert validate(data, {"x": ColumnRule(required=True, kind=kind)}) == []


@pytest.mark.parametrize("kind, value", [
    ("text", 12), ("integer", "1.0"), ("integer", 1.5), ("integer", True),
    ("decimal", False), ("decimal", "1,25"), ("decimal", "1_000"),
    ("decimal", "1e2"), ("decimal", "NaN"), ("decimal", float("inf")),
    ("date", "2023-02-29"), ("date", "2024-2-01"), ("date", "20240101"),
    ("date", "01/02/2024"), ("date", "2024-01-01T00:00:00"), ("date", 45000),
])
def test_invalid_types(kind, value):
    data = pd.DataFrame({"x": [value]}, dtype=object)
    errors = validate(data, {"x": ColumnRule(kind=kind)})
    assert [e.rule for e in errors] == ["type"]


def test_comma_decimal_and_inclusive_bounds():
    data = pd.DataFrame({"x": ["-0,01", "0", "0,1", "0,10000000000000001",
                              "0.1", 0.05, "1.000,00"]}, dtype=object)
    original = data.copy(deep=True)
    rules = {"x": ColumnRule(kind="decimal", minimum=0, maximum=0.1)}
    errors = validate(data, rules, decimal_separator=",")
    assert [(e.record, e.rule) for e in errors] == [
        (1, "range"), (4, "range"), (5, "type"), (7, "type"),
    ]
    pd.testing.assert_frame_equal(data, original, check_exact=True)


def test_range_without_declared_type():
    data = pd.DataFrame({"x": ["-10", "0", "1", "abc"]})
    errors = validate(data, {"x": ColumnRule(maximum=0)})
    assert [(e.record, e.rule) for e in errors] == [(3, "range"), (4, "type")]


def test_invalid_separator():
    with pytest.raises(ValueError, match="separador"):
        validate(pd.DataFrame(), {}, decimal_separator=":")


def test_excel_dates_and_zero():
    path = Path(__file__).resolve().parents[1] / "examples" / "products.xlsx"
    data = read_file(path, sheet="Estoque")
    errors = validate(data, {
        "codigo": ColumnRule(kind="text"),
        "data": ColumnRule(kind="date"),
        "quantidade": ColumnRule(required=True, kind="integer", minimum=0),
    })
    assert [(e.record, e.column, e.rule) for e in errors] == [
        (2, "quantidade", "required"),
    ]


def test_boolean_values_are_distinct_from_numbers():
    data = pd.DataFrame({"x": [False, 0, True, 1, "0", 0]}, dtype=object)
    assert [e.record for e in validate(data, {})] == [2, 6]


def test_duplicate_and_required_errors_can_coexist():
    data = pd.DataFrame({"x": [float("nan"), float("nan")]})
    errors = validate(data, {"x": ColumnRule(required=True)})
    assert [(e.record, e.rule) for e in errors] == [
        (1, "duplicate"), (1, "required"), (2, "duplicate"), (2, "required"),
    ]
