import csv
from io import StringIO

import pandas as pd
import pytest

from src.config import validate_data
from src.export import export_csv
from src.rules import ColumnRule, Occurrence


def read_report(errors):
    content = export_csv(errors).decode("utf-8-sig")
    return list(csv.reader(StringIO(content, newline="")))


def test_empty_report():
    assert read_report([]) == [["Registro", "Coluna", "Regra", "Descrição"]]


def test_duplicates_and_private_values():
    data = pd.DataFrame({"id": ["segredo-ficticio"] * 2})
    original = data.copy(deep=True)
    errors = validate_data(data, {"id": ColumnRule(kind="integer")})
    report = read_report(errors)
    assert len(report) == 5
    assert report[1][:3] == ["1", "Registro completo", "Duplicidade"]
    assert report[2][:3] == ["1", "id", "Tipo inválido"]
    assert report[3][0] == "2"
    assert "segredo-ficticio" not in str(report)
    pd.testing.assert_frame_equal(data, original)


@pytest.mark.parametrize("prefix", ["=", "+", "-", "@", "  =", "\t", "\r", "\n", "\ufeff=", "＝"])
def test_formula_protection(prefix):
    value = prefix + "1+2"
    error = Occurrence(1, value, value, value)
    assert read_report([error])[1] == ["1"] + ["'" + value] * 3
    assert error.column == value


def test_quoted_fields():
    error = Occurrence(2, 'a,"b"', "required", "Texto\ncom acento e vírgula, aqui.")
    assert read_report([error])[1] == ["2", error.column, "Campo obrigatório", error.description]
