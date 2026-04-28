"""
reporter.py -- Montagem do relatorio HTML final com template Jinja2 embutido.
"""

from datetime import datetime
from jinja2 import Template


TEMPLATE_HTML = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Relatorio de Qualidade — {{ metadados.arquivo }}</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

        :root {
            --bg-primary: #0f172a;
            --bg-secondary: #1e293b;
            --bg-card: #1e293b;
            --bg-card-hover: #334155;
            --text-primary: #f1f5f9;
            --text-secondary: #94a3b8;
            --text-muted: #64748b;
            --border: #334155;
            --accent-green: #10b981;
            --accent-blue: #3b82f6;
            --accent-yellow: #f59e0b;
            --accent-red: #ef4444;
            --accent-purple: #8b5cf6;
            --gradient-start: #6366f1;
            --gradient-end: #8b5cf6;
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background: var(--bg-primary);
            color: var(--text-primary);
            line-height: 1.6;
            min-height: 100vh;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 0 24px;
        }

        .header {
            background: linear-gradient(135deg, var(--gradient-start), var(--gradient-end));
            padding: 48px 0;
            margin-bottom: 32px;
        }

        .header h1 {
            font-size: 2rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            margin-bottom: 8px;
        }

        .header .subtitle {
            font-size: 1rem;
            opacity: 0.85;
            font-weight: 400;
        }

        .header .meta {
            margin-top: 16px;
            font-size: 0.85rem;
            opacity: 0.7;
            display: flex;
            gap: 24px;
            flex-wrap: wrap;
        }

        .header .meta span {
            display: flex;
            align-items: center;
            gap: 6px;
        }

        .cards-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 20px;
            margin-bottom: 40px;
        }

        .card {
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 24px;
            transition: transform 0.2s, box-shadow 0.2s;
        }

        .card:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
        }

        .card .label {
            font-size: 0.8rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: var(--text-muted);
            font-weight: 600;
            margin-bottom: 8px;
        }

        .card .value {
            font-size: 2rem;
            font-weight: 800;
            letter-spacing: -0.02em;
        }

        .card .detail {
            font-size: 0.85rem;
            color: var(--text-secondary);
            margin-top: 4px;
        }

        .badge {
            display: inline-block;
            padding: 4px 14px;
            border-radius: 99px;
            font-size: 0.8rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }

        .badge-excelente { background: rgba(16, 185, 129, 0.15); color: var(--accent-green); border: 1px solid rgba(16, 185, 129, 0.3); }
        .badge-bom { background: rgba(59, 130, 246, 0.15); color: var(--accent-blue); border: 1px solid rgba(59, 130, 246, 0.3); }
        .badge-atencao { background: rgba(245, 158, 11, 0.15); color: var(--accent-yellow); border: 1px solid rgba(245, 158, 11, 0.3); }
        .badge-critico { background: rgba(239, 68, 68, 0.15); color: var(--accent-red); border: 1px solid rgba(239, 68, 68, 0.3); }

        .section {
            margin-bottom: 48px;
        }

        .section-title {
            font-size: 1.4rem;
            font-weight: 700;
            margin-bottom: 20px;
            padding-bottom: 12px;
            border-bottom: 2px solid var(--border);
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .table-wrapper {
            overflow-x: auto;
            border-radius: 12px;
            border: 1px solid var(--border);
        }

        table {
            width: 100%;
            border-collapse: collapse;
            font-size: 0.9rem;
        }

        th {
            background: var(--bg-secondary);
            padding: 14px 16px;
            text-align: left;
            font-weight: 600;
            font-size: 0.8rem;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: var(--text-secondary);
            position: sticky;
            top: 0;
        }

        td {
            padding: 12px 16px;
            border-top: 1px solid var(--border);
            vertical-align: middle;
        }

        tr:hover td {
            background: var(--bg-card-hover);
        }

        .score-bar {
            width: 100%;
            height: 8px;
            background: rgba(255,255,255,0.08);
            border-radius: 99px;
            overflow: hidden;
            min-width: 80px;
        }

        .score-bar-fill {
            height: 100%;
            border-radius: 99px;
            transition: width 0.6s ease;
        }

        .tipo-tag {
            display: inline-block;
            padding: 2px 10px;
            border-radius: 6px;
            font-size: 0.75rem;
            font-weight: 600;
            background: rgba(99, 102, 241, 0.12);
            color: #a5b4fc;
            border: 1px solid rgba(99, 102, 241, 0.25);
        }

        .chart-container {
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 24px;
            margin-bottom: 24px;
            overflow: hidden;
        }

        .charts-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
            gap: 24px;
        }

        .footer {
            text-align: center;
            padding: 32px 0;
            color: var(--text-muted);
            font-size: 0.85rem;
            border-top: 1px solid var(--border);
            margin-top: 48px;
        }

        .footer a {
            color: var(--accent-purple);
            text-decoration: none;
        }

        @media (max-width: 768px) {
            .header h1 { font-size: 1.5rem; }
            .cards-grid { grid-template-columns: repeat(2, 1fr); }
            .charts-grid { grid-template-columns: 1fr; }
            .card .value { font-size: 1.5rem; }
        }

        @media (max-width: 480px) {
            .cards-grid { grid-template-columns: 1fr; }
        }

        @keyframes fadeInUp {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }

        .card, .chart-container, .table-wrapper {
            animation: fadeInUp 0.5s ease forwards;
        }

        .card:nth-child(2) { animation-delay: 0.1s; }
        .card:nth-child(3) { animation-delay: 0.2s; }
        .card:nth-child(4) { animation-delay: 0.3s; }
    </style>
