from datetime import datetime
from pathlib import Path

import pytest
from openpyxl import Workbook

from src.reader import FileReadError, read_file

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


@pytest.mark.parametrize("name, delimiter", [
    ("products.csv", ","),
    ("products_bom.csv", ";"),
    ("products.xlsx", ","),
])
def test_products(name, delimiter):
    path = EXAMPLES / name
    original = path.read_bytes()
    data = read_file(path, delimiter=delimiter)
    assert data.columns.tolist() == ["codigo", "nome"]
    assert data.values.tolist() == [["0007", "Café, 500 g"], ["0010", "Chá"]]
    assert path.read_bytes() == original


def test_sheet_by_name():
    data = read_file(EXAMPLES / "products.xlsx", sheet="Estoque")
    assert data.iloc[0].tolist() == ["0007", 0, datetime(2025, 1, 2)]
    assert data.iloc[1]["quantidade"] is None


def test_missing_sheet():
    with pytest.raises(FileReadError, match="Planilha não encontrada"):
        read_file(EXAMPLES / "products.xlsx", sheet="Outra")


def test_csv_literal_values(tmp_path):
    path = tmp_path / "data.CSV"
    path.write_bytes(b'id,note,extra\r\n001,"a\r\nb",NA\r\n002,  ,\r\n')
    assert read_file(str(path)).values.tolist() == [
        ["001", "a\r\nb", "NA"], ["002", "  ", ""],
    ]


def test_header_only(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text("id,name\n")
    data = read_file(path)
    assert data.empty and data.columns.tolist() == ["id", "name"]


@pytest.mark.parametrize("suffix, content, message", [
    ("csv", b"", "vazio"),
    ("xlsx", b"", "vazio"),
    ("csv", b"\xef\xbb\xbf", "sem cabeçalho"),
    ("csv", b"id\n\xff", "UTF-8"),
    ("csv", b"id\n\x00", "bytes nulos"),
    ("csv", b'id\n"abc', "aspas"),
    ("csv", b"id, \n", "nome textual"),
    ("csv", b"id,id\n", "duplicados"),
    ("csv", b"id,name\n1", "Registro 1"),
    ("csv", b'id,name\n1,"a\nb"\n2,x,y', "Registro 2"),
    ("xls", b"old", "Extensão"),
    ("xlsx", b"PK\x03\x04broken", "corrompido"),
])
def test_invalid_files(tmp_path, suffix, content, message):
    path = tmp_path / f"data.{suffix}"
    path.write_bytes(content)
    with pytest.raises(FileReadError, match=message):
        read_file(path)


@pytest.mark.parametrize("header, message", [
    ([], "sem cabeçalho"),
    (["id", None], "nome textual"),
    (["id", " id "], "duplicados"),
])
def test_invalid_sheet(tmp_path, header, message):
    path = tmp_path / "data.xlsx"
    book = Workbook()
    if header:
        book.active.append(header)
        book.active.append(["001", "A"])
    book.save(path)
    with pytest.raises(FileReadError, match=message):
        read_file(path)


def test_missing_file(tmp_path):
    with pytest.raises(FileReadError, match="caminho"):
        read_file(tmp_path / "missing.csv")


def test_invalid_delimiter():
    with pytest.raises(FileReadError, match="separador"):
        read_file(EXAMPLES / "products.csv", delimiter="|")
