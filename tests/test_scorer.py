"""
Testes para o modulo scorer.
"""

import sys
import os
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.scorer import (
    calcular_score_coluna,
    calcular_score_geral,
    classificar_score,
    _score_completude,
    _score_unicidade,
    _score_consistencia,
)


class TestClassificarScore:

    def test_excelente(self):
        assert classificar_score(95) == "Excelente"
        assert classificar_score(90) == "Excelente"
        assert classificar_score(100) == "Excelente"

    def test_bom(self):
        assert classificar_score(89) == "Bom"
        assert classificar_score(70) == "Bom"

    def test_atencao(self):
        assert classificar_score(69) == "Atenção"
        assert classificar_score(50) == "Atenção"

    def test_critico(self):
        assert classificar_score(49) == "Crítico"
        assert classificar_score(0) == "Crítico"


class TestScoreCompletude:

    def test_coluna_completa(self):
        perfil = {"pct_nulos": 0.0}
        assert _score_completude(perfil) == 40.0

    def test_coluna_toda_nula(self):
        perfil = {"pct_nulos": 100.0}
        assert _score_completude(perfil) == 0.0

    def test_metade_nula(self):
        perfil = {"pct_nulos": 50.0}
        assert _score_completude(perfil) == 20.0


class TestScoreUnicidade:

    def test_todos_unicos(self):
        perfil = {"total": 100, "nulos": 0, "cardinalidade": 100}
        assert _score_unicidade(perfil) == 30.0

    def test_todos_iguais(self):
        perfil = {"total": 100, "nulos": 0, "cardinalidade": 1}
        score = _score_unicidade(perfil)
        assert score < 1.0

    def test_nenhum_valor_valido(self):
        perfil = {"total": 100, "nulos": 100, "cardinalidade": 0}
        assert _score_unicidade(perfil) == 0.0


class TestScoreColuna:

    def test_coluna_perfeita(self):
        perfil = {
            "nome": "perfeita",
            "tipo": "numérica",
            "total": 100,
            "nulos": 0,
            "pct_nulos": 0.0,
            "duplicatas": 0,
            "pct_duplicatas": 0.0,
            "cardinalidade": 100,
            "min": 1,
            "max": 100,
            "media": 50.5,
            "mediana": 50.5,
            "desvio_padrao": 29.01,
            "outliers": {"porcentagem": 0.0, "quantidade": 0},
        }
        resultado = calcular_score_coluna(perfil)
        assert resultado["score"] == 100.0
        assert resultado["classificacao"] == "Excelente"

    def test_coluna_100_nula(self):
        perfil = {
            "nome": "nula_total",
            "tipo": "texto",
            "total": 100,
            "nulos": 100,
            "pct_nulos": 100.0,
            "duplicatas": 0,
            "pct_duplicatas": 0.0,
            "cardinalidade": 0,
        }
        resultado = calcular_score_coluna(perfil)
        assert resultado["score"] < 30
        assert resultado["classificacao"] == "Crítico"

    def test_coluna_intermediaria(self):
        perfil = {
            "nome": "media",
            "tipo": "numérica",
            "total": 100,
            "nulos": 20,
            "pct_nulos": 20.0,
            "duplicatas": 10,
            "pct_duplicatas": 10.0,
            "cardinalidade": 50,
            "min": 1,
            "max": 100,
            "media": 50.0,
            "mediana": 50.0,
            "desvio_padrao": 25.0,
            "outliers": {"porcentagem": 5.0, "quantidade": 4},
        }
        resultado = calcular_score_coluna(perfil)
        assert 40 <= resultado["score"] <= 85


class TestScoreGeral:

    def test_score_geral_medio(self):
        scores_colunas = [
            {"coluna": "a", "score": 80},
            {"coluna": "b", "score": 60},
        ]
        perfis = [
            {"nome": "a", "total": 100, "nulos": 0},
            {"nome": "b", "total": 100, "nulos": 0},
        ]
        resultado = calcular_score_geral(scores_colunas, perfis)
        assert resultado["score"] == 70.0
        assert resultado["classificacao"] == "Bom"

    def test_score_geral_vazio(self):
        resultado = calcular_score_geral([], [])
        assert resultado["score"] == 0.0
        assert resultado["classificacao"] == "Crítico"

    def test_ponderacao_por_valores_validos(self):
        scores_colunas = [
            {"coluna": "a", "score": 90},
            {"coluna": "b", "score": 10},
        ]
        perfis = [
            {"nome": "a", "total": 1000, "nulos": 0},
            {"nome": "b", "total": 100, "nulos": 90},
        ]
        resultado = calcular_score_geral(scores_colunas, perfis)
        assert resultado["score"] > 80
