"""Relatório de ocorrências sem acesso aos valores da tabela original."""

import csv
from collections.abc import Iterable
from io import StringIO
from unicodedata import category, normalize

from .rules import Occurrence

RULE_LABELS = {
    "duplicate": "Duplicidade",
    "required": "Campo obrigatório",
    "type": "Tipo inválido",
    "range": "Fora da faixa",
}


def report_rows(occurrences: Iterable[Occurrence]) -> list[dict]:
    """Usa os mesmos rótulos no relatório e na tabela da interface."""
    return [
        {
            "Registro": item.record,
            "Coluna": item.column if item.column is not None else "Registro completo",
            "Regra": RULE_LABELS.get(item.rule, item.rule),
            "Descrição": item.description,
        }
        for item in occurrences
    ]


def _safe_text(value: str) -> str:
    # Aspas CSV sozinhas não evitam a interpretação de fórmulas no Excel.
    prefix = normalize("NFKC", value)
    for char in prefix:
        if not char.isspace() and category(char) not in ("Cc", "Cf"):
            break
    else:
        char = ""
    if char in ("=", "+", "-", "@") or value.startswith(("\t", "\r", "\n")):
        return "'" + value
    return value


def export_csv(occurrences: Iterable[Occurrence]) -> bytes:
    """Gera CSV UTF-8 com BOM, inclusive quando só há cabeçalho."""
    output = StringIO(newline="")
    writer = csv.writer(output, quoting=csv.QUOTE_ALL)
    writer.writerow(["Registro", "Coluna", "Regra", "Descrição"])
    for row in report_rows(occurrences):
        writer.writerow(_safe_text(str(value)) for value in row.values())
    return output.getvalue().encode("utf-8-sig")
