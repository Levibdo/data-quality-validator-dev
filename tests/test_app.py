import tempfile
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

import pytest
import streamlit as st
from openpyxl import Workbook
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


def upload(content, name="teste.csv"):
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=10).run()
    app.file_uploader[0].set_value((name, content, "application/octet-stream")).run()
    assert not app.exception
    return app


def test_validation_filter_and_invalidation():
    app = upload(b"id,nome\n1,A\n2,\n1,A\n")
    assert not app.metric
    app.multiselect[0].select("nome").run()
    app.button[0].click().run()
    assert not app.exception
    assert [item.value for item in app.metric] == ["3", "3", "3", "0", "0,00%"]
    assert app.get("vega_lite_chart") and app.get("download_button")
    app.multiselect[2].select("Campo obrigatório").run()
    table = app.get("html")[1].proto.body
    assert "Campo obrigatório" in table and "Duplicidade" not in table
    app.multiselect[0].unselect("nome").run()
    assert not app.metric and not app.get("download_button")
    app.button[0].click().run()
    app.file_uploader[0].set_value(("teste.csv", b"id,nome\n3,B", "text/csv")).run()
    assert not app.exception and not app.metric
    app.button[0].click().run()
    assert app.success and app.metric[-1].value == "100,00%"


def test_decimal_and_limits():
    app = upload(b"id;preco\n001;1,25\n002;1,26")
    app.selectbox[0].select("Ponto e vírgula (;)").run()
    app.selectbox[1].select("Vírgula (,)").run()
    app.multiselect[1].select("preco").run()
    app.selectbox[2].select("Decimal").run()
    app.text_input[0].input("1,25").run()
    app.text_input[1].input("1,25").run()
    app.button[0].click().run()
    assert app.metric[-1].value == "50,00%"
    app.text_input[1].input("1,20").run()
    assert not app.metric
    app.button[0].click().run()
    assert "mínimo" in app.error[0].value and not app.metric
    app.text_input[1].input("abc").run()
    assert "Limite inválido" in app.error[0].value


def test_excel_change_sheet():
    app = upload((ROOT / "examples/products.xlsx").read_bytes(), "teste.xlsx")
    app.button[0].click().run()
    assert app.success
    app.selectbox[0].select("Estoque").run()
    assert not app.exception and not app.metric
    assert "quantidade" in app.multiselect[0].options


def test_no_records():
    app = upload(b"id,nome\n")
    assert app.warning
    app.button[0].click().run()
    assert app.metric[-1].value == "Não aplicável" and not app.success


@pytest.mark.parametrize("name, content", [
    ("vazio.csv", b""), ("erro.xlsx", b"abc"), ("erro.csv", b"x,x\n1,2"),
])
def test_read_error_and_cleanup(tmp_path, monkeypatch, name, content):
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    app = upload(content, name)
    assert app.error and not app.metric
    assert not list(tmp_path.iterdir())


def test_preview_escapes_html_and_removes_temporary_file(tmp_path, monkeypatch):
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    app = upload(b"nome\n<img src=x>\n")
    preview = app.get("html")[0].proto.body
    assert "&lt;img" in preview and "<img" not in preview
    assert not list(tmp_path.iterdir())


def test_remove_upload_clears_results():
    app = upload(b"id\n1\n1")
    app.button[0].click().run()
    assert app.metric
    app.file_uploader[0].clear().run()
    assert not app.exception and not app.metric and not app.get("download_button")


def test_excel_preview_distinguishes_empty_cells_from_literal_none():
    book = Workbook()
    book.active.append(["id", "nome"])
    book.active.append(["001", None])
    book.active.append(["002", "None"])
    stream = BytesIO()
    book.save(stream)

    app = upload(stream.getvalue(), "nomes.xlsx")
    preview = app.get("html")[0].proto.body
    assert preview.count("<td>None</td>") == 1
    assert "<td></td>" in preview
    app.multiselect[0].select("nome").run()
    app.button[0].click().run()
    assert app.metric[-1].value == "50,00%"


def test_delimiter_and_decimal_changes_clear_previous_report():
    app = upload(b"\xef\xbb\xbfid;nome\n1;A\n1;A")
    app.selectbox[0].select("Ponto e vírgula (;)").run()
    app.multiselect[0].select("nome").run()
    app.button[0].click().run()
    assert app.get("download_button")
    app.selectbox[1].select("Vírgula (,)").run()
    assert not app.exception and not app.metric and not app.get("download_button")
    app.button[0].click().run()
    assert app.get("download_button")
    app.selectbox[0].select("Vírgula (,)").run()
    assert not app.exception and not app.metric and not app.get("download_button")
    assert not app.multiselect[0].value
    assert app.multiselect[0].options == ["id;nome"]


def test_page_icon_does_not_require_external_fetch():
    # No Streamlit 1.69, o favicon Material é baixado de fonts.gstatic.com.
    with patch.object(st, "set_page_config", wraps=st.set_page_config) as configure:
        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=10).run()
    assert not app.exception
    icon = configure.call_args.kwargs.get("page_icon")
    assert not str(icon).startswith((":material/", "https://", "http://"))


@pytest.mark.parametrize("name, content", [("teste.csv", b""), ("teste.xlsx", b"PK-invalid")])
def test_bad_replacement_removes_report_and_temp_files(tmp_path, monkeypatch, name, content):
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    app = upload(b"id\n1\n1")
    app.button[0].click().run()
    assert app.get("download_button")
    app.file_uploader[0].set_value((name, content, "application/octet-stream")).run()
    assert app.error and not app.exception
    assert not app.metric and not app.get("download_button")
    assert not list(tmp_path.iterdir())
