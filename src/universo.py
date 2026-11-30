"""
Universo da amostra: quais empresas entram em cada ano t, com o funil de exclusões.

Parte da B3 (não do cadastro da CVM, que tem tickers errados) e liga cada código ao CNPJ:
    1. tickers do FCA de TODOS os anos 2018-2025 (a raiz de 4 letras);
    2. tabela manual para os códigos que o FCA registra errado.

Uso:
    python src/universo.py          # imprime o funil de 2020 a 2024
"""

import pandas as pd

from extracao import RAIZ, SETORES_FINANCEIROS, cotacoes, ler, ultima_versao

ANOS_FCA = range(2018, 2026)
LIQUIDEZ_MINIMA = 0.5  # negócio em pelo menos 50% dos pregões do ano (classe mais líquida)

# Raízes que o FCA não liga ao CNPJ (ticker cadastrado errado ou código mudou de nome).
# Conferidas pelo nome na B3 (COTAHIST) e no FCA.
PONTE_MANUAL = {
    "ADHM": "10.345.009/0001-98",  # Advanced Digital Health (FCA: "021725")
    "AMAR": "61.189.288/0001-89",  # Marisa Lojas (FCA: "022055")
    "BPAC": "30.306.294/0001-45",  # Banco BTG Pactual (financeira; sai no funil)
    "BRPR": "06.977.751/0001-49",  # BR Properties (FCA: "BR3")
    "BTTL": "42.331.462/0001-31",  # Battistella, depois Embpar (mesmo CNPJ)
    "EPAR": "42.331.462/0001-31",  # Embpar Participações
    "CMIN": "08.902.291/0001-15",  # CSN Mineração (FCA: "25585")
    "CSNA": "33.042.730/0001-04",  # CSN (FCA: "4030")
    "DMMO": "08.926.302/0001-05",  # Dommo Energia (sem ticker no FCA)
    "EQPA": "04.895.728/0001-80",  # Equatorial Pará (FCA ainda com CELP)
    "GETT": "10.440.482/0001-54",  # Getnet (financeira; sai no funil)
    "HAGA": "30.540.991/0001-66",  # Haga (FCA: "2")
    "LUXM": "92.660.570/0001-26",  # Trevisa Investimentos (FCA: "8192")
    "LVTC": "05.917.486/0001-40",  # WDC Networks / Livetech da Bahia
    "MAPT": "93.828.986/0001-73",  # Cemepe Investimentos (FCA: "713854")
    "NORD": "60.884.319/0001-59",  # Nordon (FCA: "1")
    "PLAS": "51.928.174/0001-50",  # Plascar Participações (FCA: "13471")
    "PPLA": "15.073.274/0001-88",  # PPLA Participations (Bermudas; sai no funil)
}

# Holdings cujo ativo principal é participação em outra companhia da amostra: contariam a
# mesma empresa duas vezes (ex.: Metalúrgica Gerdau -> Gerdau; Bradespar -> Vale). Critério:
# controladas (>= 50% das ON) que estão na amostra somam mais de 50% do ativo da holding.
# cnpj -> (descrição, anos; None = todos). A varredura da auditoria achou Jereissati 2020 e Simpar;
# Energisa (Rede Energia ~48%), Lojas Americanas 2020 (B2W ~47%) e Monteiro Aranha ficam abaixo.
HOLDINGS_DUPLICADAS = {
    "92.690.783/0001-09": ("Metalúrgica Gerdau (holding da Gerdau)", None),
    "03.847.461/0001-92": ("Bradespar (holding de ações da Vale)", None),
    "60.543.816/0001-93": ("Jereissati Participações 2020 (holding da Iguatemi Empresa de Shopping Centers)", {2020}),
    "07.415.333/0001-20": ("Simpar (JSL, Movida e Vamos somam 75-83% do ativo)", None),
    "22.677.520/0001-76": ("Coteminas (a Springs é 74-76% do ativo consolidado)", None),
}
# Situação cadastral que o FCA às vezes grava no campo do país de origem (J. B. Duarte 2019-2020).
PAIS_INVALIDO = {"Ativo", "Em análise", "Cancelado"}
ULTIMOS_PREGOES = 20  # listada em 31/12: algum código da empresa negociou nos últimos 20 pregões


def ponte_raiz_cnpj() -> dict:
    """Raiz de 4 letras -> CNPJ, pelo FCA de todos os anos, com a tabela manual por cima."""
    linhas = []
    for ano in ANOS_FCA:
        vm = ler("FCA", ano, "valor_mobiliario")
        vm = vm.assign(Codigo_Negociacao=vm.Codigo_Negociacao.fillna("").str.strip().str.upper())  # ex.: "tgma3"
        vm = vm[vm.Codigo_Negociacao.str.match(r"^[A-Z]{4}\d")]
        linhas.append(vm.assign(raiz=vm.Codigo_Negociacao.str[:4], ano=ano)[["raiz", "CNPJ_Companhia", "ano"]])
    p = pd.concat(linhas).sort_values("ano").drop_duplicates("raiz", keep="last")
    ponte = dict(zip(p.raiz, p.CNPJ_Companhia))
    ponte.update(PONTE_MANUAL)
    return ponte


