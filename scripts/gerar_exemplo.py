"""Gera dados/campanhas.csv com números FICTÍCIOS, sempre iguais (semente fixa)."""

import csv
import random
from datetime import date, timedelta

# plataforma, campanha, impressões/dia, CTR, CPC, taxa de conversão, receita por conversão
CAMPANHAS = [
    ("Google", "Busca - Marca", 2_000, 0.080, 0.90, 0.090, 120),
    ("LinkedIn", "Leads B2B", 3_000, 0.006, 9.50, 0.050, 400),
    ("Meta", "Remarketing", 9_000, 0.018, 1.10, 0.040, 110),
    ("TikTok", "Lançamento", 20_000, 0.010, 0.70, 0.008, 90),
]


def main():
    sorteio = random.Random(42)
    with open("dados/campanhas.csv", "w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.writer(arquivo, lineterminator="\n")
        escritor.writerow(
            ["data", "plataforma", "campanha", "impressoes", "cliques", "conversoes"]
            + ["gasto", "receita"]
        )
        for dia in range(14):
            data = date(2026, 12, 1) + timedelta(days=dia)
            for plataforma, campanha, impressoes, ctr, cpc, conversao, valor in CAMPANHAS:
                impressoes = round(impressoes * sorteio.uniform(0.8, 1.2))
                cliques = round(impressoes * ctr * sorteio.uniform(0.8, 1.2))
                conversoes = sum(sorteio.random() < conversao for _ in range(cliques))
                gasto = round(cliques * cpc * sorteio.uniform(0.9, 1.1), 2)
                escritor.writerow(
                    [data, plataforma, campanha, impressoes, cliques, conversoes]
                    + [gasto, conversoes * valor]
                )


if __name__ == "__main__":
    main()
