"""Interface local para leitura, validação e revisão de planilhas."""

from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
import streamlit as st
from streamlit.runtime.uploaded_file_manager import UploadedFile

from src.config import parse_limit, validate_data
from src.export import RULE_LABELS, export_csv, report_rows
from src.metrics import calculate_metrics
from src.reader import FileReadError, read_file, sheet_names
from src.rules import ColumnRule, Occurrence

KINDS = {"Livre": None, "Texto": "text", "Inteiro": "integer",
         "Decimal": "decimal", "Data": "date"}


def invalidate() -> None:
    st.session_state.pop("results", None)


def reset_source() -> None:
    invalidate()
    for key in list(st.session_state):
        if key.startswith("rule_"):
            del st.session_state[key]


def load_data(upload: UploadedFile) -> pd.DataFrame:
    suffix = Path(upload.name).suffix.lower()
    if suffix not in (".csv", ".xlsx"):
        raise FileReadError("Selecione um arquivo CSV ou XLSX.")
    with TemporaryDirectory() as directory:
        path = Path(directory) / ("dados" + suffix)
        path.write_bytes(upload.getvalue())
        if suffix == ".xlsx":
            sheet = st.selectbox("Planilha", sheet_names(path), placeholder="Selecione",
                                 on_change=reset_source)
            return read_file(path, sheet=sheet)
        delimiter = st.selectbox("Delimitador do CSV", ["Vírgula (,)", "Ponto e vírgula (;)"],
                                 on_change=reset_source)
        return read_file(path, delimiter="," if delimiter.startswith("Vírgula") else ";")


def settings(columns: list[str]) -> tuple[dict[str, ColumnRule], str]:
    st.subheader("Regras de qualidade")
    st.caption("A verificação de registros duplicados é automática ao validar.")
    left, right = st.columns([2, 1])
    required = left.multiselect("Colunas obrigatórias", columns, on_change=invalidate,
                                key="rule_required", placeholder="Selecione as colunas")
    decimal = right.selectbox("Separador decimal", ["Ponto (.)", "Vírgula (,)"],
                              on_change=invalidate)
    separator = "." if decimal == "Ponto (.)" else ","
    selected = st.multiselect("Colunas com tipo ou limites", columns, on_change=invalidate,
                              key="rule_selected", placeholder="Selecione as colunas")
    inputs = {}
    for name in selected:
        with st.container(border=True):
            st.text(name)
            kind, low, high = st.columns(3)
            key = str(columns.index(name))
            choice = kind.selectbox("Tipo esperado", list(KINDS), key="rule_type_" + key,
                                    on_change=invalidate)
            minimum = maximum = ""
            if KINDS[choice] in (None, "decimal", "integer"):
                minimum = low.text_input("Mínimo", key="rule_min_" + key, on_change=invalidate)
                maximum = high.text_input("Máximo", key="rule_max_" + key, on_change=invalidate)
            inputs[name] = (KINDS[choice], minimum, maximum)

    rules = {name: ColumnRule(required=True) for name in required}
    for name, (kind, low, high) in inputs.items():
        try:
            rules[name] = ColumnRule(
                required=name in required,
                kind=kind,
                minimum=parse_limit(low, separator),
                maximum=parse_limit(high, separator),
            )
        except ValueError as exc:
            raise ValueError(f"Coluna {name!r}. {exc}") from exc
    return rules, separator


def show_table(data: pd.DataFrame) -> None:
    # Evita o download nativo de CSV sem proteção e escapa HTML da entrada.
    table = data.to_html(index=False, escape=True, border=0, na_rep="")
    st.html(f'<div class="dq-table" tabindex="0">{table}</div>')


