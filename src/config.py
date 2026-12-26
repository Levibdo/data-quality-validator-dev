"""Validação da configuração antes de aplicar as regras de qualidade."""

import re
from collections.abc import Mapping
from decimal import Decimal

import pandas as pd

from .rules import ColumnRule, Occurrence, validate


def _limit(value: object, label: str, integer: bool) -> Decimal | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise ValueError(f"{label} deve ser numérico.")
    # A mesma representação decimal usada nas comparações de src.rules.
    number = Decimal(str(value))
    if not number.is_finite():
        raise ValueError(f"{label} deve ser finito.")
    if integer and number != number.to_integral_value():
        raise ValueError(f"{label} deve ser inteiro.")
    return number


def validate_config(
    data: pd.DataFrame,
    rules: Mapping[str, ColumnRule],
    *,
    decimal_separator: str = ".",
) -> None:
    """Confere as regras sem alterar os dados. Limites isolados são numéricos."""
    if not isinstance(decimal_separator, str) or decimal_separator not in (".", ","):
        raise ValueError("O separador decimal deve ser ponto ou vírgula.")
    if not isinstance(rules, Mapping):
        raise ValueError("Informe as regras por nome de coluna.")

    for name, rule in rules.items():
        if not isinstance(name, str) or name not in data.columns:
            raise ValueError(f"Coluna inexistente na tabela: {name!r}.")
        if not isinstance(rule, ColumnRule):
            raise ValueError(f"Configuração inválida para a coluna {name!r}.")
        if not isinstance(rule.required, bool):
            raise ValueError(f"A obrigatoriedade da coluna {name!r} deve ser booleana.")
        if rule.kind is not None and (
            not isinstance(rule.kind, str)
            or rule.kind not in ("text", "integer", "decimal", "date")
        ):
            raise ValueError(f"Tipo inválido em {name!r}. Use text, integer, decimal ou date.")
        if rule.minimum is None and rule.maximum is None:
            continue
        if rule.kind in ("text", "date"):
            raise ValueError(f"A coluna {name!r} de texto ou data não aceita limites numéricos.")

        integer = rule.kind == "integer"
        low = _limit(rule.minimum, f"O mínimo de {name!r}", integer)
        high = _limit(rule.maximum, f"O máximo de {name!r}", integer)
        if low is not None and high is not None and low > high:
            raise ValueError(f"O mínimo de {name!r} não pode superar o máximo.")


def validate_data(
    data: pd.DataFrame,
    rules: Mapping[str, ColumnRule],
    *,
    decimal_separator: str = ".",
) -> list[Occurrence]:
    """Aplica as regras somente após conferir toda a configuração."""
    validate_config(data, rules, decimal_separator=decimal_separator)
    return validate(data, rules, decimal_separator=decimal_separator)


def parse_limit(text: str, separator: str) -> Decimal | None:
    """Converte um limite digitado sem arredondar nem inferir o separador."""

    text = text.strip()
    if not text:
        return None
    if separator not in (".", ",") or not re.fullmatch(
        rf"[+-]?[0-9]+(?:{re.escape(separator)}[0-9]+)?", text
    ):
        raise ValueError("Limite inválido. Confira o número e o separador decimal.")
    return Decimal(text.replace(separator, "."))
