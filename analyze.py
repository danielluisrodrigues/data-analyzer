#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
analyze.py -- Entrypoint CLI do data-quality-analyzer.

Uso:
    python analyze.py --input data.csv --output report.html
    python analyze.py --input data.csv --output report.html --sample 1000
    python analyze.py --input data.csv --output report.html --open
"""

import sys
import os
import io
import webbrowser

import click
from tqdm import tqdm

if sys.stdout.encoding != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.loader import carregar_csv
from src.profiler import perfilar_coluna
from src.scorer import calcular_score_coluna, calcular_score_geral
from src.visualizer import gerar_todos_graficos
from src.reporter import gerar_relatorio


def echo(msg=""):
    try:
        click.echo(msg)
    except UnicodeEncodeError:
        click.echo(msg.encode("ascii", errors="replace").decode("ascii"))


@click.command()
@click.option(
    "--input", "-i",
    "caminho_input",
    required=True,
    type=click.Path(exists=True),
    help="Caminho do arquivo CSV de entrada.",
)
@click.option(
    "--output", "-o",
    "caminho_output",
    default="report.html",
    type=click.Path(),
    help="Caminho do relatorio HTML de saida (padrao: report.html).",
)
@click.option(
    "--sample", "-s",
    "amostra",
    default=None,
    type=int,
    help="Quantidade de linhas para analisar (padrao: arquivo inteiro).",
)
@click.option(
    "--open", "-O",
    "abrir",
    is_flag=True,
    default=False,
    help="Abrir o relatorio no navegador apos gerar.",
)
def main(caminho_input: str, caminho_output: str, amostra: int | None, abrir: bool):
    """
    data-quality-analyzer -- Gera relatorios de qualidade de dados a partir de CSVs.
    """
    echo()
    echo("+======================================================+")
    echo("|       [DQA] data-quality-analyzer                     |")
    echo("+======================================================+")
    echo()

    etapas = tqdm(total=5, desc="Progresso geral", bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt}")

    echo(f"  [LOAD] Carregando: {caminho_input}")
    df, metadados = carregar_csv(caminho_input, amostra=amostra)
    echo(f"     > {metadados['linhas']} linhas x {metadados['colunas']} colunas")
    echo(f"     > Encoding: {metadados['encoding']} | Separador: {metadados['separador']}")
    etapas.update(1)

    echo("\n  [PROFILE] Perfilando colunas...")
    perfis = []
    for col in tqdm(df.columns, desc="  Colunas", leave=False):
        perfis.append(perfilar_coluna(df[col]))
    echo(f"     > {len(perfis)} colunas perfiladas")
    etapas.update(1)

    echo("\n  [SCORE] Calculando scores de qualidade...")
    scores_colunas = []
    for perfil in tqdm(perfis, desc="  Scores", leave=False):
        serie = df[perfil["nome"]] if perfil["nome"] in df.columns else None
        scores_colunas.append(calcular_score_coluna(perfil, serie))
    score_geral = calcular_score_geral(scores_colunas, perfis)

    echo(f"     > Score geral: {score_geral['score']} ({score_geral['classificacao']})")
    echo()
    echo("     +-------------------------+-------+--------------+")
    echo("     | Coluna                  | Score | Status       |")
    echo("     +-------------------------+-------+--------------+")
    for sc in scores_colunas:
        nome = sc["coluna"][:23].ljust(23)
        score_val = str(sc["score"]).rjust(5)
        status = sc["classificacao"].ljust(12)
        echo(f"     | {nome} | {score_val} | {status} |")
    echo("     +-------------------------+-------+--------------+")
    etapas.update(1)

    echo("\n  [CHART] Gerando graficos...")
    graficos = gerar_todos_graficos(df, perfis, scores_colunas)
    n_graficos = 2 + len(graficos.get('histogramas', [])) + len(graficos.get('categoricas', []))
    echo(f"     > {n_graficos} graficos gerados")
    etapas.update(1)

    echo(f"\n  [REPORT] Montando relatorio HTML...")
    html = gerar_relatorio(metadados, perfis, scores_colunas, score_geral, graficos)

    with open(caminho_output, "w", encoding="utf-8") as f:
        f.write(html)

    echo(f"     > Relatorio salvo em: {caminho_output}")
    etapas.update(1)
    etapas.close()

    echo()
    echo("  ================================================")
    echo(f"  [OK] Concluido! Relatorio: {caminho_output}")
    echo("  ================================================")
    echo()

    if abrir:
        caminho_abs = os.path.abspath(caminho_output)
        echo(f"  [BROWSER] Abrindo no navegador: {caminho_abs}")
        webbrowser.open(f"file://{caminho_abs}")


if __name__ == "__main__":
    main()
