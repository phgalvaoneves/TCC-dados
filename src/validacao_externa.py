"""
Validação externa do valor de mercado.

    python src/validacao_externa.py

Compara o valor de mercado do painel com a conferência manual/externa em
dados/verificacao_valor_mercado.csv (72 empresas-ano da fila de escala; fonte de cada linha
na coluna fonte_url) e grava dados/processed/validacao_externa.csv. Divergência acima de 10%
é listada para revisão.
"""

import pandas as pd

from extracao import RAIZ

CSV = dict(sep=";", decimal=",", encoding="utf-8-sig")


def main():
    p = pd.read_csv(RAIZ / "dados" / "processed" / "painel_2020_2024.csv", **CSV)
    v = pd.read_csv(RAIZ / "dados" / "verificacao_valor_mercado.csv", sep=";", decimal=",", encoding="utf-8")
    m = v.merge(p[["cnpj", "ano", "valor_mercado", "q_tobin", "alertas"]], on=["cnpj", "ano"], how="left")
    m["painel_rs_bi"] = m.valor_mercado / 1e9
    m["dif"] = m.painel_rs_bi / m.valor_externo_rs_bi - 1
    m["confere"] = m.dif.abs() <= 0.10
    cols = ["empresa", "cnpj", "ano", "painel_rs_bi", "valor_externo_rs_bi", "dif", "confere", "fonte_url", "observacao"]
    m[cols].to_csv(RAIZ / "dados" / "processed" / "validacao_externa.csv", index=False, **CSV)
    print(f"{m.confere.sum()} de {len(m)} empresas-ano conferem (±10%)")
    print(m[~m.confere][["empresa", "ano", "painel_rs_bi", "valor_externo_rs_bi", "dif", "observacao"]]
          .assign(empresa=lambda x: x.empresa.str[:28], observacao=lambda x: x.observacao.str[:70])
          .round(3).to_string(index=False))


if __name__ == "__main__":
    main()
