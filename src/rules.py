"""Regras RF02 a RF05 para os registros originais do leitor."""

import re
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Literal

import pandas as pd


@dataclass(frozen=True)
class ColumnRule:
    """Restrições opcionais de uma coluna. Os limites são inclusivos."""

    required: bool = False
    kind: Literal["text", "integer", "decimal", "date"] | None = None
    minimum: int | float | Decimal | None = None
    maximum: int | float | Decimal | None = None


@dataclass(frozen=True)
class Occurrence:
    """Uma coluna nula indica que a ocorrência abrange o registro completo."""

    record: int
    column: str | None
    rule: str
    description: str


def _is_date(value: object) -> bool:
    if isinstance(value, date):
        return True
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def _number(value: object, separator: str, integer: bool) -> Decimal | None:
    """O separador só se aplica a texto. Números do Excel já têm tipo."""
    if isinstance(value, str):
        pattern = r"[+-]?[0-9]+"
        if not integer:
            pattern += rf"(?:{re.escape(separator)}[0-9]+)?"
        if not re.fullmatch(pattern, value):
            return None
        value = value.replace(separator, ".")
    elif isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        return None

    number = Decimal(str(value))
    if not number.is_finite() or (integer and number != number.to_integral_value()):
        return None
    return number


def _check(value: object, rule: ColumnRule, separator: str) -> tuple[str, str] | None:
    if pd.isna(value) or (isinstance(value, str) and not value.strip()):
        return ("required", "Campo obrigatório ausente.") if rule.required else None

    if rule.kind == "text" and not isinstance(value, str):
        return "type", "Esperado um texto."
    if rule.kind == "date" and not _is_date(value):
        return "type", "Esperada uma data do Excel ou uma data válida em AAAA-MM-DD."

    bounded = rule.minimum is not None or rule.maximum is not None
    if rule.kind in ("integer", "decimal") or bounded:
        number = _number(value, separator, rule.kind == "integer")
        if number is None:
            if rule.kind == "integer":
                return "type", "Esperado um número inteiro."
            return "type", f"Esperado um número com separador decimal '{separator}'."
        if rule.minimum is not None and number < Decimal(str(rule.minimum)):
            return "range", f"Valor abaixo do mínimo de {rule.minimum}."
        if rule.maximum is not None and number > Decimal(str(rule.maximum)):
            return "range", f"Valor acima do máximo de {rule.maximum}."
    return None


def _duplicate_records(data: pd.DataFrame) -> set[int]:
    """Compara o registro integral, distinguindo inclusive False de zero."""
    first_seen = {}
    duplicates = set()
    for record, row in enumerate(data.itertuples(index=False, name=None), start=1):
        # Nulos não são iguais a si mesmos em todos os tipos do Pandas.
        key = tuple(None if pd.isna(value) else (type(value), value) for value in row)
        first = first_seen.setdefault(key, record)
        if first != record:
            duplicates.update((first, record))
    return duplicates


def validate(
    data: pd.DataFrame,
    rules: Mapping[str, ColumnRule],
    *,
    decimal_separator: str = ".",
) -> list[Occurrence]:
    """Verifica duplicidades e as colunas indicadas, em ordem de registro.

    Use um mapa vazio para verificar somente duplicidades. Em texto, inteiros
    aceitam sinal e dígitos. Decimais admitem também uma parte fracionária.
    """
    if decimal_separator not in (".", ","):
        raise ValueError("Escolha ponto ou vírgula como separador decimal.")

    columns = [(data.columns.get_loc(name), name, rule) for name, rule in rules.items()]
    duplicates = _duplicate_records(data)
    occurrences = []
    for record, row in enumerate(data.itertuples(index=False, name=None), start=1):
        if record in duplicates:
            occurrences.append(Occurrence(record, None, "duplicate", "Registro duplicado."))
        for position, name, rule in columns:
            error = _check(row[position], rule, decimal_separator)
            if error:
                occurrences.append(Occurrence(record, name, *error))
    return occurrences
