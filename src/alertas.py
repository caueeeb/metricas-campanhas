"""Comparação do gasto de cada campanha com o limite definido."""

import pandas as pd

from src.metricas import CHAVES, ler_csv


def carregar_limites(caminho):
    limites = ler_csv(caminho, CHAVES, ["limite_gasto"])
    if limites.duplicated(CHAVES).any():
        raise ValueError(f"Há limite repetido para a mesma campanha em {caminho}")
    return limites


def verificar_limites(resumo, limites):
    """Acrescenta limite, excedente e status. Gastar exatamente o limite não gera alerta."""
    resultado = resumo.merge(limites[CHAVES + ["limite_gasto"]], on=CHAVES, how="left")
    excedente = (resultado["gasto"] - resultado["limite_gasto"]).round(2)
    resultado["excedente"] = excedente.clip(lower=0)
    resultado["status"] = "OK"
    resultado.loc[excedente > 0, "status"] = "ACIMA DO LIMITE"
    resultado.loc[pd.isna(resultado["limite_gasto"]), "status"] = "SEM LIMITE"
    return resultado
