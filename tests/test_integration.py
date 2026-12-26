"""Percorre as APIs públicas do leitor até o CSV baixável com dados fictícios."""

import csv
from io import StringIO

import pandas as pd
import pytest
from openpyxl import Workbook

from src.config import validate_data
from src.export import export_csv
from src.metrics import calculate_metrics
from src.reader import read_file, sheet_names
from src.rules import ColumnRule


@pytest.mark.parametrize("source", ["csv", "bom", "xlsx"])
def test_requirements_from_file_to_report(tmp_path, source):
    rows = [
        ["codigo", "nome", "quantidade", "preco"],
        ["A001", "Produto A", 10, "5.50"],
        ["A002", "", 0, "12.00"],
        ["A003", "Produto C", -3, "texto"],
        ["A001", "Produto A", 10, "5.50"],
    ]
    if source == "xlsx":
        path = tmp_path / "produtos.xlsx"
        book = Workbook()
        book.active.title = "Capa"
        sheet = book.create_sheet("Produtos")
        for row in rows:
            sheet.append(row)
        book.save(path)
        assert sheet_names(path) == ["Capa", "Produtos"]
        options = {"sheet": "Produtos"}
    else:
        path = tmp_path / "produtos.csv"
        options = {"delimiter": ";" if source == "bom" else ","}
        encoding = "utf-8-sig" if source == "bom" else "utf-8"
        with path.open("w", encoding=encoding, newline="") as stream:
            csv.writer(stream, **options).writerows(rows)

    original = path.read_bytes()
    data = read_file(path, **options)
    before = data.copy(deep=True)
    errors = validate_data(data, {
        "nome": ColumnRule(required=True),
        "quantidade": ColumnRule(kind="integer", minimum=0),
        "preco": ColumnRule(kind="decimal", minimum=0),
    })
    metrics = calculate_metrics(len(data), errors)
    assert metrics.total_records == metrics.affected_records == 4
    assert metrics.total_occurrences == 5
    assert metrics.clean_records == metrics.quality_percent == 0
    assert metrics.occurrences_by_rule == {"duplicate": 2, "required": 1, "range": 1, "type": 1}

    report = export_csv(errors).decode("utf-8-sig")
    records = list(csv.DictReader(StringIO(report)))
    assert [(r["Registro"], r["Coluna"], r["Regra"]) for r in records] == [
        ("1", "Registro completo", "Duplicidade"),
        ("2", "nome", "Campo obrigatório"),
        ("3", "quantidade", "Fora da faixa"),
        ("3", "preco", "Tipo inválido"),
        ("4", "Registro completo", "Duplicidade"),
    ]
    assert all(r["Descrição"] for r in records)
    assert "Produto A" not in report and "A003" not in report
    pd.testing.assert_frame_equal(data, before, check_exact=True)
    assert path.read_bytes() == original


@pytest.mark.parametrize("prefix", ["  \t=1", "\x01 +2", " \r\n-3", "\u200b\t@A1"])
def test_formula_in_csv_header_is_neutralized(tmp_path, prefix):
    path = tmp_path / "dados.csv"
    with path.open("w", encoding="utf-8", newline="") as stream:
        csv.writer(stream).writerows([["id", prefix], ["001", ""]])
    data = read_file(path)
    errors = validate_data(data, {prefix: ColumnRule(required=True)})
    report = StringIO(export_csv(errors).decode("utf-8-sig"), newline="")
    (row,) = csv.DictReader(report)
    assert row["Coluna"] == "'" + prefix
    assert data.columns[1] == prefix


@pytest.mark.parametrize(
    "rows, expected",
    [
        ([], None),
        ([["001", "2024-02-29", "0,00"], ["002", "2025-01-01", "1,25"]], 100),
    ],
)
def test_empty_or_clean_table(tmp_path, rows, expected):
    path = tmp_path / "dados.csv"
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        csv.writer(stream, delimiter=";").writerows([["id", "data", "valor"], *rows])
    data = read_file(path, delimiter=";")
    rules = {
        "id": ColumnRule(kind="text"),
        "data": ColumnRule(kind="date"),
        "valor": ColumnRule(kind="decimal", required=True, minimum=0, maximum=1.25),
    }
    errors = validate_data(data, rules, decimal_separator=",")
    assert not errors
    assert calculate_metrics(len(data), errors).quality_percent == expected
    assert export_csv(errors).decode("utf-8-sig").splitlines() == [
        '"Registro","Coluna","Regra","Descrição"'
    ]