</head>
<body>

    <div class="header">
        <div class="container">
            <h1>Relatorio de Qualidade de Dados</h1>
            <p class="subtitle">{{ metadados.arquivo }}</p>
            <div class="meta">
                <span>{{ data_geracao }}</span>
                <span>Encoding: {{ metadados.encoding }}</span>
                <span>Separador: {{ metadados.separador }}</span>
            </div>
        </div>
    </div>

    <div class="container">

        <div class="cards-grid">
            <div class="card">
                <div class="label">Total de Linhas</div>
                <div class="value">{{ "{:,}".format(metadados.linhas) }}</div>
                <div class="detail">registros no arquivo</div>
            </div>
            <div class="card">
                <div class="label">Total de Colunas</div>
                <div class="value">{{ metadados.colunas }}</div>
                <div class="detail">campos analisados</div>
            </div>
            <div class="card">
                <div class="label">Score Geral</div>
                <div class="value" style="color: {{ cor_score(score_geral.score) }};">
                    {{ score_geral.score }}
                </div>
                <div class="detail">
                    <span class="badge badge-{{ score_geral.classificacao|lower|replace('ç','c')|replace('ã','a') }}">
                        {{ score_geral.classificacao }}
                    </span>
                </div>
            </div>
            <div class="card">
                <div class="label">Tamanho do Arquivo</div>
                <div class="value">{{ tamanho_formatado }}</div>
                <div class="detail">{{ metadados.tamanho_bytes | int }} bytes</div>
            </div>
        </div>

        <div class="section">
            <h2 class="section-title">Detalhes por Coluna</h2>
            <div class="table-wrapper">
                <table>
                    <thead>
                        <tr>
                            <th>Coluna</th>
                            <th>Tipo</th>
                            <th>% Nulos</th>
                            <th>Cardinalidade</th>
                            <th>Score</th>
                            <th>Barra</th>
                            <th>Classificacao</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for sc in scores_colunas %}
                        {% set pf = perfis_dict[sc.coluna] %}
                        <tr>
                            <td><strong>{{ sc.coluna }}</strong></td>
                            <td><span class="tipo-tag">{{ pf.tipo }}</span></td>
                            <td>{{ pf.pct_nulos }}%</td>
                            <td>{{ pf.cardinalidade }}</td>
                            <td style="color: {{ cor_score(sc.score) }}; font-weight: 700;">
                                {{ sc.score }}
                            </td>
                            <td>
                                <div class="score-bar">
                                    <div class="score-bar-fill"
                                         style="width: {{ sc.score }}%;
                                                background: {{ cor_score(sc.score) }};"></div>
                                </div>
                            </td>
                            <td>
                                <span class="badge badge-{{ sc.classificacao|lower|replace('ç','c')|replace('ã','a') }}">
                                    {{ sc.classificacao }}
                                </span>
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>

        <div class="section">
            <h2 class="section-title">Graficos de Qualidade</h2>

            <div class="chart-container">
                {{ graficos.scores }}
            </div>

            <div class="chart-container">
                {{ graficos.heatmap }}
            </div>
        </div>

        {% if graficos.histogramas %}
        <div class="section">
            <h2 class="section-title">Distribuicoes Numericas</h2>
            <div class="charts-grid">
                {% for hist in graficos.histogramas %}
                <div class="chart-container">
                    {{ hist }}
                </div>
                {% endfor %}
            </div>
        </div>
        {% endif %}

        {% if graficos.categoricas %}
        <div class="section">
            <h2 class="section-title">Valores Mais Frequentes</h2>
            <div class="charts-grid">
                {% for cat in graficos.categoricas %}
                <div class="chart-container">
                    {{ cat }}
                </div>
                {% endfor %}
            </div>
        </div>
        {% endif %}

    </div>

    <div class="footer">
        <p>Gerado por <strong>data-quality-analyzer</strong> em {{ data_geracao }}</p>
    </div>

</body>
</html>"""


def _cor_score(score: float) -> str:
    if score >= 90:
        return "#10b981"
    elif score >= 70:
        return "#3b82f6"
    elif score >= 50:
        return "#f59e0b"
    else:
        return "#ef4444"


def _formatar_tamanho(bytes_val: int) -> str:
    for unidade in ["B", "KB", "MB", "GB"]:
        if bytes_val < 1024:
            return f"{bytes_val:.1f} {unidade}"
        bytes_val /= 1024
    return f"{bytes_val:.1f} TB"


def gerar_relatorio(
    metadados: dict,
    perfis: list[dict],
    scores_colunas: list[dict],
    score_geral: dict,
    graficos: dict,
) -> str:
    """Gera o relatorio HTML completo a partir dos dados processados."""
    template = Template(TEMPLATE_HTML)

    perfis_dict = {p["nome"]: p for p in perfis}

    html = template.render(
        metadados=metadados,
        perfis=perfis,
        perfis_dict=perfis_dict,
        scores_colunas=scores_colunas,
        score_geral=score_geral,
        graficos=graficos,
        data_geracao=datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        tamanho_formatado=_formatar_tamanho(metadados["tamanho_bytes"]),
        cor_score=_cor_score,
    )

    return html
