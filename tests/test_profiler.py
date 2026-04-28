"""
Testes para o modulo profiler.
"""

import sys
import os
import pandas as pd
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.profiler import perfilar_coluna, perfilar_dataframe, _detectar_outliers_iqr


class TestPerfilarColuna:

    def test_detecta_nulos_corretamente(self):
        serie = pd.Series([1, 2, None, 4, None], name="valores")
        perfil = perfilar_coluna(serie)
        assert perfil["nulos"] == 2
        assert perfil["pct_nulos"] == 40.0

    def test_coluna_sem_nulos(self):
        serie = pd.Series([1, 2, 3, 4, 5], name="completa")
        perfil = perfilar_coluna(serie)
        assert perfil["nulos"] == 0
        assert perfil["pct_nulos"] == 0.0

    def test_coluna_toda_nula(self):
        serie = pd.Series([None, None, None], name="vazia")
        perfil = perfilar_coluna(serie)
        assert perfil["nulos"] == 3
        assert perfil["pct_nulos"] == 100.0

    def test_tipo_numerico(self):
        serie = pd.Series([10, 20, 30, 40, 50], name="numeros")
        perfil = perfilar_coluna(serie)
        assert perfil["tipo"] == "numérica"
        assert perfil["min"] == 10
        assert perfil["max"] == 50

    def test_tipo_texto(self):
        serie = pd.Series(
            ["abc", "def", "ghi", "jkl", "mno", "pqr", "stu", "vwx"],
            name="textos",
        )
        perfil = perfilar_coluna(serie)
        assert perfil["tipo"] == "texto"
        assert "tamanho_medio" in perfil

    def test_estatisticas_numericas(self):
        serie = pd.Series([10, 20, 30, 40, 50], name="stats")
        perfil = perfilar_coluna(serie)
        assert perfil["media"] == 30.0
        assert perfil["mediana"] == 30.0
        assert perfil["desvio_padrao"] > 0

    def test_cardinalidade(self):
        serie = pd.Series(["a", "b", "a", "c", "b", "d"], name="card")
        perfil = perfilar_coluna(serie)
        assert perfil["cardinalidade"] == 4

    def test_duplicatas(self):
        serie = pd.Series(["a", "b", "a", "c", "b"], name="dups")
        perfil = perfilar_coluna(serie)
        assert perfil["duplicatas"] == 2

    def test_detecao_email(self):
        serie = pd.Series(
            ["user@test.com", "admin@empresa.com.br", "invalido", "a@b.co"],
            name="emails",
        )
        perfil = perfilar_coluna(serie)
        assert "padroes" in perfil
        assert "email" in perfil["padroes"]
        assert perfil["padroes"]["email"] == 75.0

    def test_detecao_cpf(self):
        serie = pd.Series(
            ["123.456.789-00", "987.654.321-11", "texto", "000.000.000-00"],
            name="cpfs",
        )
        perfil = perfilar_coluna(serie)
        assert "padroes" in perfil
        assert "cpf" in perfil["padroes"]


class TestOutliersIQR:

    def test_sem_outliers(self):
        serie = pd.Series(range(1, 101))
        resultado = _detectar_outliers_iqr(serie)
        assert resultado["quantidade"] == 0

    def test_com_outliers(self):
        dados = list(range(1, 101)) + [1000, -500]
        serie = pd.Series(dados)
        resultado = _detectar_outliers_iqr(serie)
        assert resultado["quantidade"] >= 2
        assert resultado["porcentagem"] > 0

    def test_serie_vazia(self):
        serie = pd.Series([], dtype=float)
        resultado = _detectar_outliers_iqr(serie)
        assert resultado["quantidade"] == 0


class TestPerfilarDataframe:

    def test_retorna_perfil_para_cada_coluna(self):
        df = pd.DataFrame({
            "a": [1, 2, 3],
            "b": ["x", "y", "z"],
            "c": [1.1, 2.2, None],
        })
        perfis = perfilar_dataframe(df)
        assert len(perfis) == 3
        nomes = [p["nome"] for p in perfis]
        assert "a" in nomes
        assert "b" in nomes
        assert "c" in nomes
