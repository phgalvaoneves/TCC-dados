"""
Checagens de consistência do painel (independentes dos alertas da extração).

    python src/checagens.py

Lê dados/processed/painel_2020_2024.csv e grava dados/processed/checagens.csv, com uma linha
por problema encontrado (empresa, ano, checagem, valor, explicação). Cada checagem procura um
tipo de erro que a extração poderia deixar passar sem gerar alerta.
"""

import numpy as np
import pandas as pd

from extracao import RAIZ

PROC = RAIZ / "dados" / "processed"
CSV = dict(sep=";", decimal=",", encoding="utf-8-sig")


def carregar() -> pd.DataFrame:
    d = pd.read_csv(PROC / "painel_2020_2024.csv", **CSV)
    d["alertas"] = d.alertas.fillna("")
    d["principal"] = ~d.alertas.str.contains("PL <= 0|ativo total < R")
    return d.sort_values(["cnpj", "ano"])


def checar(d: pd.DataFrame) -> pd.DataFrame:
    achados = []

    def add(mask, checagem, valor, explicacao):
        for r in d[mask].itertuples():
            achados.append((r.cnpj, r.nome, r.ano, bool(r.principal), checagem, valor(r), explicacao))

    # 1. Identidade contábil: ativo = passivo circulante + não circulante + PL
    soma = d.passivo_circulante + d.passivo_nao_circulante + d.pl
    dif = (d.ativo_total - soma).abs() / d.ativo_total
    d["dif_identidade"] = dif
    add(dif > 0.01, "identidade contábil (ativo ≠ passivo + PL)", lambda r: f"{r.dif_identidade:.1%}",
        "Conta 2.03 pode não ser o PL total, ou a DFP mistura versões/escalas")

    # 2. Limites de VOT, CFR e IGOV
    add((d.vot > 100.5) | (d.vot < 0), "VOT fora de [0, 100]", lambda r: f"{r.vot:.2f}", "Bloco duplicado?")
    add((d.cfr_dir > 100.5) | (d.cfr_dir < 0), "CFR fora de [0, 100]", lambda r: f"{r.cfr_dir:.2f}", "Bloco duplicado?")
    add((d.igov < 0) | (d.igov > 1), "IGOV fora de [0, 1]", lambda r: f"{r.igov:.3f}", "Erro no cálculo do índice")
    add(d.igov_n < 30, "IGOV com poucas práticas aplicáveis", lambda r: f"{r.igov_n:.0f}", "Informe incompleto?")

    # 3. Saltos de um ano para o outro sem alerta de mudança de controle. A propriedade de t vem
    # do FRE t-1 e a de t-1 do FRE t-2; a troca entre esses dois FREs aparece como "mudança de
    # controle em t" na linha t-1 (que compara o FRE t-2 com o FRE t-1).
    g = d.groupby("cnpj")
    mud = d.mudanca_controle_t.fillna(0).astype(bool)
    d["mud_explica"] = mud | g.mudanca_controle_t.shift().fillna(0).astype(bool)
    for col, lim, nome in [("vot", 20, "VOT"), ("cfr_dir", 20, "CFR")]:
        d[f"d_{col}"] = g[col].diff()
        add((d[f"d_{col}"].abs() > lim) & ~d.mud_explica & (g.ano.diff() == 1),
            f"salto de {nome} > {lim} p.p. sem mudança de controle", lambda r, c=col: f"{getattr(r, 'd_' + c):+.1f}",
            "Conferir no FRE: emissão, recompra, entrada/saída de sócio do bloco ou erro de marcação")
    d["d_igov"] = g.igov.diff()
    add((d.d_igov.abs() > 0.3) & (g.ano.diff() == 1), "salto de IGOV > 0,3", lambda r: f"{r.d_igov:+.2f}",
        "Conferir o Informe do Código dos dois anos")

    # 4. Número de ações muda muito de um ano para o outro
    d["acoes"] = d.n_on.fillna(0) + d.n_pn.fillna(0)
    d["r_acoes"] = d.acoes / g.acoes.shift()
    add(((d.r_acoes > 3) | (d.r_acoes < 1 / 3)) & (g.ano.diff() == 1), "nº de ações muda mais de 3x no ano",
        lambda r: f"{r.r_acoes:.2f}x", "Grupamento/desdobramento real ou erro de escala: conferir")

    # 5. Valores extremos
    add(d.roa.abs() > 1, "|ROA| > 100%", lambda r: f"{r.roa:.2f}", "Ativo muito pequeno ou erro de escala")
    add(d.alavancagem > 1, "dívida financeira > ativo", lambda r: f"{r.alavancagem:.2f}", "Empresa em crise ou erro")
    add(d.crescimento.abs() > 2, "crescimento da receita |ln| > 2", lambda r: f"{r.crescimento:.2f}",
        "Início de operação, fusão ou erro")
    add(d.principal & ((d.q_tobin > 10) | (d.q_tobin < 0)), "Q < 0 ou > 10 na especificação principal",
        lambda r: f"{r.q_tobin:.2f}", "Ver fila de revisão; a winsorização trata o que for real")

    # 6. Classificações que devem concordar
    fca_estatal = d.controle_fca_t.fillna("").str.startswith("Estatal")
    add(fca_estatal & (d.estatal == 0) & (d.estatal_ind == 0) & (d.mudanca_controle_t.fillna(0) == 0),
        "FCA diz estatal, painel diz privada", lambda r: r.controle_fca_t, "Ente público fora da agregação?")
    add(~fca_estatal & (d.estatal == 1) & (d.mudanca_controle_t.fillna(0) == 0),
        "painel diz estatal, FCA diz privada", lambda r: r.controle_fca_t, "FCA desatualizado ou ente mal classificado")
    seg_fca = d.segmento_fca.fillna("").str.extract(r"(Novo Mercado|Nível 2|Nível 1|Básico|Bovespa Mais)")[0]
    mapa = {"Novo Mercado": "NM", "Nível 2": "N2", "Nível 1": "N1", "Básico": "Básico", "Bovespa Mais": "MA"}
    d["seg_fca_cod"] = seg_fca.map(mapa)
    add(d.seg_fca_cod.notna() & (d.seg_fca_cod != d.segmento_b3), "segmento B3 ≠ FCA",
        lambda r: f"B3 {r.segmento_b3} / FCA {r.seg_fca_cod}", "Migração de segmento no ano ou sufixo fora do mapa")
    add(d.setor_agr.fillna("").str.contains("Sem Setor Principal"), "setor 'Sem Setor Principal'",
        lambda r: r.setor, "Holding sem setor: definir o setor da operação principal à mão")

    # 7. Marcação "S" isolada: acionista no bloco pela marcação num ano e fora dela no ano anterior
    # e no seguinte, com a mesma presença (erro de preenchimento típico: BlackRock, Dynamo, Eletrobras na ISA).
    blk = pd.read_csv(PROC / "painel_bloco.csv", **CSV)
    blk = blk[blk.pct_on > 1][["cnpj", "ano", "Acionista", "marcado_s"]].drop_duplicates(["cnpj", "ano", "Acionista"])
    blk["s"] = blk.marcado_s.astype(str).str.lower().eq("true").astype(int)
    piv = blk.pivot_table(index=["cnpj", "Acionista"], columns="ano", values="s", aggfunc="max")
    for (cnpj, acionista), linha in piv.iterrows():
        for ano in piv.columns[1:-1]:
            antes, agora, depois = linha.get(ano - 1), linha.get(ano), linha.get(ano + 1)
            if agora == 1 and antes == 0 and depois == 0:
                r = d[(d.cnpj == cnpj) & (d.ano == ano)]
                if len(r):
                    r = r.iloc[0]
                    achados.append((cnpj, r.nome, ano, bool(r.principal), "marcação S isolada no FRE t-1",
                                    acionista, "Controlador só neste ano: conferir se é erro de preenchimento"))

    # 8. Duplicatas
    add(d.duplicated(["cnpj", "ano"], keep=False), "empresa-ano duplicada", lambda r: "", "Erro no universo")

    return pd.DataFrame(achados, columns=["cnpj", "empresa", "ano", "na_espec_principal", "checagem", "valor", "o_que_verificar"])


if __name__ == "__main__":
    d = carregar()
    c = checar(d)
    c.to_csv(PROC / "checagens.csv", index=False, **CSV)
    resumo = c.groupby("checagem").agg(casos=("empresa", "size"), na_principal=("na_espec_principal", "sum"))
    print(resumo.sort_values("casos", ascending=False).to_string())