def cadastro() -> pd.DataFrame:
    """FCA geral de todos os anos (última versão de cada empresa em cada ano)."""
    c = pd.concat([ultima_versao(ler("FCA", a, "geral"), "CNPJ_Companhia", "Versao").assign(ano_fca=a)
                   for a in ANOS_FCA])
    return c.assign(Pais_Origem=c.Pais_Origem.where(~c.Pais_Origem.isin(PAIS_INVALIDO)))


def universo(t: int, ponte: dict | None = None, cad: pd.DataFrame | None = None) -> tuple[pd.DataFrame, list]:
    """
    Devolve (empresas que entram no ano t, funil). Cada linha do funil é (etapa, n empresas).
    """
    ponte = ponte or ponte_raiz_cnpj()
    cad = cad if cad is not None else cadastro()
    cot, pregoes = cotacoes(t)
    acoes = cot[(cot.ticker.str.match(r"^[A-Z]{4}[3-8]$") & cot.classe.str.match(r"^(ON|PN[A-H]?)$"))
                | (cot.ticker.str.match(r"^[A-Z]{4}11$") & (cot.classe == "UNT"))]
    acoes = acoes.assign(raiz=acoes.ticker.str[:4], liq=acoes.dias / len(pregoes))
    por_raiz = acoes.groupby("raiz").liq.max()
    funil = [("códigos de ação negociados na B3 no ano (raízes)", len(por_raiz))]

    liquidas = por_raiz[por_raiz >= LIQUIDEZ_MINIMA]
    funil.append((f"com negócio em >= {LIQUIDEZ_MINIMA:.0%} dos pregões", len(liquidas)))
    sem_cnpj = sorted(set(liquidas.index) - set(ponte))
    df = pd.DataFrame({"raiz": liquidas.index, "liquidez": liquidas.values})
    df["cnpj"] = df.raiz.map(ponte)
    df = df.dropna(subset=["cnpj"])
    funil.append(("com CNPJ identificado (FCA de todos os anos + tabela manual)", len(df)))
    df = df.groupby("cnpj").agg(liquidez=("liquidez", "max")).reset_index()
    # Raízes: TODAS as que o CNPJ negociou no ano, não só as líquidas. Numa troca de código no meio
    # do ano (BTOW3 -> AMER3 em 2021, CCPR3 -> SYNE3, BKBR3 -> ZAMP3, BAHI3 -> BIED3) o código novo
    # fica abaixo do corte de liquidez, mas é ele que tem o preço de 31/12.
    acoes = acoes.assign(cnpj=acoes.raiz.map(ponte))
    todas = acoes.dropna(subset=["cnpj"]).groupby("cnpj").raiz.agg(lambda r: sorted(set(r)))
    df["raizes"] = df.cnpj.map(todas)
    ultimo = acoes.dropna(subset=["cnpj"]).groupby("cnpj").data.max()
    df["ultimo_negocio"] = df.cnpj.map(ultimo)
    funil.append(("empresas (CNPJs distintos)", len(df)))

    # Cadastro mais próximo de t (país: o mais próximo que não seja situação cadastral)
    cad = cad.assign(dist=(cad.ano_fca - t).abs()).sort_values(["dist", "ano_fca"])
    info = cad.drop_duplicates("CNPJ_Companhia").set_index("CNPJ_Companhia")
    pais = cad.dropna(subset=["Pais_Origem"]).drop_duplicates("CNPJ_Companhia").set_index("CNPJ_Companhia").Pais_Origem
    df["nome"] = df.cnpj.map(info.Nome_Empresarial)
    df["setor"] = df.cnpj.map(info.Setor_Atividade)
    df["pais"] = df.cnpj.map(pais)
    df["mes_exercicio"] = df.cnpj.map(info.Mes_Encerramento_Exercicio_Social)

    def filtro(mascara, etapa):
        nonlocal df
        df = df[mascara]
        funil.append((etapa, len(df)))

    corte = pregoes[-ULTIMOS_PREGOES]
    filtro(df.ultimo_negocio >= corte, f"listada em 31/12 (negócio nos últimos {ULTIMOS_PREGOES} pregões do ano)")
    filtro(df.pais.fillna("Brasil") == "Brasil", "sem emissores estrangeiros")
    filtro(~df.setor.fillna("").str.contains(SETORES_FINANCEIROS), "sem financeiras")
    dup = df.cnpj.map(lambda c: c in HOLDINGS_DUPLICADAS and (HOLDINGS_DUPLICADAS[c][1] is None or t in HOLDINGS_DUPLICADAS[c][1]))
    filtro(~dup, "sem holdings duplicadas")
    filtro(df.mes_exercicio.fillna("12") == "12", "exercício terminando em dezembro")
    dfp_t = set(ler("DFP", t).CNPJ_CIA)
    filtro(df.cnpj.isin(dfp_t), "com DFP do ano t")
    fre_ant = set(ler("FRE", t - 1).CNPJ_CIA)
    filtro(df.cnpj.isin(fre_ant), "com FRE do ano t-1")
    df = df.assign(ano=t)
    return df.reset_index(drop=True), funil, sem_cnpj


if __name__ == "__main__":
    ponte, cad = ponte_raiz_cnpj(), cadastro()
    for t in range(2020, 2025):
        df, funil, sem = universo(t, ponte, cad)
        print(f"\n{t}")
        for etapa, n in funil:
            print(f"  {n:5d}  {etapa}")
        if sem:
            print("  raízes líquidas sem CNPJ:", sem)
