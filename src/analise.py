"""
Análise do TCC, exatamente como fixada em plano/PLANO_PRE_ANALISE.md.

    python src/analise.py

Lê dados/processed/painel_2020_2024.csv e grava em resultados/:
    tab1_funil.csv ... tab8_robustez.csv   tabelas do TCC (e as mesmas em RESULTADOS.md)
    fig1_vot_q.png, fig2_wedge.png, fig3_igov_segmento.png
    RESULTADOS.md                          todas as tabelas + a decisão de cada hipótese
    amostra_regressao.csv                  a amostra usada, já com as variáveis transformadas

Nada aqui escolhe especificação pelo resultado: amostra, controles, winsorização e critérios
de decisão são os do plano de pré-análise (registrado em 30/09/2026).
"""

import math
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from linearmodels.panel import PanelOLS
from scipy import stats

from extracao import RAIZ, TETO_VOTO

PROC = RAIZ / "dados" / "processed"
OUT = RAIZ / "resultados"
CSV = dict(sep=";", decimal=",", encoding="utf-8-sig")

CONTROLES = "TAM + ALAV + CRESC + SEMCTRL + ESTATAL + ESTATAL_IND + PIRAMIDE + NM + N2 + N1"
FE = "C(setor) + C(ano)"
M1 = f"VOT + VOT2 + WEDGE + {CONTROLES} + {FE}"
M2 = f"VOT + VOT2 + WEDGE + IGOVc + WxI + {CONTROLES} + {FE}"
M3 = f"WEDGE + VOT + {CONTROLES} + {FE}"

# Holdings que a CVM classifica como "Sem Setor Principal": setor da operação, pela descrição
# da atividade no FCA (DECISOES_REGRAS.md, regras 37 e 38). As que não têm operação dominante
# ficam num grupo próprio.
HOLDINGS = "Holdings diversificadas"
SETOR_MANUAL = {
    "01.896.779/0001-38": "Comunicação e Informática",  # CSU: processamento de meios de pagamento e contact center
    "06.977.751/0001-49": "Construção Civil, Mat. Constr. e Decoração",  # BR Properties: locação de imóveis, como Multiplan e JHSF
    "29.780.061/0001-09": "Construção Civil, Mat. Constr. e Decoração",  # São Carlos: locação de imóveis
    "09.112.685/0001-32": "Petróleo e Gás",  # OSX: equipamentos e serviços offshore
    "00.359.742/0001-08": HOLDINGS,  # Atom / Fictor
    "09.229.201/0001-30": HOLDINGS,  # GPS
    "33.102.476/0001-92": HOLDINGS,  # Monteiro Aranha
    "42.331.462/0001-31": HOLDINGS,  # Battistella / Embpar
    "92.660.570/0001-26": HOLDINGS,  # Trevisa
    "93.828.986/0001-73": HOLDINGS,  # Cemepe
}


# ----------------------------------------------------------------------------- dados
def setor_fixo(d: pd.DataFrame) -> pd.Series:
    """Um setor por empresa: o último declarado no FCA que não seja "Sem Setor Principal";
    se nunca houve, o mapa manual. Evita que a empresa troque de efeito fixo por mudança de
    cadastro (Iguatemi aparece como Telecomunicações em 2020-2022)."""
    ok = d[~d.setor_agr.fillna("Sem Setor Principal").str.contains("Sem Setor Principal")]
    ultimo = ok.sort_values("ano").groupby("cnpj").setor_agr.last()
    s = d.cnpj.map(SETOR_MANUAL).fillna(d.cnpj.map(ultimo))
    return s.fillna(HOLDINGS)


def winsor(s: pd.Series, lo=0.01, hi=0.99) -> pd.Series:
    a, b = s.quantile([lo, hi])
    return s.clip(a, b)


