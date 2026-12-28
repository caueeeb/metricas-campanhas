"""Linha de comando: lê as campanhas, mostra o resumo e avisa sobre gastos acima do limite."""

import argparse
import sys
from pathlib import Path

import pandas as pd

from src.alertas import carregar_limites, verificar_limites
from src.metricas import calcular_metricas, carregar_campanhas


def formatar_numero(valor):
    """Formata no padrão brasileiro: 1234.5 vira 1.234,50."""
    if pd.isna(valor):
        return "-"
    return f"{valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")


def formatar_tabela(relatorio):
    tabela = relatorio[["plataforma", "campanha"]].copy()
    tabela["CTR (%)"] = (relatorio["ctr"] * 100).map(formatar_numero)
    for coluna in ["cpc", "cpa", "roas"]:
        tabela[coluna.upper()] = relatorio[coluna].map(formatar_numero)
    tabela["gasto"] = relatorio["gasto"].map(formatar_numero)
    tabela["limite"] = relatorio["limite_gasto"].map(formatar_numero)
    tabela["status"] = relatorio["status"]
    return tabela.to_string(index=False)


def listar_alertas(relatorio):
    acima = relatorio[relatorio["status"] == "ACIMA DO LIMITE"]
    if acima.empty:
        return ["Nenhuma campanha passou do limite."]
    return [
        f"ALERTA: {linha.campanha} ({linha.plataforma}) gastou "
        f"R$ {formatar_numero(linha.gasto)}, "
        f"R$ {formatar_numero(linha.excedente)} acima do limite"
        for linha in acima.itertuples()
    ]


def main(argumentos=None):
    parser = argparse.ArgumentParser(description="Métricas de campanhas com alerta de gasto.")
    parser.add_argument("campanhas", help="CSV com os resultados diários das campanhas")
    parser.add_argument("--limites", required=True, help="CSV com o limite de gasto por campanha")
    parser.add_argument("--saida", default="saida/relatorio.csv", help="onde salvar o relatório")
    opcoes = parser.parse_args(argumentos)

    try:
        resumo = calcular_metricas(carregar_campanhas(opcoes.campanhas))
        relatorio = verificar_limites(resumo, carregar_limites(opcoes.limites))
        Path(opcoes.saida).parent.mkdir(parents=True, exist_ok=True)
        relatorio.to_csv(opcoes.saida, index=False)
    except (OSError, ValueError) as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 1

    print(formatar_tabela(relatorio))
    print()
    print("\n".join(listar_alertas(relatorio)))
    print(f"\nRelatório salvo em {opcoes.saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
