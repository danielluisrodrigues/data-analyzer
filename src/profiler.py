"""
profiler.py -- Analise de qualidade por coluna.

Gera perfil detalhado com estatisticas, deteccao de padroes e outliers.
"""

import re
import numpy as np
import pandas as pd


PADROES = {
    "email": re.compile(r"^[\w.+-]+@[\w-]+\.[\w.-]+$", re.IGNORECASE),
    "cpf": re.compile(r"^\d{3}\.?\d{3}\.?\d{3}-?\d{2}$"),
    "telefone": re.compile(
        r"^(\+?\d{1,3}\s?)?\(?\d{2,3}\)?\s?\d{4,5}-?\d{4}$"
    ),
    "data": re.compile(
        r"^(\d{2}[/\-]\d{2}[/\-]\d{4}|\d{4}[/\-]\d{2}[/\-]\d{2})$"
    ),
}


def _detectar_padroes(serie: pd.Series) -> dict[str, float]:
    """Retorna {padrao: porcentagem} para valores que casam com regex conhecidos."""
    validos = serie.dropna().astype(str)
    if len(validos) == 0:
        return {}

    resultado = {}
    for nome, regex in PADROES.items():
        matches = validos.apply(lambda v: bool(regex.match(str(v).strip())))
        pct = matches.mean() * 100
        if pct > 0:
            resultado[nome] = round(pct, 2)
    return resultado


def _detectar_outliers_iqr(serie: pd.Series) -> dict:
    """Detecta outliers pelo metodo IQR."""
    limpa = serie.dropna()
    if len(limpa) == 0:
        return {"limite_inferior": None, "limite_superior": None,
                "quantidade": 0, "porcentagem": 0.0}

    q1 = limpa.quantile(0.25)
    q3 = limpa.quantile(0.75)
    iqr = q3 - q1
    limite_inf = q1 - 1.5 * iqr
    limite_sup = q3 + 1.5 * iqr

    outliers = limpa[(limpa < limite_inf) | (limpa > limite_sup)]

    return {
        "limite_inferior": round(float(limite_inf), 4),
        "limite_superior": round(float(limite_sup), 4),
        "quantidade": int(len(outliers)),
        "porcentagem": round(len(outliers) / len(limpa) * 100, 2)
        if len(limpa) > 0
        else 0.0,
    }


def _inferir_tipo(serie: pd.Series) -> str:
    """Infere o tipo semantico: numerica, data, texto, booleana ou categorica."""
    if pd.api.types.is_bool_dtype(serie):
        return "booleana"
    if pd.api.types.is_numeric_dtype(serie):
        return "numérica"
    if pd.api.types.is_datetime64_any_dtype(serie):
        return "data"

    try:
        convertida = pd.to_datetime(serie.dropna(), infer_datetime_format=True)
        if len(convertida) > 0:
            return "data"
    except (ValueError, TypeError):
        pass

    nunique = serie.nunique()
    total = len(serie.dropna())
    if total > 0 and nunique / total < 0.05 and nunique <= 50:
        return "categórica"

    return "texto"


def perfilar_coluna(serie: pd.Series) -> dict:
    """Gera o perfil completo de uma coluna."""
    total = len(serie)
    nulos = int(serie.isna().sum())
    pct_nulos = round(nulos / total * 100, 2) if total > 0 else 0.0

    duplicatas = int(serie.duplicated().sum())
    pct_duplicatas = round(duplicatas / total * 100, 2) if total > 0 else 0.0

    cardinalidade = int(serie.nunique())
    tipo = _inferir_tipo(serie)

    perfil = {
        "nome": serie.name,
        "tipo": tipo,
        "total": total,
        "nulos": nulos,
        "pct_nulos": pct_nulos,
        "duplicatas": duplicatas,
        "pct_duplicatas": pct_duplicatas,
        "cardinalidade": cardinalidade,
    }

    if tipo == "numérica":
        limpa = serie.dropna()
        perfil["min"] = round(float(limpa.min()), 4) if len(limpa) > 0 else None
        perfil["max"] = round(float(limpa.max()), 4) if len(limpa) > 0 else None
        perfil["media"] = round(float(limpa.mean()), 4) if len(limpa) > 0 else None
        perfil["mediana"] = round(float(limpa.median()), 4) if len(limpa) > 0 else None
        perfil["desvio_padrao"] = (
            round(float(limpa.std()), 4) if len(limpa) > 1 else 0.0
        )
        perfil["outliers"] = _detectar_outliers_iqr(limpa)

    elif tipo in ("texto", "categórica"):
        validos = serie.dropna().astype(str)
        perfil["tamanho_medio"] = (
            round(validos.str.len().mean(), 2) if len(validos) > 0 else 0.0
        )
        perfil["padroes"] = _detectar_padroes(serie)
        perfil["top_5_valores"] = (
            validos.value_counts().head(5).to_dict() if len(validos) > 0 else {}
        )

    elif tipo == "data":
        try:
            datas = pd.to_datetime(serie.dropna(), infer_datetime_format=True)
            perfil["data_min"] = str(datas.min().date()) if len(datas) > 0 else None
            perfil["data_max"] = str(datas.max().date()) if len(datas) > 0 else None
            if len(datas) > 1:
                diff = datas.sort_values().diff().dropna()
                perfil["frequencia_mediana_dias"] = round(diff.dt.days.median(), 1)
                perfil["gaps_grandes"] = int((diff.dt.days > diff.dt.days.median() * 3).sum())
            else:
                perfil["frequencia_mediana_dias"] = None
                perfil["gaps_grandes"] = 0
        except Exception:
            perfil["data_min"] = None
            perfil["data_max"] = None
            perfil["frequencia_mediana_dias"] = None
            perfil["gaps_grandes"] = 0

    return perfil


def perfilar_dataframe(df: pd.DataFrame) -> list[dict]:
    """Gera o perfil de todas as colunas de um DataFrame."""
    return [perfilar_coluna(df[col]) for col in df.columns]
