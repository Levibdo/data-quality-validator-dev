from importlib import import_module
from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_modules_import():
    for name in ("reader", "rules", "config", "metrics", "export"):
        import_module(f"src.{name}")


def test_home_page():
    path = Path(__file__).resolve().parents[1] / "app.py"
    app = AppTest.from_file(str(path)).run()

    assert not app.exception
    assert app.title[0].value == "Data Quality Validator"
    assert app.file_uploader[0].label == "Selecione um CSV ou XLSX"
    assert not app.metric
