"""
scorer.py -- Sistema de pontuacao de qualidade de dados.

Score de 0 a 100 por coluna, composto por completude (40pts),
unicidade (30pts) e consistencia (30pts).
"""

import re
import pandas as pd

from src.profiler import PADROES


def _score_completude(perfil: dict) -> float:
    """Sub-score de completude (max 40 pontos)."""
    pct_preenchido = 100.0 - perfil["pct_nulos"]
    return round((pct_preenchido / 100.0) * 40, 2)


def _score_unicidade(perfil: dict) -> float:
    """Sub-score de unicidade (max 30 pontos)."""
    total = perfil["total"]
    nulos = perfil["nulos"]
    nao_nulos = total - nulos

    if nao_nulos == 0:
        return 0.0

    cardinalidade = perfil["cardinalidade"]
    pct_unico = min(cardinalidade / nao_nulos, 1.0)

    return round(pct_unico * 30, 2)


def _score_consistencia(perfil: dict, serie: pd.Series | None = None) -> float:
    """Sub-score de consistencia (max 30 pontos)."""
    tipo = perfil["tipo"]

    if tipo == "numérica":
        outliers = perfil.get("outliers", {})
        pct_outliers = outliers.get("porcentagem", 0.0)
        consistencia = max(0, 100 - pct_outliers * 5)
        return round((consistencia / 100.0) * 30, 2)

    elif tipo in ("texto", "categórica"):
        padroes = perfil.get("padroes", {})
        if not padroes:
            if serie is not None:
                validos = serie.dropna().astype(str)
                if len(validos) > 1:
                    cv = validos.str.len().std() / max(validos.str.len().mean(), 1)
                    consistencia = max(0, 100 - cv * 50)
                    return round((consistencia / 100.0) * 30, 2)
            return 22.5

        melhor_padrao = max(padroes.values())
        return round((melhor_padrao / 100.0) * 30, 2)

    elif tipo == "data":
        gaps = perfil.get("gaps_grandes", 0)
        total = perfil.get("total", 1)
        pct_gaps = (gaps / max(total, 1)) * 100
        consistencia = max(0, 100 - pct_gaps * 10)
        return round((consistencia / 100.0) * 30, 2)

    elif tipo == "booleana":
        return 30.0

    return 15.0


def calcular_score_coluna(
    perfil: dict, serie: pd.Series | None = None
) -> dict:
    """Calcula o score total de uma coluna (0 a 100)."""
    completude = _score_completude(perfil)
    unicidade = _score_unicidade(perfil)
    consistencia = _score_consistencia(perfil, serie)

    total = round(completude + unicidade + consistencia, 2)

    return {
        "coluna": perfil["nome"],
        "completude": completude,
        "unicidade": unicidade,
        "consistencia": consistencia,
        "score": total,
        "classificacao": classificar_score(total),
    }


def classificar_score(score: float) -> str:
    """Classifica o score: Excelente, Bom, Atencao ou Critico."""
    if score >= 90:
        return "Excelente"
    elif score >= 70:
        return "Bom"
    elif score >= 50:
        return "Atenção"
    else:
        return "Crítico"


def calcular_score_geral(
    scores_colunas: list[dict], perfis: list[dict]
) -> dict:
    """Media ponderada dos scores, peso proporcional a valores validos."""
    if not scores_colunas:
        return {
            "score": 0.0,
            "classificacao": "Crítico",
            "total_colunas": 0,
        }

    soma_ponderada = 0.0
    peso_total = 0

    for sc, pf in zip(scores_colunas, perfis):
        peso = pf["total"] - pf["nulos"]
        soma_ponderada += sc["score"] * peso
        peso_total += peso

    score_geral = round(soma_ponderada / max(peso_total, 1), 2)

    return {
        "score": score_geral,
        "classificacao": classificar_score(score_geral),
        "total_colunas": len(scores_colunas),
    }