def carregar():
    d = pd.read_csv(PROC / "painel_2020_2024.csv", **CSV)
    d["alertas"] = d.alertas.fillna("")
    d["setor"] = setor_fixo(d)
    d["principal"] = (d.pl > 0) & (d.ativo_total >= 10e6)
    b = d[d.principal].copy()

    b["VOT"] = b.vot / 100
    b["VOT2"] = b.VOT ** 2
    b["CFR"] = b.cfr_dir / 100
    b["WEDGE"] = np.where(b.semctrl == 1, 0.0, b.wedge_dir / 100)
    b["WEDGE_ULT"] = np.where(b.semctrl == 1, 0.0, b.wedge_ult / 100)
    b["IGOV"] = b.igov
    b["SEMCTRL"], b["ESTATAL"], b["ESTATAL_IND"], b["PIRAMIDE"] = (
        b.semctrl, b.estatal, b.estatal_ind, b.piramide.fillna(0))
    for s in ("NM", "N2", "N1"):
        b[s] = (b.segmento_b3 == s).astype(int)
    b["VM_AT"] = b.valor_mercado / b.ativo_total
    # Brutos, para a robustez (j), e winsorizados (1% e 99%, amostra empilhada), para o resto.
    brutos = {"Q": "q_tobin", "ROA": "roa", "ALAV": "alavancagem", "CRESC": "crescimento", "VMAT": "VM_AT"}
    for novo, col in brutos.items():
        b[novo + "_bruto"] = b[col]
        b[novo] = winsor(b[col])
    b["TAM"] = b.tamanho
    b["MUDANCA"] = b.mudanca_controle_t.fillna(0)
    b["TETO"] = b.cnpj.isin(TETO_VOTO).astype(int)  # robustez (f): as empresas, em todos os anos
    b["IMPUTADO"] = b.preco_imputado.fillna(0)
    b["tipo"] = np.select([b.SEMCTRL == 1, (b.ESTATAL == 1) | (b.ESTATAL_IND == 1)],
                          ["Sem controlador", "Estatal"], "Controle privado")
    # Amostra de regressão: todas as variáveis dos Modelos 1 a 3 preenchidas.
    need = ["Q", "VOT", "WEDGE", "IGOV", "TAM", "ALAV", "CRESC", "setor", "ano"]
    b["na_regressao"] = b[need].notna().all(axis=1)
    return d, b


# ----------------------------------------------------------------------------- estimação
def usadas(formula, df):
    return [c for c in df.columns if re.search(rf"(?<![A-Za-z_]){re.escape(c)}(?![A-Za-z_0-9])", formula)]


def sem_constantes(formula, df):
    """Tira do lado direito os controles que não variam na subamostra (ex.: ESTATAL na amostra
    sem estatais, SEMCTRL na amostra só com controladas), que deixariam a matriz singular."""
    esq, dir_ = formula.split("~")
    termos = [t.strip() for t in dir_.split("+")]
    fica = [t for t in termos if not (t in df.columns and df[t].nunique(dropna=True) <= 1)]
    return esq + "~ " + " + ".join(fica)


def ols(formula, df):
    df = df.dropna(subset=usadas(formula, df))
    formula = sem_constantes(formula, df)
    r = smf.ols(formula, df).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(df.cnpj)[0]})
    r.n_firmas = df.cnpj.nunique()
    r.amostra = df
    return r


def lind_mehlum(r, xl, xh):
    """Teste de U invertido (Lind; Mehlum, 2010): inclinação > 0 em xl e < 0 em xh."""
    b1, b2 = r.params["VOT"], r.params["VOT2"]
    V = r.cov_params().loc[["VOT", "VOT2"], ["VOT", "VOT2"]].values
    gl = r.n_firmas - 1

    def t_incl(x):
        s = b1 + 2 * b2 * x
        se = math.sqrt(V[0, 0] + 4 * x * V[0, 1] + 4 * x * x * V[1, 1])
        return s, s / se

    s_l, t_l = t_incl(xl)
    s_h, t_h = t_incl(xh)
    p = max(1 - stats.t.cdf(t_l, gl), stats.t.cdf(t_h, gl))
    vert = -b1 / (2 * b2) if b2 != 0 else float("nan")
    # Intervalo de Fieller (95%) para o vértice.
    tc = stats.t.ppf(0.975, gl)
    a = 4 * b2 * b2 - 4 * tc * tc * V[1, 1]
    bb = 4 * b1 * b2 - 4 * tc * tc * V[0, 1]
    c = b1 * b1 - tc * tc * V[0, 0]
    disc = bb * bb - 4 * a * c
    fieller = (float("nan"), float("nan"))
    if a > 0 and disc > 0:
        raizes = sorted([(-bb - math.sqrt(disc)) / (2 * a), (-bb + math.sqrt(disc)) / (2 * a)])
        fieller = tuple(raizes)
    return dict(inclinacao_p5=s_l, t_p5=t_l, inclinacao_p95=s_h, t_p95=t_h, p_lm=p, vertice=vert,
                fieller_lo=fieller[0], fieller_hi=fieller[1])


