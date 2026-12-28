import pandas as pd
import pytest

from src.alertas import carregar_limites, verificar_limites


def resumo(gasto):
    return pd.DataFrame({"plataforma": ["Meta"], "campanha": ["A"], "gasto": [gasto]})


def limites(valor, campanha="A"):
    return pd.DataFrame(
        {"plataforma": ["Meta"], "campanha": [campanha], "limite_gasto": [valor]}
    )


def test_alerta_quando_gasto_passa_do_limite():
    linha = verificar_limites(resumo(120.0), limites(100.0)).iloc[0]

    assert linha["status"] == "ACIMA DO LIMITE"
    assert linha["excedente"] == pytest.approx(20.0)


@pytest.mark.parametrize("gasto", [99.99, 100.0])
def test_nao_alerta_ate_o_limite_inclusive(gasto):
    linha = verificar_limites(resumo(gasto), limites(100.0)).iloc[0]

    assert linha["status"] == "OK"
    assert linha["excedente"] == 0


def test_campanha_sem_limite_fica_sinalizada():
    linha = verificar_limites(resumo(120.0), limites(100.0, campanha="Outra")).iloc[0]

    assert linha["status"] == "SEM LIMITE"


def test_rejeita_limite_repetido(tmp_path):
    caminho = tmp_path / "limites.csv"
    caminho.write_text(
        "plataforma,campanha,limite_gasto\nMeta,A,100\nMeta,A,200\n", encoding="utf-8"
    )

    with pytest.raises(ValueError, match="repetido"):
        carregar_limites(caminho)
