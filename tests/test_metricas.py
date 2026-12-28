import pandas as pd
import pytest

from src.metricas import calcular_metricas, carregar_campanhas

CABECALHO = "data,plataforma,campanha,impressoes,cliques,conversoes,gasto,receita\n"


def escrever_csv(tmp_path, linhas):
    caminho = tmp_path / "campanhas.csv"
    caminho.write_text(CABECALHO + linhas, encoding="utf-8")
    return caminho


def test_calcula_as_quatro_metricas(tmp_path):
    caminho = escrever_csv(tmp_path, "2026-12-01,Meta,A,1000,50,5,100,400\n")

    linha = calcular_metricas(carregar_campanhas(caminho)).iloc[0]

    assert linha["ctr"] == pytest.approx(0.05)
    assert linha["cpc"] == pytest.approx(2.0)
    assert linha["cpa"] == pytest.approx(20.0)
    assert linha["roas"] == pytest.approx(4.0)


def test_usa_razao_dos_totais_e_nao_media_das_razoes_diarias(tmp_path):
    # CTR diário: 10% e 1%. A média seria 5,5%; o CTR real do período é 20/1100.
    caminho = escrever_csv(
        tmp_path,
        "2026-12-01,Meta,A,100,10,1,10,10\n2026-12-02,Meta,A,1000,10,1,10,10\n",
    )

    resumo = calcular_metricas(carregar_campanhas(caminho))

    assert len(resumo) == 1
    assert resumo.iloc[0]["ctr"] == pytest.approx(20 / 1100)


def test_divisao_por_zero_vira_valor_ausente(tmp_path):
    caminho = escrever_csv(tmp_path, "2026-12-01,Meta,A,0,0,0,0,0\n")

    linha = calcular_metricas(carregar_campanhas(caminho)).iloc[0]

    assert linha[["ctr", "cpc", "cpa", "roas"]].isna().all()


def test_mesmo_nome_em_plataformas_diferentes_nao_se_mistura(tmp_path):
    caminho = escrever_csv(
        tmp_path,
        "2026-12-01,Meta,A,100,10,1,10,10\n2026-12-01,Google,A,100,10,1,30,10\n",
    )

    resumo = calcular_metricas(carregar_campanhas(caminho))

    assert resumo.set_index("plataforma")["gasto"].to_dict() == {"Google": 30, "Meta": 10}


def test_rejeita_csv_sem_coluna_obrigatoria(tmp_path):
    caminho = tmp_path / "campanhas.csv"
    pd.DataFrame({"campanha": ["A"], "gasto": [1]}).to_csv(caminho, index=False)

    with pytest.raises(ValueError, match="Colunas ausentes.*impressoes"):
        carregar_campanhas(caminho)


@pytest.mark.parametrize("gasto", ["abc", "", "-5"])
def test_rejeita_numero_invalido_e_informa_a_linha(tmp_path, gasto):
    caminho = escrever_csv(
        tmp_path,
        f"2026-12-01,Meta,A,100,10,1,10,10\n2026-12-02,Meta,A,100,10,1,{gasto},10\n",
    )

    with pytest.raises(ValueError, match="'gasto'.*linha 3"):
        carregar_campanhas(caminho)
