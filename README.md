# data-quality-analyzer

Ferramenta CLI em Python para analisar a qualidade de arquivos CSV e gerar relatorios HTML interativos — standalone, sem dependencias externas no output.

Recebe qualquer CSV, detecta encoding e separador automaticamente, perfila cada coluna, calcula scores de qualidade e entrega um dashboard HTML com graficos Plotly.

## Instalacao

```bash
git clone https://github.com/danielluisrodrigues/data-analyzer.git
cd data-analyzer
pip install -r requirements.txt
```

### Dependencias

| Pacote   | Funcao                          |
|----------|---------------------------------|
| pandas   | Manipulacao de dados            |
| plotly   | Graficos interativos            |
| jinja2   | Template do relatorio HTML      |
| click    | Interface CLI                   |
| tqdm     | Barra de progresso              |
| chardet  | Deteccao de encoding            |
| pytest   | Testes unitarios                |

## Uso

### Analise basica

```bash
python analyze.py --input dados.csv --output relatorio.html
```

### Amostragem parcial (N linhas)

```bash
python analyze.py --input dados.csv --output relatorio.html --sample 1000
```

### Abrir no navegador apos gerar

```bash
python analyze.py --input dados.csv --output relatorio.html --open
```

### Flags combinados

```bash
python analyze.py -i dados.csv -o relatorio.html -s 500 -O
```

## Output no Terminal

```
+======================================================+
|       [DQA] data-quality-analyzer                     |
+======================================================+

  [LOAD] Carregando: sample_data/exemplo.csv
     > 510 linhas x 11 colunas
     > Encoding: utf-8 | Separador: ';'

  [PROFILE] Perfilando colunas...
     > 11 colunas perfiladas

  [SCORE] Calculando scores de qualidade...
     > Score geral: 72.5 (Bom)

     +-------------------------+-------+--------------+
     | Coluna                  | Score | Status       |
     +-------------------------+-------+--------------+
     | id                      |  92.3 | Excelente    |
     | nome                    |  68.5 | Atencao      |
     | email                   |  85.1 | Bom          |
     | cpf                     |  45.2 | Critico      |
     | ...                     |  ...  | ...          |
     +-------------------------+-------+--------------+

  [CHART] Gerando graficos...
     > 5 graficos gerados

  [REPORT] Montando relatorio HTML...
     > Relatorio salvo em: relatorio.html

  ================================================
  [OK] Concluido! Relatorio: relatorio.html
  ================================================
```

## Como Funciona

### Metodologia de Scoring

Cada coluna recebe um score de 0 a 100, composto por tres dimensoes:

| Dimensao       | Peso   | O que mede                                        |
|----------------|--------|---------------------------------------------------|
| Completude     | 40 pts | % de valores nao-nulos                            |
| Unicidade      | 30 pts | % de valores unicos vs. total                     |
| Consistencia   | 30 pts | Aderencia a padroes e ausencia de outliers         |

### Classificacao

| Faixa      | Score   | Significado                                      |
|------------|---------|--------------------------------------------------|
| Excelente  | 90-100  | Coluna com alta qualidade, pronta para uso        |
| Bom        | 70-89   | Qualidade aceitavel, pequenas melhorias possiveis |
| Atencao    | 50-69   | Problemas identificados que merecem revisao       |
| Critico    | 0-49    | Qualidade insuficiente, acao necessaria           |

### Score Geral

Media ponderada dos scores individuais — o peso de cada coluna e proporcional ao numero de valores validos (nao-nulos).

### Deteccao de Padroes

O profiler detecta automaticamente padroes em colunas de texto:

- **Email** — `usuario@dominio.com`
- **CPF** — `123.456.789-00` ou `12345678900`
- **Telefone** — `(11) 91234-5678`
- **Data** — `dd/mm/yyyy` ou `yyyy-mm-dd`

### Deteccao de Outliers

Colunas numericas sao analisadas via IQR (Interquartile Range):

- `Q1 = percentil 25%`
- `Q3 = percentil 75%`
- `IQR = Q3 - Q1`
- Outliers: valores fora de `[Q1 - 1.5*IQR, Q3 + 1.5*IQR]`

## Testes

```bash
pytest tests/ -v
```

## Estrutura do Projeto

```
data-quality-analyzer/
├── analyze.py              # CLI principal
├── requirements.txt        # Dependencias
├── gerar_exemplo.py        # Gerador de dados de exemplo
├── tests/
│   ├── test_profiler.py
│   └── test_scorer.py
├── sample_data/
│   └── exemplo.csv
└── src/
    ├── __init__.py
    ├── loader.py            # Leitura e deteccao automatica
    ├── profiler.py          # Analise de qualidade por coluna
    ├── scorer.py            # Score 0-100
    ├── visualizer.py        # Graficos Plotly
    └── reporter.py          # Relatorio HTML com Jinja2
```

## Licenca

MIT
