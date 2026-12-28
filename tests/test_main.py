import pandas as pd

from src.main import main


def preparar(tmp_path, gasto):
    campanhas = tmp_path / "campanhas.csv"
    campanhas.write_text(
        "data,plataforma,campanha,impressoes,cliques,conversoes,gasto,receita\n"
        f"2026-12-01,Meta,Natal,1000,50,5,{gasto},400\n",
        encoding="utf-8",
    )
    limites = tmp_path / "limites.csv"
    limites.write_text(
        "plataforma,campanha,limite_gasto\nMeta,Natal,1000\n", encoding="utf-8"
    )
    saida = tmp_path / "saida" / "relatorio.csv"
    return [str(campanhas), "--limites", str(limites), "--saida", str(saida)], saida


def test_mostra_alerta_e_salva_relatorio(tmp_path, capsys):
    argumentos, saida = preparar(tmp_path, gasto=1234.5)

    assert main(argumentos) == 0

    texto = capsys.readouterr().out
    assert "ALERTA: Natal (Meta) gastou R$ 1.234,50, R$ 234,50 acima do limite" in texto
    assert pd.read_csv(saida).iloc[0]["status"] == "ACIMA DO LIMITE"


def test_sem_estouro_informa_que_nao_ha_alertas(tmp_path, capsys):
    argumentos, _ = preparar(tmp_path, gasto=100)

    assert main(argumentos) == 0

    texto = capsys.readouterr().out
    assert "ALERTA" not in texto
    assert "Nenhuma campanha passou do limite" in texto


def test_arquivo_inexistente_retorna_erro_claro(tmp_path, capsys):
    argumentos, _ = preparar(tmp_path, gasto=100)
    argumentos[0] = str(tmp_path / "nao_existe.csv")

    assert main(argumentos) == 1
    assert "Erro:" in capsys.readouterr().err