def logit_frac(df, formula=M3):
    df = df.dropna(subset=usadas("IGOV ~ " + formula, df))
    f = sem_constantes("IGOV ~ " + formula, df)
    y, X = df.IGOV, smf.ols(f, df).exog
    nomes = smf.ols(f, df).exog_names
    X = pd.DataFrame(X, columns=nomes, index=df.index)
    r = sm.Logit(y, X).fit(disp=0, cov_type="cluster", cov_kwds={"groups": pd.factorize(df.cnpj)[0]})
    # binárias: mudança de 0 para 1, como no Modelo 5 (src/tipos_controle.py)
    me = r.get_margeff(at="overall", method="dydx", dummy=True).summary_frame()
    r.ame = me
    r.n_firmas = df.cnpj.nunique()
    return r


def fe_firma(df, dep="Q"):
    p = df.set_index(["cnpj", "ano"])
    f = sem_constantes(f"{dep} ~ VOT + VOT2 + WEDGE + {CONTROLES} + EntityEffects + TimeEffects", df)
    return PanelOLS.from_formula(f, p, drop_absorbed=True).fit(
        cov_type="clustered", cluster_entity=True)


# ----------------------------------------------------------------------------- tabelas
def estrelas(p):
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else ""


def tabela_reg(modelos: dict, variaveis: list) -> pd.DataFrame:
    linhas = {}
    for v in variaveis:
        c, e = [], []
        for r in modelos.values():
            if v in r.params.index:
                c.append(f"{r.params[v]:.3f}{estrelas(r.pvalues[v])}")
                e.append(f"({r.bse[v]:.3f})")
            else:
                c.append(""), e.append("")
        linhas[v] = c
        linhas[v + " (ep)"] = e
    t = pd.DataFrame(linhas, index=list(modelos)).T
    t.loc["N"] = [int(r.nobs) for r in modelos.values()]
    t.loc["Empresas"] = [r.n_firmas for r in modelos.values()]
    t.loc["R² ajustado"] = [f"{r.rsquared_adj:.3f}" for r in modelos.values()]
    t.loc["EF setor e ano"] = ["sim"] * len(modelos)
    return t


def descritivas(b):
    vars_ = {"Q": "Q de Tobin", "ROA": "ROA", "VOT": "VOT", "CFR": "CFR direto", "WEDGE": "Wedge direto",
             "WEDGE_ULT": "Wedge pela cadeia", "IGOV": "IGOV", "TAM": "ln(ativo) t−1",
             "ALAV": "Dívida/ativo t−1", "CRESC": "Cresc. receita t−1"}
    linhas = []
    for grupo, g in [("Todas", b)] + list(b.groupby("tipo")):
        for v, nome in vars_.items():
            s = g[v].dropna()
            linhas.append(dict(grupo=grupo, variavel=nome, n=len(s), media=s.mean(), dp=s.std(),
                               p5=s.quantile(.05), mediana=s.median(), p95=s.quantile(.95)))
    return pd.DataFrame(linhas)


def between_within(b):
    linhas = []
    for v in ["Q", "VOT", "WEDGE", "IGOV", "CFR"]:
        s = b[["cnpj", v]].dropna()
        media_firma = s.groupby("cnpj")[v].transform("mean")
        tot, bet, wit = s[v].var(), media_firma.var(), (s[v] - media_firma).var()
        linhas.append(dict(variavel=v, dp_total=math.sqrt(tot), dp_between=math.sqrt(bet),
                           dp_within=math.sqrt(wit), share_within=wit / tot))
    return pd.DataFrame(linhas)


