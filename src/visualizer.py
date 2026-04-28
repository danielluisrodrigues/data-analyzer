"""
visualizer.py -- Geracao de graficos Plotly em HTML inline.
"""

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd


def _plotly_to_html(fig: go.Figure) -> str:
    return fig.to_html(full_html=False, include_plotlyjs="cdn")


def grafico_scores(scores_colunas: list[dict]) -> str:
    """Grafico de barras com o score de cada coluna."""
    nomes = [s["coluna"] for s in scores_colunas]
    valores = [s["score"] for s in scores_colunas]

    cores = []
    for v in valores:
        if v >= 90:
            cores.append("#10b981")
        elif v >= 70:
            cores.append("#3b82f6")
        elif v >= 50:
            cores.append("#f59e0b")
        else:
            cores.append("#ef4444")

    fig = go.Figure(
        data=[
            go.Bar(
                x=nomes,
                y=valores,
                marker_color=cores,
                text=[f"{v:.0f}" for v in valores],
                textposition="outside",
            )
        ]
    )

    fig.update_layout(
        title=dict(text="Score de Qualidade por Coluna", font=dict(size=18)),
        yaxis=dict(title="Score", range=[0, 110]),
        xaxis=dict(title="Coluna", tickangle=-45),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#f1f5f9"),
        margin=dict(b=120),
        height=450,
    )

    return _plotly_to_html(fig)


def heatmap_nulos(perfis: list[dict]) -> str:
    """Heatmap com percentual de nulos por coluna."""
    nomes = [p["nome"] for p in perfis]
    pct_nulos = [p["pct_nulos"] for p in perfis]

    fig = go.Figure(
        data=go.Heatmap(
            z=[pct_nulos],
            x=nomes,
            y=["% Nulos"],
            colorscale=[
                [0, "#10b981"],
                [0.5, "#f59e0b"],
                [1, "#ef4444"],
            ],
            text=[[f"{v:.1f}%" for v in pct_nulos]],
            texttemplate="%{text}",
            textfont={"size": 13},
            zmin=0,
            zmax=100,
            colorbar=dict(title=dict(text="% Nulos", font=dict(color="#f1f5f9")), tickfont=dict(color="#f1f5f9")),
        )
    )

    fig.update_layout(
        title=dict(text="Percentual de Valores Nulos por Coluna", font=dict(size=18)),
        xaxis=dict(tickangle=-45),
        height=250,
        margin=dict(b=120, t=60),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#f1f5f9"),
    )

    return _plotly_to_html(fig)


def histogramas_numericos(df: pd.DataFrame, perfis: list[dict]) -> list[str]:
    """Histogramas para cada coluna numerica."""
    graficos = []
    for perfil in perfis:
        if perfil["tipo"] != "numérica":
            continue

        col = perfil["nome"]
        dados = df[col].dropna()

        if len(dados) == 0:
            continue

        fig = go.Figure(
            data=[
                go.Histogram(
                    x=dados,
                    nbinsx=30,
                    marker_color="#6366f1",
                    opacity=0.85,
                )
            ]
        )

        fig.update_layout(
            title=dict(text=f"Distribuicao -- {col}", font=dict(size=16)),
            xaxis=dict(title=col),
            yaxis=dict(title="Frequencia"),
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#f1f5f9"),
            height=350,
            margin=dict(t=50),
        )

        graficos.append(_plotly_to_html(fig))

    return graficos


def barras_categoricas(df: pd.DataFrame, perfis: list[dict]) -> list[str]:
    """Barras horizontais com top valores para colunas categoricas/texto."""
    graficos = []
    for perfil in perfis:
        if perfil["tipo"] not in ("texto", "categórica"):
            continue

        top_5 = perfil.get("top_5_valores", {})
        if not top_5:
            continue

        nomes = list(top_5.keys())[:10]
        contagens = list(top_5.values())[:10]

        fig = go.Figure(
            data=[
                go.Bar(
                    x=contagens,
                    y=nomes,
                    orientation="h",
                    marker_color="#8b5cf6",
                )
            ]
        )

        fig.update_layout(
            title=dict(text=f"Top Valores -- {perfil['nome']}", font=dict(size=16)),
            xaxis=dict(title="Contagem"),
            yaxis=dict(autorange="reversed"),
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#f1f5f9"),
            height=300,
            margin=dict(l=200, t=50),
        )

        graficos.append(_plotly_to_html(fig))

    return graficos


def gerar_todos_graficos(
    df: pd.DataFrame,
    perfis: list[dict],
    scores_colunas: list[dict],
) -> dict[str, str | list[str]]:
    """Retorna dict com todos os graficos: scores, heatmap, histogramas, categoricas."""
    return {
        "scores": grafico_scores(scores_colunas),
        "heatmap": heatmap_nulos(perfis),
        "histogramas": histogramas_numericos(df, perfis),
        "categoricas": barras_categoricas(df, perfis),
    }