def results(total: int, errors: list[Occurrence]) -> None:
    metrics = calculate_metrics(total, errors)
    quality = metrics.quality_percent
    label = "Não aplicável" if quality is None else f"{quality:.2f}%".replace(".", ",")
    st.divider()
    st.subheader("Resultado da validação")
    values = {"Registros": total, "Ocorrências": metrics.total_occurrences,
              "Afetados": metrics.affected_records, "Válidos": metrics.clean_records,
              "Qualidade": label}
    for cell, (name, value) in zip(st.columns(5), values.items()):
        cell.metric(name, value, border=True)
    if not total:
        return
    if not errors:
        st.success("Nenhuma inconsistência encontrada nas regras selecionadas.")
        return

    counts = {RULE_LABELS[key]: count for key, count in metrics.occurrences_by_rule.items()}
    st.subheader("Ocorrências por regra")
    st.bar_chart(pd.DataFrame({"Regra": list(counts), "Ocorrências": list(counts.values())}),
                 x="Regra", y="Ocorrências", horizontal=True, color="#087F73", height=210)
    left, right = st.columns([2, 1], vertical_alignment="bottom")
    filters = left.multiselect("Filtrar por regra", list(counts), placeholder="Todas as regras")
    right.download_button("Baixar relatório completo", export_csv(errors),
                          "inconsistencias.csv", "text/csv", icon=":material/download:",
                          on_click="ignore", width="stretch")
    rows = report_rows(errors)
    if filters:
        rows = [row for row in rows if row["Regra"] in filters]
    show_table(pd.DataFrame(rows))
    st.caption("O CSV inclui todas as ocorrências, sem os valores originais das células.")


def main() -> None:
    st.set_page_config(page_title="Data Quality Validator", layout="wide")
    st.html("""
        <style>
        /* Tradução dos textos fixos do seletor nativo do Streamlit. */
        [data-testid="stFileUploaderDropzone"] button p {font-size: 0;}
        [data-testid="stFileUploaderDropzone"] button p::after {
            content: "Escolher arquivo"; font-size: 1rem;}
        [data-testid="stFileUploaderDropzoneInstructions"] span {font-size: 0;}
        [data-testid="stFileUploaderDropzoneInstructions"] span::after {
            content: "CSV ou XLSX"; font-size: .875rem;}
        [data-testid="stMetricValue"] {white-space: normal; overflow-wrap: anywhere;}
        .dq-table {overflow: auto; max-height: 24rem; border: 1px solid #d7e3e7;
                   border-radius: .65rem;}
        .dq-table table {width: 100%; font-size: .9rem; white-space: pre;}
        .dq-table th, .dq-table td {padding: .65rem 1rem; text-align: left;
                                    border: 0; border-bottom: 1px solid #e7eff0;}
        .dq-table th {background: #f1f6f7; position: sticky; top: 0;}
        </style>
    """)
    st.badge("Análise local", icon=":material/lock:", color="green")
    st.title("Data Quality Validator")
    st.write("Confira sua planilha, defina as regras e baixe o relatório de inconsistências.")
    with st.container(border=True):
        st.subheader("Arquivo de origem")
        upload = st.file_uploader("Selecione um CSV ou XLSX", type=["csv", "xlsx"],
                                  on_change=reset_source)
        if upload is None:
            st.caption("Use CSV em UTF-8 ou Excel .xlsx. A primeira linha deve conter os nomes das colunas.")
        else:
            try:
                data = load_data(upload)
            except FileReadError as exc:
                invalidate()
                st.error(str(exc).replace("\\", "\\\\").replace("[", r"\["))
                return
            except OSError:
                invalidate()
                st.error("Não foi possível processar o arquivo localmente.")
                return
            with st.expander(f"Prévia · {len(data)} registros · {len(data.columns)} colunas",
                             expanded=True):
                show_table(data.head(10).fillna(""))
                st.caption("Até 10 registros. A validação considera toda a tabela.")
    if upload is None:
        steps = [
            ("01", "Conferir", "Revise as primeiras linhas e escolha o delimitador ou a planilha."),
            ("02", "Validar", "Defina campos obrigatórios, tipos e faixas de valores."),
            ("03", "Revisar", "Filtre as ocorrências e baixe o relatório em CSV."),
        ]
        for cell, (number, title, detail) in zip(st.columns(3), steps):
            with cell.container(border=True):
                st.markdown(f":green[**{number}**]  ·  **{title}**")
                st.caption(detail)
        return
    if data.empty:
        st.warning("A tabela contém apenas o cabeçalho. Não há registros para validar.")
    try:
        rules, separator = settings(list(data.columns))
        if st.button("Validar dados", type="primary", icon=":material/fact_check:"):
            st.session_state.results = validate_data(data, rules, decimal_separator=separator)
    except ValueError as exc:
        invalidate()
        st.error(str(exc).replace("\\", "\\\\").replace("[", r"\["))
        return
    if "results" in st.session_state:
        results(len(data), st.session_state.results)


if __name__ == "__main__":
    main()