def md(df: pd.DataFrame, floatfmt="{:.3f}") -> str:
    df = df.copy()
    for c in df.columns:
        if pd.api.types.is_float_dtype(df[c]):
            df[c] = df[c].map(lambda x: "" if pd.isna(x) else floatfmt.format(x))
    cols = [str(c) for c in df.columns]
    idx = df.index.name or ""
    s = "| " + " | ".join([idx] + cols) + " |\n|" + "---|" * (len(cols) + 1) + "\n"
    for i, r in df.iterrows():
        s += "| " + " | ".join([str(i)] + [str(x) for x in r.values]) + " |\n"
    return s


# ----------------------------------------------------------------------------- principal
def main(teste=False):
    global OUT
    if teste:
        # Modo de teste do código: embaralha as variáveis dependentes entre as empresas-ano, para
        # depurar o script sem ver nenhum resultado real antes de congelar a base.
        OUT = OUT / "_teste_embaralhado"
    OUT.mkdir(exist_ok=True, parents=True)
    d, b = carregar()
    if teste:
        rng = np.random.default_rng(1)
        for c in ("Q", "Q_bruto", "ROA", "VMAT", "IGOV"):
            b[c] = rng.permutation(b[c].values)
    a = b[b.na_regressao].copy()
    a["IGOVc"] = a.IGOV - a.IGOV.mean()
    a["WxI"] = a.WEDGE * a.IGOVc
    a.drop(columns=["alertas"]).to_csv(OUT / "amostra_regressao.csv", index=False, **CSV)
    rel = ["# Resultados\n",
           "Gerado por `src/analise.py` a partir da base congelada. Especificação fixada em "
           "`plano/PLANO_PRE_ANALISE.md` antes de qualquer regressão.\n"]

    # Tabela 1: funil
    f = pd.read_csv(PROC / "universo_funil.csv", **CSV)
    base = d.groupby("ano").size()
    esp = b.groupby("ano").size()
    reg = a.groupby("ano").size()
    extra = pd.DataFrame({"(−) PL ≤ 0 ou ativo < R$ 10 mi": base - esp, "Especificação principal": esp,
                          "(−) variável do modelo faltante": esp - reg, "Amostra de regressão": reg}).T
    extra.columns = [int(c) for c in extra.columns]
    extra["Total"] = extra.sum(axis=1)
    extra.to_csv(OUT / "tab1_funil_final.csv", **CSV)
    rel += ["## Tabela 1. Da base à amostra de regressão\n", "(O funil completo, do pregão ao FRE, "
            "está em `dados/processed/universo_funil.csv`.)\n", md(extra), "\n"]

    # Tabela 2: descritivas
    t2 = descritivas(a)
    t2.to_csv(OUT / "tab2_descritivas.csv", index=False, **CSV)
    rel += ["## Tabela 2. Estatísticas descritivas (amostra de regressão; Q, ROA, dívida e crescimento "
            "winsorizados a 1%/99%)\n", md(t2.set_index(["grupo", "variavel"]).reset_index(level=0)), "\n"]
    cont = a.groupby("tipo").agg(empresas_ano=("cnpj", "size"), empresas=("cnpj", "nunique"))
    rel += ["Composição da amostra por tipo de controlador:\n", md(cont), "\n"]

    # Tabela 3: Spearman
    cv = ["Q", "ROA", "VOT", "CFR", "WEDGE", "IGOV", "TAM", "ALAV", "CRESC"]
    t3 = a[cv].corr(method="spearman")
    t3.to_csv(OUT / "tab3_spearman.csv", **CSV)
    rel += ["## Tabela 3. Correlações de Spearman\n", md(t3, "{:.2f}"), "\n"]

    # Tabela 4: between/within
    t4 = between_within(a)
    t4.to_csv(OUT / "tab4_between_within.csv", index=False, **CSV)
    rel += ["## Tabela 4. Variação entre empresas (between) e dentro da empresa (within)\n",
            md(t4.set_index("variavel")), "\n"]

    # Modelos 1 e 2
    p5, p95 = a.VOT.quantile([.05, .95])
    r1 = ols("Q ~ " + M1, a)
    lm1 = lind_mehlum(r1, p5, p95)
    r2 = ols("Q ~ " + M2, a)
    lm2 = lind_mehlum(r2, p5, p95)
    vs = ["VOT", "VOT2", "WEDGE", "IGOVc", "WxI", "TAM", "ALAV", "CRESC", "SEMCTRL", "ESTATAL",
          "ESTATAL_IND", "PIRAMIDE", "NM", "N2", "N1", "Intercept"]
    t5 = tabela_reg({"Modelo 1": r1, "Modelo 2": r2}, vs)
    t5.to_csv(OUT / "tab5_6_modelos_1_2.csv", **CSV)
    lmtab = pd.DataFrame({"Modelo 1": lm1, "Modelo 2": lm2}).T
    lmtab.to_csv(OUT / "tab5_lind_mehlum.csv", **CSV)
    rel += ["## Tabelas 5 e 6. Q de Tobin: Modelos 1 (H1, H2) e 2 (H4)\n",
            "MQO empilhado, efeitos fixos de setor e ano, erro-padrão agrupado por empresa entre "
            "parênteses. *** p<0,01; ** p<0,05; * p<0,10. VOT, WEDGE e IGOV em fração (0 a 1).\n",
            md(t5), "\n", f"P5 e P95 de VOT: {p5:.3f} e {p95:.3f}.\n\n",
            "Teste de Lind e Mehlum e vértice (intervalo de Fieller, 95%):\n", md(lmtab), "\n"]

    # Modelo 3
    r3 = logit_frac(a)
    t7 = r3.ame.copy()
    t7.to_csv(OUT / "tab7_modelo3_ame.csv", **CSV)
    t7c = pd.DataFrame({"coef": r3.params, "ep": r3.bse, "p": r3.pvalues})
    t7c = t7c[~t7c.index.str.startswith("C(")]
    rel += ["## Tabela 7. IGOV: Modelo 3 (H3), logit fracionário\n",
            f"N = {int(r3.nobs)}, {r3.n_firmas} empresas. Efeitos marginais médios (dy/dx), "
            "erro-padrão agrupado por empresa:\n",
            md(t7[~t7.index.str.startswith("C(")].iloc[:, :4]), "\n", "Coeficientes (escala logit):\n",
            md(t7c), "\n"]

    # Decisão pelas regras do plano
    ame_w = r3.ame.loc["WEDGE"]
    dec = []
    h1 = (r1.params["VOT2"] < 0 and r1.pvalues["VOT2"] < 0.05 and p5 <= lm1["vertice"] <= p95
          and lm1["p_lm"] < 0.05)
    dec.append(("H1", "U invertido em VOT (Modelo 1)",
                f"b1 = {r1.params['VOT']:.3f} (p = {r1.pvalues['VOT']:.3f}); b2 = {r1.params['VOT2']:.3f} "
                f"(p = {r1.pvalues['VOT2']:.3f}); vértice = {lm1['vertice']:.3f}; "
                f"Lind–Mehlum p = {lm1['p_lm']:.3f}", "confirmada" if h1 else "não confirmada"))
    h2 = r1.params["WEDGE"] < 0 and r1.pvalues["WEDGE"] < 0.05
    ic = r1.conf_int().loc["WEDGE"]
    dec.append(("H2", "wedge → menor Q (Modelo 1)",
                f"b3 = {r1.params['WEDGE']:.3f} (p = {r1.pvalues['WEDGE']:.3f}; IC 95% {ic[0]:.3f} a {ic[1]:.3f})",
                "confirmada" if h2 else "não confirmada"))
    h3 = ame_w["dy/dx"] < 0 and ame_w["Pr(>|z|)"] < 0.05
    dec.append(("H3", "wedge → pior governança (Modelo 3)",
                f"EMM do wedge = {ame_w['dy/dx']:.3f} (p = {ame_w['Pr(>|z|)']:.3f}; IC 95% "
                f"{ame_w['Conf. Int. Low']:.3f} a {ame_w['Cont. Int. Hi.']:.3f})",
                "confirmada" if h3 else "não confirmada"))
    b4ok = r2.params["IGOVc"] > 0 and r2.pvalues["IGOVc"] < 0.05
    b5ok = r2.params["WxI"] > 0 and r2.pvalues["WxI"] < 0.05
    dec.append(("H4", "governança → maior Q e menor dano do wedge (Modelo 2)",
                f"b4 = {r2.params['IGOVc']:.3f} (p = {r2.pvalues['IGOVc']:.3f}); "
                f"b5 = {r2.params['WxI']:.3f} (p = {r2.pvalues['WxI']:.3f})",
                "confirmada" if b4ok and b5ok else
                ("confirmada só a parte governança → valor" if b4ok else "não confirmada")))
    tdec = pd.DataFrame(dec, columns=["Hipótese", "Enunciado", "Estimativa", "Decisão pelo plano"]).set_index("Hipótese")
    tdec.to_csv(OUT / "decisao_hipoteses.csv", **CSV)
    rel += ["## Decisão sobre as hipóteses (critérios do plano de pré-análise)\n", md(tdec), "\n"]

    # Tabela 8: robustez
    amostras = {
        "principal": (a, "Q", "WEDGE"),
        "a) ROA": (a, "ROA", "WEDGE"),
        "b) sem estatais": (a[(a.ESTATAL == 0) & (a.ESTATAL_IND == 0)], "Q", "WEDGE"),
        "c) só com controlador": (a[a.SEMCTRL == 0], "Q", "WEDGE"),
        "e) sem mudança de controle": (a[a.MUDANCA == 0], "Q", "WEDGE"),
        "f) sem teto de voto": (a[a.TETO == 0], "Q", "WEDGE"),
        "g) sem preço imputado": (a[a.IMPUTADO == 0], "Q", "WEDGE"),
        "h) wedge pela cadeia": (a.assign(WEDGE=a.WEDGE_ULT, WxI=a.WEDGE_ULT * a.IGOVc), "Q", "WEDGE"),
        "i) VM/ativo": (a, "VMAT", "WEDGE"),
        "j) sem winsorização": (a.assign(Q=a.Q_bruto, ALAV=a.ALAV_bruto, CRESC=a.CRESC_bruto), "Q", "WEDGE"),
    }
    linhas = []
    for nome, (df, dep, _) in amostras.items():
        ra = ols(f"{dep} ~ " + M1, df)
        rb = ols(f"{dep} ~ " + M2, df)
        lm = lind_mehlum(ra, p5, p95)
        lin = dict(variacao=nome, N=int(ra.nobs), empresas=ra.n_firmas,
                   b1_VOT=ra.params["VOT"], b2_VOT2=ra.params["VOT2"], p_b2=ra.pvalues["VOT2"],
                   vertice=lm["vertice"], p_lind_mehlum=lm["p_lm"],
                   b3_WEDGE=ra.params["WEDGE"], p_b3=ra.pvalues["WEDGE"],
                   b4_IGOV=rb.params["IGOVc"], p_b4=rb.pvalues["IGOVc"],
                   b5_WxI=rb.params["WxI"], p_b5=rb.pvalues["WxI"])
        if dep == "Q":  # (a) e (i) só mudam a variável dependente do Q; o Modelo 3 seria o mesmo
            r3v = logit_frac(df)
            lin.update(ame_WEDGE_igov=r3v.ame.loc["WEDGE", "dy/dx"], p_ame=r3v.ame.loc["WEDGE", "Pr(>|z|)"])
        linhas.append(lin)
    rfe = fe_firma(a)
    linhas.insert(4, dict(variacao="d) EF de firma", N=int(rfe.nobs), empresas=int(rfe.entity_info.total),
                          b1_VOT=rfe.params["VOT"], b2_VOT2=rfe.params["VOT2"], p_b2=rfe.pvalues["VOT2"],
                          vertice=-rfe.params["VOT"] / (2 * rfe.params["VOT2"]), p_lind_mehlum=float("nan"),
                          b3_WEDGE=rfe.params["WEDGE"], p_b3=rfe.pvalues["WEDGE"]))
    t8 = pd.DataFrame(linhas).set_index("variacao")
    t8.to_csv(OUT / "tab8_robustez.csv", **CSV)
    rel += ["## Tabela 8. Robustez\n", "Coeficientes dos Modelos 1 (b1, b2, b3) e 2 (b4, b5) e efeito "
            "marginal médio do wedge no Modelo 3, em cada variação prevista no plano. Mesmos controles "
            "e efeitos fixos; em (d), efeitos fixos de firma e de ano no lugar de setor e ano.\n",
            md(t8), "\n"]

    # Figuras
    figuras(a, r1)
    rel += ["## Figuras\n", "![VOT × Q](fig1_vot_q.png)\n\n![Wedge](fig2_wedge.png)\n\n"
            "![IGOV por segmento](fig3_igov_segmento.png)\n"]
    (OUT / "RESULTADOS.md").write_text("".join(rel), encoding="utf-8")
    print(tdec.to_string())
    print(t8.round(3).to_string())


