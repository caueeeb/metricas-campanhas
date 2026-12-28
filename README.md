# Métricas de campanhas com alerta de gasto

[![CI](https://github.com/caueeeb/metricas-campanhas/actions/workflows/ci.yml/badge.svg)](https://github.com/caueeeb/metricas-campanhas/actions/workflows/ci.yml)

Lê um CSV com resultados diários de campanhas de mídia paga, calcula **CTR, CPC, CPA e ROAS** com pandas e avisa quando uma campanha gasta mais do que o limite definido.

> **Os dados deste repositório são fictícios.** Foram gerados por [`scripts/gerar_exemplo.py`](scripts/gerar_exemplo.py) e não representam nenhuma empresa ou campanha real.

## Como executar

Requer Python 3.11 ou mais recente.

```bash
git clone https://github.com/caueeeb/metricas-campanhas.git
cd metricas-campanhas
pip install -r requirements.txt
python -m src.main dados/campanhas.csv --limites dados/limites.csv
```

Resultado com os dados de exemplo:

```text
plataforma      campanha CTR (%)  CPC    CPA  ROAS    gasto   limite          status
    Google Busca - Marca    7,85 0,90  10,26 11,70 1.989,51 2.200,00              OK
  LinkedIn     Leads B2B    0,59 9,48 208,65  1,92 2.295,18 2.000,00 ACIMA DO LIMITE
      Meta   Remarketing    1,83 1,11  34,07  3,23 2.486,94 3.000,00              OK
    TikTok    Lançamento    1,03 0,71 101,49  0,89 1.928,32 2.000,00              OK

ALERTA: Leads B2B (LinkedIn) gastou R$ 2.295,18, R$ 295,18 acima do limite
```

O relatório completo também é salvo em `saida/relatorio.csv`. Use `--saida` para mudar o caminho.

## Métricas

| Métrica | Cálculo | O que responde |
|---|---|---|
| CTR | cliques ÷ impressões | Quem vê o anúncio clica? |
| CPC | gasto ÷ cliques | Quanto custa cada clique? |
| CPA | gasto ÷ conversões | Quanto custa cada conversão? |
| ROAS | receita ÷ gasto | Quanto volta para cada real investido? |

## Decisões

- **As métricas são calculadas sobre os totais do período**, não pela média dos valores diários. A média daria o mesmo peso a um dia com 100 impressões e a outro com 100 mil.
- **Divisão por zero fica sem valor.** Uma campanha sem conversões não tem CPA; mostrar zero faria parecer que a conversão saiu de graça.
- **O alerta dispara só acima do limite.** Gastar exatamente o limite conta como OK. Campanhas sem limite cadastrado aparecem como `SEM LIMITE`.
- **Dados inválidos interrompem a execução**, com a coluna e a linha do problema, para não gerar um relatório errado em silêncio.

## Formato dos arquivos

- `campanhas.csv`: `data`, `plataforma`, `campanha`, `impressoes`, `cliques`, `conversoes`, `gasto`, `receita`
- `limites.csv`: `plataforma`, `campanha`, `limite_gasto` (total para o período do arquivo)

## Testes

```bash
pip install -r requirements-dev.txt
pytest
ruff check .
```

São 16 testes, executados com o Ruff no GitHub Actions a cada push.

## Limitações

- Lê arquivos CSV; não se conecta às APIs de Meta, Google, TikTok ou LinkedIn.
- O alerta aparece no terminal e no relatório; não envia e-mail nem mensagem.
- Soma todas as datas do arquivo. Para analisar outro período, é preciso filtrar o CSV antes.
