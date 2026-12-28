"""Leitura do CSV de campanhas e cálculo de CTR, CPC, CPA e ROAS."""

import pandas as pd

CHAVES = ["plataforma", "campanha"]
VALORES = ["impressoes", "cliques", "conversoes", "gasto", "receita"]


def ler_csv(caminho, colunas_texto, colunas_numericas):
    """Lê um CSV e recusa colunas ausentes, textos vazios e números inválidos."""
    dados = pd.read_csv(caminho)

    ausentes = [c for c in colunas_texto + colunas_numericas if c not in dados.columns]
    if ausentes:
        raise ValueError(f"Colunas ausentes em {caminho}: {', '.join(ausentes)}")

    for coluna in colunas_texto:
        _recusar_linhas(dados[coluna].isna(), coluna, caminho)
    for coluna in colunas_numericas:
        dados[coluna] = pd.to_numeric(dados[coluna], errors="coerce")
        _recusar_linhas(~(dados[coluna] >= 0), coluna, caminho)
    return dados


def _recusar_linhas(invalidas, coluna, caminho):
    if invalidas.any():
        linha = invalidas.idxmax() + 2  # +1 pelo cabeçalho, +1 porque o índice começa em 0
        raise ValueError(f"Valor inválido na coluna '{coluna}' de {caminho}, linha {linha}")


def carregar_campanhas(caminho):
    return ler_csv(caminho, CHAVES, VALORES)


def calcular_metricas(dados):
    """Soma os dias de cada campanha e calcula as métricas sobre os totais.

    A média dos CTRs diários daria o mesmo peso a um dia com 100 impressões e a
    outro com 100 mil. Por isso a divisão é feita depois da soma.
    Quando o divisor é zero, a métrica não existe e fica ausente (NaN).
    """
    resumo = dados.groupby(CHAVES, as_index=False)[VALORES].sum()
    resumo["ctr"] = _dividir(resumo["cliques"], resumo["impressoes"])
    resumo["cpc"] = _dividir(resumo["gasto"], resumo["cliques"])
    resumo["cpa"] = _dividir(resumo["gasto"], resumo["conversoes"])
    resumo["roas"] = _dividir(resumo["receita"], resumo["gasto"])
    return resumo


def _dividir(numerador, divisor):
    return numerador / divisor.where(divisor > 0)
