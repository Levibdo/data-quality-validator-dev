"""Leitura local de arquivos CSV e XLSX sem inferência de tipos no CSV."""

import csv
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook


class FileReadError(ValueError):
    """Falha de leitura que pode ser comunicada ao usuário."""


def _read_csv(path: Path, delimiter: str) -> list[list[str]]:
    if delimiter not in (",", ";"):
        raise FileReadError("Escolha vírgula ou ponto e vírgula como separador.")
    try:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.reader(stream, delimiter=delimiter, strict=True))
    except UnicodeDecodeError as exc:
        raise FileReadError("O CSV deve estar codificado em UTF-8.") from exc
    except csv.Error as exc:
        raise FileReadError("CSV inválido. Confira as aspas e os separadores.") from exc

    if any("\x00" in field for row in rows for field in row):
        raise FileReadError("CSV inválido. O arquivo contém bytes nulos.")
    return rows


def _read_xlsx(path: Path, sheet: str | None) -> list[tuple]:
    # O OpenPyXL pode propagar erros de ZIP, XML ou estruturas internas do XLSX.
    with path.open("rb") as stream:
        try:
            workbook = load_workbook(stream, keep_links=False)
        except Exception as exc:
            raise FileReadError("Arquivo XLSX inválido ou corrompido.") from exc

    try:
        if not workbook.worksheets:
            raise FileReadError("O XLSX não contém planilhas de dados.")
        if sheet is None:
            worksheet = workbook.worksheets[0]
        else:
            if sheet not in [ws.title for ws in workbook.worksheets]:
                raise FileReadError("Planilha não encontrada. Confira o nome informado.")
            worksheet = workbook[sheet]
        return list(worksheet.values)
    finally:
        workbook.close()


def read_file(
    path: str | Path, *, delimiter: str = ",", sheet: str | None = None
) -> pd.DataFrame:
    """Lê o CSV ou a planilha indicada pelo nome (por padrão, a primeira)."""
    path = Path(path)
    extension = path.suffix.lower()
    if extension not in (".csv", ".xlsx"):
        raise FileReadError("Extensão inválida. Selecione um arquivo CSV ou XLSX.")

    try:
        if path.stat().st_size == 0:
            raise FileReadError("Arquivo vazio.")
        if extension == ".csv":
            rows = _read_csv(path, delimiter)
        else:
            rows = _read_xlsx(path, sheet)
    except OSError as exc:
        raise FileReadError("Não foi possível ler o arquivo. Confira o caminho e o acesso.") from exc

    if not rows or not rows[0]:
        raise FileReadError("Arquivo ou planilha vazia, sem cabeçalho.")
    header = rows[0]
    if any(not isinstance(name, str) or not name.strip() for name in header):
        raise FileReadError("Cabeçalho inválido. Cada coluna precisa de um nome textual.")
    if len({name.strip() for name in header}) != len(header):
        raise FileReadError("Cabeçalho inválido. Há nomes de coluna duplicados.")

    for number, row in enumerate(rows[1:], start=1):
        if len(row) != len(header):
            raise FileReadError(f"Registro {number} com quantidade incorreta de campos.")
    return pd.DataFrame(rows[1:], columns=header, dtype=object)


def sheet_names(path: Path) -> list[str]:
    """Lista as planilhas de dados disponíveis para seleção."""
    if path.stat().st_size == 0:
        raise FileReadError("Arquivo vazio.")
    try:
        workbook = load_workbook(path, read_only=True, keep_links=False)
    except Exception as exc:
        raise FileReadError("Arquivo XLSX inválido ou corrompido.") from exc
    try:
        names = [sheet.title for sheet in workbook.worksheets]
        if not names:
            raise FileReadError("O XLSX não contém planilhas de dados.")
        return names
    finally:
        workbook.close()
