"""
loader.py -- Leitura e deteccao automatica de arquivos CSV.
"""

import os
import csv
import chardet
import pandas as pd


def detectar_encoding(caminho_arquivo: str) -> str:
    """Detecta o encoding de um arquivo usando chardet."""
    with open(caminho_arquivo, "rb") as f:
        resultado = chardet.detect(f.read())
    encoding = resultado.get("encoding", "utf-8") or "utf-8"
    encoding = encoding.lower()
    if encoding in ("iso-8859-1", "windows-1252", "latin1"):
        encoding = "latin-1"
    return encoding


def detectar_separador(caminho_arquivo: str, encoding: str) -> str:
    """Detecta o separador do CSV usando csv.Sniffer nas primeiras 20 linhas."""
    with open(caminho_arquivo, "r", encoding=encoding) as f:
        amostra = "".join(f.readline() for _ in range(20))

    try:
        dialeto = csv.Sniffer().sniff(amostra, delimiters=",;\t")
        return dialeto.delimiter
    except csv.Error:
        contadores = {
            ",": amostra.count(","),
            ";": amostra.count(";"),
            "\t": amostra.count("\t"),
        }
        return max(contadores, key=contadores.get)


def carregar_csv(
    caminho_arquivo: str,
    amostra: int | None = None,
) -> tuple[pd.DataFrame, dict]:
    """Carrega um CSV e retorna (DataFrame, metadados)."""
    tamanho = os.path.getsize(caminho_arquivo)
    encoding = detectar_encoding(caminho_arquivo)
    separador = detectar_separador(caminho_arquivo, encoding)

    kwargs = {
        "filepath_or_buffer": caminho_arquivo,
        "sep": separador,
        "encoding": encoding,
    }

    if amostra is not None:
        kwargs["nrows"] = amostra

    df = pd.read_csv(**kwargs)

    metadados = {
        "arquivo": os.path.basename(caminho_arquivo),
        "linhas": len(df),
        "colunas": len(df.columns),
        "tamanho_bytes": tamanho,
        "encoding": encoding,
        "separador": repr(separador),
    }

    return df, metadados
