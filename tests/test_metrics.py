from decimal import Decimal

import pandas as pd
import pytest

from src.config import validate_data
from src.metrics import QualityMetrics, calculate_metrics
from src.rules import ColumnRule, Occurrence


def test_requirements_example():
    data = pd.DataFrame({
        "codigo": ["A001", "A002", "A003", "A001"],
        "nome": ["Produto A", "", "Produto C", "Produto A"],
        "quantidade": ["10", "0", "-3", "10"],
        "preco": ["5.50", "12.00", "texto", "5.50"],
    })
    errors = validate_data(data, {
        "nome": ColumnRule(required=True),
        "quantidade": ColumnRule(kind="integer", minimum=0),
        "preco": ColumnRule(kind="decimal", minimum=0),
    })
    assert calculate_metrics(len(data), errors) == QualityMetrics(
        total_records=4,
        total_occurrences=5,
        affected_records=4,
        clean_records=0,
        occurrences_by_rule={"duplicate": 2, "required": 1, "range": 1, "type": 1},
        quality_percent=Decimal(0),
    )


def test_all_valid():
    data = pd.DataFrame({"data": ["2024-02-29", "2025-01-01"]})
    errors = validate_data(data, {"data": ColumnRule(kind="date", required=True)})
    assert calculate_metrics(len(data), errors) == QualityMetrics(2, 0, 0, 2, {}, 100)


def test_empty_table():
    data = pd.DataFrame(columns=["nome"])
    errors = validate_data(data, {"nome": ColumnRule(required=True)})
    assert calculate_metrics(len(data), errors) == QualityMetrics(0, 0, 0, 0, {}, None)


def test_several_errors_on_one_record():
    data = pd.DataFrame({"a": ["", "A", "B"], "b": [" ", "C", "D"]})
    errors = validate_data(data, {"a": ColumnRule(required=True), "b": ColumnRule(required=True)})
    metrics = calculate_metrics(len(data), iter(errors))
    assert metrics.total_occurrences == 2
    assert metrics.occurrences_by_rule == {"required": 2}
    assert metrics.affected_records == 1
    assert metrics.clean_records == 2
    assert metrics.quality_percent == Decimal(200) / 3


@pytest.mark.parametrize("total", [-1, True, 1.5])
def test_invalid_total(total):
    with pytest.raises(ValueError, match="total de registros"):
        calculate_metrics(total, [])


@pytest.mark.parametrize("total, record", [(0, 1), (2, 0), (2, 3)])
def test_unknown_record(total, record):
    error = Occurrence(record, "nome", "required", "Campo ausente.")
    with pytest.raises(ValueError, match="fora da tabela"):
        calculate_metrics(total, [error])
