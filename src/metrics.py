"""Indicadores de qualidade dos registros."""

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from decimal import Decimal

from .rules import Occurrence


@dataclass(frozen=True)
class QualityMetrics:
    """Qualidade em percentual, ou None para uma tabela sem registros."""

    total_records: int
    total_occurrences: int
    affected_records: int
    clean_records: int
    occurrences_by_rule: dict[str, int]
    quality_percent: Decimal | None


def calculate_metrics(
    total_records: int, occurrences: Iterable[Occurrence]
) -> QualityMetrics:
    """Conta cada ocorrência e cada registro afetado uma única vez."""
    if type(total_records) is not int or total_records < 0:
        raise ValueError("O total de registros deve ser um inteiro não negativo.")

    affected = set()
    counts = Counter()
    for item in occurrences:
        if type(item.record) is not int or not 1 <= item.record <= total_records:
            raise ValueError("A ocorrência indica um registro fora da tabela.")
        affected.add(item.record)
        counts[item.rule] += 1

    clean = total_records - len(affected)
    return QualityMetrics(
        total_records=total_records,
        total_occurrences=counts.total(),
        affected_records=len(affected),
        clean_records=clean,
        occurrences_by_rule=dict(counts),
        quality_percent=Decimal(clean * 100) / total_records if total_records else None,
    )