def virgula(ax, eixos="xy"):
    """Números dos eixos com vírgula decimal, como no texto."""
    f = matplotlib.ticker.FuncFormatter(lambda x, _: f"{x:g}".replace(".", ",").replace("-", "−"))
    for e in eixos:
        getattr(ax, f"{e}axis").set_major_formatter(f)


def figuras(a, r1):
    # 1. VOT × Q, com a curva do Modelo 1 (demais variáveis na média da amostra)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    # mesmas cores da Figura 4 (src/tipos_controle.py); paleta conferida para daltonismo
    cor = {"Controle privado": "#2a78d6", "Estatal": "#eb6834", "Sem controlador": "#1baf7a"}
    for t, g in a.groupby("tipo"):
        ax.scatter(g.VOT, g.Q, s=9, alpha=.45, label=t, color=cor[t])
    x = np.linspace(a.VOT.quantile(.01), a.VOT.max(), 100)
    base = a.drop(columns=["VOT", "VOT2"]).iloc[[0] * len(x)].copy()
    for c in ["WEDGE", "TAM", "ALAV", "CRESC", "SEMCTRL", "ESTATAL", "ESTATAL_IND", "PIRAMIDE", "NM", "N2", "N1"]:
        base[c] = a[c].mean()
    base["VOT"], base["VOT2"] = x, x ** 2
    moda = lambda s: s.mode().iloc[0]
    base["setor"], base["ano"] = moda(a.setor), moda(a.ano)
    y = r1.predict(base)
    y = y - y.mean() + a.Q.mean()
    ax.plot(x, y.values, color="black", lw=2, label="Modelo 1 (demais variáveis na média)")
    ax.set_xlabel("VOT: fração das ações ON do bloco controlador")
    ax.set_ylabel("Q de Tobin (winsorizado)")
    ax.legend(fontsize=8, frameon=False)
    virgula(ax)
    fig.tight_layout()
    fig.savefig(OUT / "fig1_vot_q.png", dpi=150)
    plt.close(fig)

    # 2. Distribuição do wedge (empresas com controlador)
    fig, ax = plt.subplots(figsize=(7, 4))
    c = a[a.SEMCTRL == 0]
    ax.hist([c.WEDGE, c.WEDGE_ULT], bins=30, label=["direto", "pela cadeia"], color=["#1f77b4", "#ff7f0e"], alpha=.8)
    ax.set_xlabel("Wedge (VOT − CFR), em fração")
    ax.set_ylabel("Empresas-ano")
    ax.legend(frameon=False)
    virgula(ax)
    fig.tight_layout()
    fig.savefig(OUT / "fig2_wedge.png", dpi=150)
    plt.close(fig)

    # 3. IGOV por segmento de listagem
    fig, ax = plt.subplots(figsize=(7, 4))
    ordem = ["Básico", "MA", "N1", "N2", "NM"]
    dados = [a[a.segmento_b3 == s].IGOV.dropna() for s in ordem]
    ax.boxplot(dados, tick_labels=[f"{s}\n(n={len(x)})" for s, x in zip(ordem, dados)])
    ax.set_ylabel("IGOV (aderência ao Código)")
    virgula(ax, "y")
    fig.tight_layout()
    fig.savefig(OUT / "fig3_igov_segmento.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    import sys
    main(teste="--teste" in sys.argv)
