#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
gerar_exemplo.py -- Gera CSV sintetico com dados "sujos" para demonstracao.
"""

import random
import csv
import os
from datetime import datetime, timedelta


def gerar_exemplo_csv(caminho: str = "sample_data/exemplo.csv", n_linhas: int = 500):
    """Cria CSV de exemplo com nulos, duplicatas, outliers e formatos misturados."""
    random.seed(42)

    nomes = [
        "Ana Silva", "Carlos Santos", "Maria Oliveira", "Joao Pereira",
        "Fernanda Costa", "Ricardo Almeida", "Juliana Lima", "Pedro Souza",
        "Camila Rodrigues", "Lucas Ferreira", "Patricia Mendes", "Bruno Araujo",
        "Beatriz Cardoso", "Gabriel Ribeiro", "Amanda Dias", "Rafael Martins",
        "Larissa Gomes", "Thiago Barbosa", "Natalia Rocha", "Felipe Carvalho",
    ]

    cidades = [
        "Sao Paulo", "Rio de Janeiro", "Belo Horizonte", "Curitiba",
        "Porto Alegre", "Salvador", "Fortaleza", "Brasilia",
        "Recife", "Manaus",
    ]

    categorias = ["Eletronicos", "Roupas", "Alimentos", "Livros", "Esportes"]

    linhas = []
    data_base = datetime(2024, 1, 1)

    for i in range(n_linhas):
        if random.random() < 0.05:
            id_val = random.randint(1, i + 1)
        else:
            id_val = i + 1

        if random.random() < 0.08:
            nome = ""
        else:
            nome = random.choice(nomes)

        r = random.random()
        if r < 0.1:
            email = ""
        elif r < 0.2:
            email = f"email_invalido_{i}"
        else:
            email = f"usuario{i}@empresa.com.br"

        r = random.random()
        if r < 0.1:
            cpf = ""
        elif r < 0.3:
            cpf = f"{random.randint(100,999)}.{random.randint(100,999)}.{random.randint(100,999)}-{random.randint(10,99)}"
        elif r < 0.5:
            cpf = f"{random.randint(10000000000, 99999999999)}"
        else:
            cpf = f"TEXTO_INVALIDO_{random.randint(1,100)}"

        r = random.random()
        if r < 0.1:
            telefone = ""
        elif r < 0.6:
            telefone = f"(11) 9{random.randint(1000,9999)}-{random.randint(1000,9999)}"
        else:
            telefone = f"{random.randint(1000000000, 9999999999)}"

        if random.random() < 0.05:
            cidade = ""
        else:
            cidade = random.choice(cidades)

        if random.random() < 0.05:
            valor = round(random.uniform(50000, 100000), 2)
        elif random.random() < 0.08:
            valor = ""
        else:
            valor = round(random.uniform(10, 5000), 2)

        if random.random() < 0.04:
            quantidade = random.randint(500, 2000)
        elif random.random() < 0.06:
            quantidade = ""
        else:
            quantidade = random.randint(1, 50)

        if random.random() < 0.03:
            categoria = ""
        else:
            categoria = random.choice(categorias)

        if random.random() < 0.07:
            data = ""
        elif random.random() < 0.15:
            d = data_base + timedelta(days=random.randint(0, 365))
            data = d.strftime("%d-%m-%Y")
        else:
            d = data_base + timedelta(days=random.randint(0, 365))
            data = d.strftime("%Y-%m-%d")

        if random.random() < 0.12:
            satisfacao = ""
        else:
            satisfacao = round(random.uniform(0, 10), 1)

        linhas.append([
            id_val, nome, email, cpf, telefone, cidade,
            valor, quantidade, categoria, data, satisfacao
        ])

    for _ in range(10):
        linhas.append(random.choice(linhas[:400]))

    random.shuffle(linhas)

    os.makedirs(os.path.dirname(caminho), exist_ok=True)

    with open(caminho, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow([
            "id", "nome", "email", "cpf", "telefone", "cidade",
            "valor", "quantidade", "categoria", "data_compra", "satisfacao"
        ])
        writer.writerows(linhas)

    print(f"[OK] Arquivo gerado: {caminho} ({len(linhas)} linhas)")


if __name__ == "__main__":
    gerar_exemplo_csv()
