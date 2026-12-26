from decimal import Decimal

import pandas as pd
import pytest

from src.config import validate_config, validate_data
from src.rules import ColumnRule


@pytest.mark.parametrize("rule, message", [
    (None, "Configuração inválida"),
    (ColumnRule(required=1), "obrigatoriedade"),
    (ColumnRule(kind="float"), "Tipo inválido"),
    (ColumnRule(kind="text", minimum=0), "não aceita limites"),
    (ColumnRule(kind="date", maximum=1), "não aceita limites"),
    (ColumnRule(minimum=True), "numérico"),
    (ColumnRule(maximum="2"), "numérico"),
    (ColumnRule(minimum=float("nan")), "finito"),
    (ColumnRule(maximum=float("inf")), "finito"),
    (ColumnRule(minimum=Decimal("-Infinity")), "finito"),
    (ColumnRule(maximum=Decimal("NaN")), "finito"),
    (ColumnRule(kind="integer", minimum=0.5), "inteiro"),
    (ColumnRule(kind="integer", maximum=Decimal("1.1")), "inteiro"),
    (ColumnRule(minimum=Decimal("0.10000000000000001"), maximum=0.1), "superar"),
])
def test_invalid_rule(rule, message):
    with pytest.raises(ValueError, match=message) as error:
        validate_data(pd.DataFrame(columns=["preco"]), {"preco": rule})
    assert "preco" in str(error.value)


def test_missing_column():
    with pytest.raises(ValueError, match="Coluna inexistente.*preco"):
        validate_data(pd.DataFrame({"id": ["001"]}), {"preco": ColumnRule()})


@pytest.mark.parametrize("separator", ["", ";", None])
def test_invalid_separator(separator):
    with pytest.raises(ValueError, match="separador decimal"):
        validate_config(pd.DataFrame(), {}, decimal_separator=separator)


def test_decimal_precision_and_original_values():
    data = pd.DataFrame({
        "id": ["001", "002", "003"],
        "preco": ["0,10000000000000001", "0,1", "0,10000000000000002"],
    })
    original = data.copy(deep=True)
    limit = Decimal("0.10000000000000001")
    rules = {
        "id": ColumnRule(kind="text"),
        "preco": ColumnRule(kind="decimal", minimum=limit, maximum=limit),
    }
    errors = validate_data(data, rules, decimal_separator=",")
    assert [(e.record, e.rule) for e in errors] == [(2, "range"), (3, "range")]
    pd.testing.assert_frame_equal(data, original, check_exact=True)


def test_limits_without_explicit_kind():
    data = pd.DataFrame({"valor": ["0", "1"]})
    errors = validate_data(data, {"valor": ColumnRule(maximum=0)})
    assert [(e.record, e.rule) for e in errors] == [(2, "range")]
