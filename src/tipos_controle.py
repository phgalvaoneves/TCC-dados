"""
Valor e governança por tipo de controlador (H5 a H7), como fixado no adendo de 01/10/2026 do plano de
pré-análise (plano/PLANO_PRE_ANALISE.md, seção 8, registrado em 01/10/2026).

    python src/tipos_controle.py

Usa a mesma base congelada e a mesma amostra de regressão de src/analise.py. Grava em resultados/:
    TIPOS_CONTROLE.md                       todas as tabelas + a decisão de H5 a H7
    tab9_grupos_descritivas.csv             descritivas por grupo
    tab10_modelo4.csv, tab11_modelo5.csv    Modelos 4a, 4b e 5
    tab12_capitulos.csv                     IGOV por capítulo do Código, por grupo
    tab13_robustez_tipos.csv                robustez R1 a R8 (tab13b: pareamento R9)
    tab14_poucos_grupos.csv                 bootstrap por empresa (wild cluster) das estimativas com poucas estatais
    igov_capitulos.csv                      nota de cada capítulo por empresa-ano
    fig4_tipos.png                          Q e IGOV por grupo
"""

import itertools

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import patsy
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats

from analise import CSV, FE, OUT, carregar, estrelas, md, ols, sem_constantes, usadas, virgula
from extracao import ITENS_FORA_IGOV, PONTOS, ler, ultima_versao

GRUPOS = "SEMCTRL + ESTATAL + ESTATAL_IND"
SEGMENTOS = " + NM + N2 + N1"
CTRL = "TAM + ALAV + CRESC"
# Grupos do plano (seção 8), mutuamente exclusivos. "Estatal" é só ESTATAL = 1; as estatais indiretas
# (ESTATAL_IND = 1, duas empresas) ficam num grupo à parte. A coluna "tipo" de analise.py, usada na
# Tabela 2 do texto, junta as duas e não serve aqui.
ORDEM = ["Controle privado", "Sem controlador", "Estatal", "Estatal indireta"]
COR = {"Controle privado": "#2a78d6", "Estatal": "#eb6834", "Sem controlador": "#1baf7a"}
WEBB = np.array([-np.sqrt(1.5), -1, -np.sqrt(.5), np.sqrt(.5), 1, np.sqrt(1.5)])
CAPITULOS = {"1": "1 Acionistas", "2": "2 Conselho de administração", "3": "3 Diretoria",
             "4": "4 Fiscalização e controle", "5": "5 Ética e conflito de interesses"}


def formulas(grupos=GRUPOS, est="ESTATAL", segmentos=True):
    seg = SEGMENTOS if segmentos else ""
    m4a = f"{grupos} + {CTRL}{seg} + {FE}"
    m4b = f"{grupos} + IGOVc + SxI + ExI + {CTRL}{seg} + {FE}"
    return m4a, m4b


def preparar(df, est="ESTATAL"):
    df = df.copy()
    df["SxI"] = df.SEMCTRL * df.IGOVc
    df["ExI"] = df[est] * df.IGOVc
    return df


def logit_grupos(df, formula):
    """Logit fracionário do IGOV; efeito marginal médio das dummies como mudança discreta de 0 para 1."""
    df = df.dropna(subset=usadas("IGOV ~ " + formula, df))
    f = sem_constantes("IGOV ~ " + formula, df)
    mod = smf.ols(f, df)
    X = pd.DataFrame(mod.exog, columns=mod.exog_names, index=df.index)
    r = sm.Logit(df.IGOV, X).fit(disp=0, cov_type="cluster", cov_kwds={"groups": pd.factorize(df.cnpj)[0]})
    r.ame = r.get_margeff(at="overall", method="dydx", dummy=True).summary_frame()
    r.n_firmas = df.cnpj.nunique()
    r.nobs_ = len(df)
    return r


def inclinacoes(r):
    """Inclinação do IGOV em cada grupo no Modelo 4b: d1, d1 + d2, d1 + d3."""
    linhas = []
    for nome, h in [("Controle privado", "IGOVc = 0"), ("Sem controlador", "IGOVc + SxI = 0"),
                    ("Estatal", "IGOVc + ExI = 0")]:
        t = r.t_test(h)
        ic = t.conf_int()[0]
        linhas.append(dict(grupo=nome, inclinacao=float(t.effect[0]), ep=float(t.sd[0][0]),
                           p=float(t.pvalue), ic_inf=ic[0], ic_sup=ic[1]))
    return pd.DataFrame(linhas).set_index("grupo")


def igov_capitulos(a):
    """Nota de cada capítulo do Código, com a mesma regra e os mesmos itens excluídos do IGOV."""
    linhas = []
    for t, g in a.groupby("ano"):
        ix, pr = ler("CGVN", int(t)), ler("CGVN", int(t), "praticas")
        pr = pr[pr.CNPJ_Companhia.isin(g.cnpj) & ~pr.ID_Item.isin(ITENS_FORA_IGOV)
                & pr.Pratica_Adotada.isin(PONTOS)]
        for cnpj in g.cnpj.unique():
            d = ultima_versao(ix[ix.CNPJ_Companhia == cnpj], "CNPJ_Companhia", "Versao")
            if d.empty:
                continue
            p = pr[(pr.CNPJ_Companhia == cnpj) & (pr.ID_Documento == d.iloc[0].ID_Documento)]
            pontos = p.Pratica_Adotada.map(PONTOS)
            notas = pontos.groupby(p.ID_Item.str.split(".").str[0]).mean()
            linhas.append({"cnpj": cnpj, "ano": t, "igov_conferencia": pontos.mean(),
                           **{f"CAP{k}": v for k, v in notas.items()}})
    return pd.DataFrame(linhas)


def pareamento(a, grupo, devolver_pares=False):
    """Cada empresa-ano do grupo com a de controle privado do mesmo ano e setor mais próxima em
    ln(ativo) t−1, com reposição, distância máxima de 1,0."""
    trat, ctrl = a[a[grupo] == 1], a[a.tipo == "Controle privado"]
    pares = []
    for _, r in trat.iterrows():
        c = ctrl[(ctrl.ano == r.ano) & (ctrl.setor == r.setor)]
        if c.empty:
            continue
        dist = (c.TAM - r.TAM).abs()
        j = dist.idxmin()
        if dist[j] > 1.0:
            continue
        pares.append(dict(cnpj=r.cnpj, ano=r.ano, empresa=r.nome, par=c.at[j, "nome"], setor=r.setor,
                          dQ=r.Q - c.at[j, "Q"], dIGOV=r.IGOV - c.at[j, "IGOV"]))
    p = pd.DataFrame(pares)
    if devolver_pares:
        return p
    out = dict(tratadas=len(trat), pareadas=len(p), sem_par=len(trat) - len(p), empresas=p.cnpj.nunique())
    for v in ["dQ", "dIGOV"]:
        m = smf.ols(f"{v} ~ 1", p).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(p.cnpj)[0]})
        out.update({v: m.params.iloc[0], f"ep_{v}": m.bse.iloc[0], f"p_{v}": m.pvalues.iloc[0]})
    return out


def _t_cluster(y, X, XtXi, k_vec, g, G):
    """Estimativa e erro agrupado (mesma correção do statsmodels) de a'b, com a = k_vec."""
    b = XtXi @ (X.T @ y)
    u = y - X @ b
    c = X @ (XtXi @ k_vec)
    s = np.bincount(g, weights=c * u, minlength=G)
    n, k = X.shape
    return k_vec @ b, np.sqrt(G / (G - 1) * (n - 1) / (n - k) * (s ** 2).sum())


def wild_cluster(df, formula, var, grupo, B=9999, semente=20261001):
    """Wild cluster bootstrap (pesos de Webb, agrupado por empresa) do coeficiente `var`:
    restrito (WCR, impõe o nulo) e não restrito (WCU). Com poucos grupos tratados, o WCR tende a
    ser conservador e o WCU a rejeitar demais (MacKinnon & Webb, 2018); reportam-se os dois."""
    df = df.dropna(subset=usadas(formula, df))
    formula = sem_constantes(formula, df)
    y, X = patsy.dmatrices(formula, df, return_type="dataframe")
    nomes = list(X.columns)
    y, X = y.values.ravel(), X.values
    g = pd.factorize(df.cnpj)[0]
    G = g.max() + 1
    k = nomes.index(var)
    e = np.zeros(X.shape[1]); e[k] = 1
    XtXi = np.linalg.pinv(X.T @ X)
    b0, se0 = _t_cluster(y, X, XtXi, e, g, G)
    t0 = b0 / se0
    Xr = np.delete(X, k, axis=1)
    br = np.linalg.lstsq(Xr, y, rcond=None)[0]
    ajustr, ur = Xr @ br, y - Xr @ br
    bu = XtXi @ (X.T @ y)
    ajustu, uu = X @ bu, y - X @ bu
    rng = np.random.default_rng(semente)
    tr, tu = np.empty(B), np.empty(B)
    for i in range(B):
        w = rng.choice(WEBB, G)[g]
        bb, ss = _t_cluster(ajustr + ur * w, X, XtXi, e, g, G)
        tr[i] = bb / ss
        bb, ss = _t_cluster(ajustu + uu * w, X, XtXi, e, g, G)
        tu[i] = (bb - b0) / ss
    return dict(coef=b0, ep=se0, p_normal=2 * (1 - stats.norm.cdf(abs(t0))),
                p_wcr=np.mean(np.abs(tr) >= abs(t0)), p_wcu=np.mean(np.abs(tu) >= abs(t0)),
                empresas_do_grupo=df.loc[df[grupo] == 1, "cnpj"].nunique(), empresas=G)


def wild_media(d, grupos, B=9999, semente=20261001):
    """Bootstrap restrito da média de diferenças agrupadas (R9). Com até 12 grupos, enumera todas
    as combinações de sinais (Rademacher); acima disso, usa pesos de Webb."""
    d, g = np.asarray(d, float), pd.factorize(grupos)[0]
    G = g.max() + 1
    X, e = np.ones((len(d), 1)), np.array([1.0])
    XtXi = np.array([[1 / len(d)]])
    m0, s0 = _t_cluster(d, X, XtXi, e, g, G)
    t0 = m0 / s0
    if G <= 12:
        ws = np.array(list(itertools.product([-1, 1], repeat=G)))
    else:
        ws = np.random.default_rng(semente).choice(WEBB, (B, G))
    tb = np.array([np.divide(*_t_cluster(d * w[g], X, XtXi, e, g, G)) for w in ws])
    return dict(media=m0, ep=s0, p_wcr=np.mean(np.abs(tb) >= abs(t0)), grupos=G,
                metodo="enumeração Rademacher" if G <= 12 else f"Webb, B = {B}")


def coef(r, v):
    return (r.params[v], r.pvalues[v]) if v in r.params else (float("nan"), float("nan"))


def ame(r, v):
    return (r.ame.loc[v, "dy/dx"], r.ame.loc[v, "Pr(>|z|)"]) if v in r.ame.index else (float("nan"),) * 2


def descritivas_grupo(a):
    linhas = []
    for nome in ["Todas"] + ORDEM:
        g = a if nome == "Todas" else a[a.grupo == nome]
        linhas.append({"grupo": nome, "empresas-ano": len(g), "empresas": g.cnpj.nunique(),
                       "Q média": g.Q.mean(), "Q mediana": g.Q.median(), "ROA média": g.ROA.mean(),
                       "IGOV média": g.IGOV.mean(), "IGOV mediana": g.IGOV.median(),
                       "ln(ativo) média": g.TAM.mean(), "% Novo Mercado": g.NM.mean() * 100,
                       "% N1 ou N2": (g.N1 + g.N2).mean() * 100,
                       "VOT média": g.VOT.mean()})
    return pd.DataFrame(linhas).set_index("grupo")


def tabela(modelos, variaveis):
    linhas = {}
    for v in variaveis:
        linhas[v] = [f"{r.params[v]:.3f}{estrelas(r.pvalues[v])}" if v in r.params else "" for r in modelos.values()]
        linhas[v + " (ep)"] = [f"({r.bse[v]:.3f})" if v in r.params else "" for r in modelos.values()]
    t = pd.DataFrame(linhas, index=list(modelos)).T
    t.loc["N"] = [int(r.nobs) for r in modelos.values()]
    t.loc["Empresas"] = [r.n_firmas for r in modelos.values()]
    t.loc["R² ajustado"] = [f"{r.rsquared_adj:.3f}" for r in modelos.values()]
    return t


def figura(a):
    fig, axs = plt.subplots(1, 2, figsize=(9, 4))
    for ax, v, rotulo in [(axs[0], "Q", "Q de Tobin (winsorizado)"), (axs[1], "IGOV", "IGOV (aderência ao Código)")]:
        grupos = ORDEM[:3]  # as 7 empresas-ano de estatais indiretas ficam fora (nota da figura)
        dados = [a.loc[a.grupo == g, v].dropna() for g in grupos]
        bp = ax.boxplot(dados, patch_artist=True, widths=.55,
                        tick_labels=[f"{g}\n(n = {len(x)})" for g, x in zip(grupos, dados)],
                        medianprops=dict(color="#0b0b0b", lw=1.5), flierprops=dict(marker="o", ms=3, alpha=.4))
        for caixa, g in zip(bp["boxes"], grupos):
            caixa.set(facecolor=COR[g], alpha=.75, edgecolor="#52514e")
        ax.set_ylabel(rotulo)
        virgula(ax, "y")
        ax.grid(axis="y", color="#e5e4df", lw=.6)
        ax.set_axisbelow(True)
        for lado in ("top", "right"):
            ax.spines[lado].set_visible(False)
        ax.tick_params(axis="x", labelsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "fig4_tipos.png", dpi=150)
    plt.close(fig)


def main():
    _, b = carregar()
    a = b[b.na_regressao].copy()
    a["IGOVc"] = a.IGOV - a.IGOV.mean()
    a["ESTATAL_T"] = ((a.ESTATAL == 1) | (a.ESTATAL_IND == 1)).astype(int)
    a = preparar(a)
    a["grupo"] = np.select([a.SEMCTRL == 1, a.ESTATAL == 1, a.ESTATAL_IND == 1], ORDEM[1:], ORDEM[0])
    # Inclinação do IGOV nas estatais como coeficiente próprio (mesmo modelo 4b, outra parametrização)
    a["IGOV_E"] = a.IGOVc * a.ESTATAL
    a["IGOV_NE"] = a.IGOVc * (1 - a.ESTATAL)
    m4a, m4b = formulas()

    # Modelos principais
    r4a, r4b = ols("Q ~ " + m4a, a), ols("Q ~ " + m4b, a)
    r5 = logit_grupos(a, m4a)
    t10 = tabela({"Modelo 4a (H5)": r4a, "Modelo 4b (H7)": r4b},
                 ["SEMCTRL", "ESTATAL", "ESTATAL_IND", "IGOVc", "SxI", "ExI", "TAM", "ALAV", "CRESC",
                  "NM", "N2", "N1"])
    incl = inclinacoes(r4b)
    t11 = r5.ame[["dy/dx", "Std. Err.", "Pr(>|z|)", "Conf. Int. Low", "Cont. Int. Hi."]].loc[
        ["SEMCTRL", "ESTATAL", "ESTATAL_IND", "TAM", "ALAV", "CRESC", "NM", "N2", "N1"]]
    ic4a, ic4b = r4a.conf_int(), r4b.conf_int()

    # Decisão
    g1, p1 = coef(r4a, "SEMCTRL")
    g2, p2 = coef(r4a, "ESTATAL")
    e1, q1 = ame(r5, "SEMCTRL")
    e2, q2 = ame(r5, "ESTATAL")
    d2, s2 = coef(r4b, "SxI")
    d3, s3 = coef(r4b, "ExI")
    ic5 = r5.ame.loc[["SEMCTRL", "ESTATAL"], ["Conf. Int. Low", "Cont. Int. Hi."]]

    def decide(est, p, sinal):
        if (est * sinal > 0) and p < 0.05:
            return "Confirmada"
        return "Não confirmada (sinal oposto)" if est * sinal < 0 else "Não confirmada"

    dec = [
        ("H5a", "Sem controlador → menor Q", f"g1 = {g1:+.3f} (p = {p1:.3f}; IC {ic4a.loc['SEMCTRL', 0]:.3f} a {ic4a.loc['SEMCTRL', 1]:.3f})", decide(g1, p1, -1)),
        ("H5b", "Estatal → menor Q", f"g2 = {g2:+.3f} (p = {p2:.3f}; IC {ic4a.loc['ESTATAL', 0]:.3f} a {ic4a.loc['ESTATAL', 1]:.3f})", decide(g2, p2, -1)),
        ("H6a", "Sem controlador → maior IGOV", f"EMM = {e1:+.3f} (p = {q1:.3f}; IC {ic5.iloc[0, 0]:.3f} a {ic5.iloc[0, 1]:.3f})", decide(e1, q1, +1)),
        ("H6b", "Estatal → maior IGOV", f"EMM = {e2:+.3f} (p = {q2:.3f}; IC {ic5.iloc[1, 0]:.3f} a {ic5.iloc[1, 1]:.3f})", decide(e2, q2, +1)),
        ("H7a", "IGOV × Q mais forte sem controlador", f"d2 = {d2:+.3f} (p = {s2:.3f}; IC {ic4b.loc['SxI', 0]:.3f} a {ic4b.loc['SxI', 1]:.3f})", decide(d2, s2, +1)),
        ("H7b", "IGOV × Q mais forte nas estatais", f"d3 = {d3:+.3f} (p = {s3:.3f}; IC {ic4b.loc['ExI', 0]:.3f} a {ic4b.loc['ExI', 1]:.3f})", decide(d3, s3, +1)),
    ]
    tdec = pd.DataFrame(dec, columns=["Hipótese", "Enunciado", "Estimativa", "Decisão pelo plano"]).set_index("Hipótese")

    # Descritivas e capítulos do Código
    t9 = descritivas_grupo(a)
    caps = igov_capitulos(a)
    caps.to_csv(OUT / "igov_capitulos.csv", index=False, **CSV)
    ac = a.merge(caps, on=["cnpj", "ano"], how="left")
    dif_igov = (ac.igov_conferencia - ac.IGOV).abs().max()
    linhas = []
    for k, nome in list(CAPITULOS.items()) + [("IGOV", "IGOV total")]:
        col = "IGOV" if k == "IGOV" else f"CAP{k}"
        lin = {"capítulo": nome}
        for g in ORDEM:
            lin[f"média: {g}"] = ac.loc[ac.grupo == g, col].mean()
        rr = ols(f"{col} ~ {GRUPOS} + C(ano)", ac)
        for v, rot in [("SEMCTRL", "sem controlador"), ("ESTATAL", "estatal"), ("ESTATAL_IND", "estatal indireta")]:
            lin[f"dif. {rot}"] = rr.params[v]
            lin[f"p {rot}"] = rr.pvalues[v]
        lin["empresas-ano"] = int(ac[col].notna().sum())
        linhas.append(lin)
    t12 = pd.DataFrame(linhas).set_index("capítulo")

    # Robustez R1 a R9
    estrita = a[(a.SEMCTRL == 0) | ((a.VOT < 0.20) & (a.TETO == 0))]
    bruto = a.assign(Q=a.Q_bruto, ALAV=a.ALAV_bruto, CRESC=a.CRESC_bruto)
    m4a_t, m4b_t = formulas("SEMCTRL + ESTATAL_T")
    m4a_s, m4b_s = formulas(segmentos=False)
    variacoes = [
        ("Principal", a, "Q", m4a, m4b, True, "ESTATAL"),
        ("R1 ROA", a, "ROA", m4a, m4b, False, "ESTATAL"),
        ("R2 VM/ativo", a, "VMAT", m4a, m4b, False, "ESTATAL"),
        ("R3 Sem controlador estrito", estrita, "Q", m4a, m4b, True, "ESTATAL"),
        ("R4 Sem teto de voto", a[a.TETO == 0], "Q", m4a, m4b, True, "ESTATAL"),
        ("R5 Sem mudança de controle", a[a.MUDANCA == 0], "Q", m4a, m4b, True, "ESTATAL"),
        ("R6 Estatais diretas e indiretas", preparar(a, "ESTATAL_T"), "Q", m4a_t, m4b_t, True, "ESTATAL_T"),
        ("R7 Sem winsorização", bruto, "Q", m4a, m4b, False, "ESTATAL"),
        ("R8 Sem dummies de segmento", a, "Q", m4a_s, m4b_s, True, "ESTATAL"),
    ]
    rob = []
    for nome, df, dep, fa, fb, com5, est in variacoes:
        ra, rb = ols(f"{dep} ~ " + fa, df), ols(f"{dep} ~ " + fb, df)
        lin = dict(variacao=nome, N=int(ra.nobs), empresas=ra.n_firmas,
                   sem_controlador=int(df.SEMCTRL.sum()), estatais=int(df[est].sum()))
        lin["g1_SEMCTRL"], lin["p_g1"] = coef(ra, "SEMCTRL")
        lin["g2_ESTATAL"], lin["p_g2"] = coef(ra, est)
        lin["d2_SxI"], lin["p_d2"] = coef(rb, "SxI")
        lin["d3_ExI"], lin["p_d3"] = coef(rb, "ExI")
        if com5:
            r5v = logit_grupos(df, fa)
            lin["EMM_SEMCTRL"], lin["p_EMM_S"] = ame(r5v, "SEMCTRL")
            lin["EMM_ESTATAL"], lin["p_EMM_E"] = ame(r5v, est)
        rob.append(lin)
    t13 = pd.DataFrame(rob).set_index("variacao")
    t13b = pd.DataFrame([dict(grupo="Sem controlador", **pareamento(a, "SEMCTRL")),
                         dict(grupo="Estatal", **pareamento(a, "ESTATAL"))]).set_index("grupo")

    # Inferência com poucas empresas tratadas (bootstrap por empresa); não muda a regra de decisão do plano
    m4b_e = f"{GRUPOS} + IGOV_NE + SxI + IGOV_E + {CTRL}{SEGMENTOS} + {FE}"
    boot = []
    for rot, f, v, gr in [("H5a: SEMCTRL (4a)", m4a, "SEMCTRL", "SEMCTRL"),
                          ("H5b: ESTATAL (4a)", m4a, "ESTATAL", "ESTATAL"),
                          ("H7a: SEMCTRL × IGOVc (4b)", m4b, "SxI", "SEMCTRL"),
                          ("H7b: ESTATAL × IGOVc (4b)", m4b, "ExI", "ESTATAL"),
                          ("Inclinação do IGOVc nas estatais (4b)", m4b_e, "IGOV_E", "ESTATAL")]:
        boot.append(dict(estimativa=rot, **wild_cluster(a, "Q ~ " + f, v, gr)))
    t14 = pd.DataFrame(boot).set_index("estimativa")
    pares = {}
    for grupo in ["SEMCTRL", "ESTATAL"]:
        pares[grupo] = pareamento(a, grupo, devolver_pares=True)
    pares["ESTATAL"].to_csv(OUT / "tab14c_pares_estatais.csv", index=False, **CSV)
    # Pareamento das estatais sem os pares de saneamento com gás (Copasa e Sanepar × Comgás): o setor da
    # CVM junta água e gás. Cálculo feito depois dos resultados, para descrever a sensibilidade de R9.
    pe = pares["ESTATAL"]
    sem_gas = pe[~pe.par.str.contains("COMGAS")]
    m_sg = smf.ols("dQ ~ 1", sem_gas).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(sem_gas.cnpj)[0]})
    sens_r9 = (f"Pareamento das estatais sem os {len(pe) - len(sem_gas)} pares com a Comgás: "
               f"{len(sem_gas)} empresas-ano de {sem_gas.cnpj.nunique()} empresas, diferença média de Q = "
               f"{m_sg.params.iloc[0]:.3f} (ep {m_sg.bse.iloc[0]:.3f}; p = {m_sg.pvalues.iloc[0]:.3f}).")
    # H5b tirando uma estatal por vez
    loo = []
    for cnpj, nome in a.loc[a.ESTATAL == 1].groupby("cnpj").nome.first().items():
        r = ols("Q ~ " + m4a, a[a.cnpj != cnpj])
        loo.append(dict(sem=nome, g2_ESTATAL=r.params["ESTATAL"], p=r.pvalues["ESTATAL"]))
    t14d = pd.DataFrame(loo).set_index("sem").sort_values("g2_ESTATAL")
    t14d.to_csv(OUT / "tab14d_estatais_uma_a_uma.csv", **CSV)
    t14b = pd.DataFrame([dict(grupo=gr, variavel=v, **wild_media(p[v], p.cnpj))
                         for gr, p in pares.items() for v in ["dQ", "dIGOV"]]).set_index(["grupo", "variavel"])

    # Gravação
    t9.to_csv(OUT / "tab9_grupos_descritivas.csv", **CSV)
    t10.to_csv(OUT / "tab10_modelo4.csv", **CSV)
    t11.to_csv(OUT / "tab11_modelo5.csv", **CSV)
    t12.to_csv(OUT / "tab12_capitulos.csv", **CSV)
    t13.to_csv(OUT / "tab13_robustez_tipos.csv", **CSV)
    t13b.to_csv(OUT / "tab13b_pareamento.csv", **CSV)
    t14.to_csv(OUT / "tab14_poucos_grupos.csv", **CSV)
    t14b.to_csv(OUT / "tab14b_poucos_grupos_pareamento.csv", **CSV)
    figura(a)

    ic_txt = lambda r: "\n".join(f"- {v}: {r.params[v]:.3f} (IC 95% {r.conf_int().loc[v, 0]:.3f} a "
                                 f"{r.conf_int().loc[v, 1]:.3f}; p = {r.pvalues[v]:.3f})"
                                 for v in ["SEMCTRL", "ESTATAL", "ESTATAL_IND", "IGOVc", "SxI", "ExI"]
                                 if v in r.params)
    rel = ["# Valor e governança por tipo de controlador (H5 a H7)\n\n",
           "Plano: `plano/PLANO_PRE_ANALISE.md`, seção 8 (registrado em 01/10/2026). Mesma amostra de regressão de "
           f"`src/analise.py`: N = {len(a)}, {a.cnpj.nunique()} empresas. Referência: controle privado.\n\n",
           "## Decisão sobre as hipóteses\n", md(tdec), "\n",
           "## Descritivas por grupo\n", md(t9), "\n",
           "## Modelos 4a e 4b (Q; MQO, EF de setor e ano, erro agrupado por empresa)\n", md(t10),
           "\nIntervalos de 95%, Modelo 4a:\n", ic_txt(r4a), "\n\nModelo 4b:\n", ic_txt(r4b), "\n\n",
           "Inclinação do IGOVc em cada grupo (Modelo 4b):\n\n", md(incl), "\n",
           f"## Modelo 5 (IGOV; logit fracionário; efeitos marginais médios, dummies em mudança discreta)\n"
           f"N = {r5.nobs_}, {r5.n_firmas} empresas.\n\n", md(t11), "\n",
           "## IGOV por capítulo do Código, por grupo (descritiva)\n",
           f"Diferença em relação ao controle privado por MQO com EF de ano e erro agrupado por empresa. "
           f"Conferência: maior diferença entre o IGOV recalculado e o da base = {dif_igov:.2e}.\n\n", md(t12), "\n",
           "## Robustez R1 a R8\n", md(t13), "\n",
           "Notas: em R2, o valor de mercado ÷ ativo é winsorizado no 1º e no 99º percentil, como na robustez (i) "
           "dos Modelos 1 e 2 (a lista de winsorização da seção 1 do plano não o menciona). Em R5, as 5 empresas-ano "
           "sem o indicador de mudança de controle (quatro estreias na bolsa em t, com propriedade do FRE de t, e a "
           "PRIO 2023) contam como sem mudança. Em R3, ficam só as empresas-ano sem controlador cujo maior bloco tem "
           "menos de 20% das ON, sem teto de voto.\n\n",
           "## R9: pareamento por ano, setor e ln(ativo) t−1\n", md(t13b), "\n",
           "## Inferência com poucas empresas tratadas (wild cluster bootstrap por empresa, pesos de Webb, B = 9.999)\n",
           "As estimativas das estatais dependem de 11 empresas (9 no pareamento). O erro agrupado com referência "
           "normal tende a rejeitar demais com poucos grupos tratados (Cameron, Gelbach & Miller, 2008); o bootstrap "
           "restrito (WCR) tende a ser conservador e o não restrito (WCU) a rejeitar demais (MacKinnon & Webb, 2018). "
           "A regra de decisão do plano continua sendo o erro agrupado; esta tabela informa a precisão.\n\n",
           md(t14), "\n", "Pareamento (R9):\n\n", md(t14b), "\n",
           "H5b tirando uma estatal por vez (Modelo 4a):\n\n", md(t14d), "\n",
           "Pares das estatais no pareamento (R9): `tab14c_pares_estatais.csv`. ", sens_r9, "\n\n",
           "ESTATAL_IND = 1 em só duas empresas (Taesa e Renova): o erro agrupado não é confiável e o p dessa "
           "variável não deve ser interpretado.\n\n",
           "![Q e IGOV por grupo](fig4_tipos.png)\n"]
    (OUT / "TIPOS_CONTROLE.md").write_text("".join(rel), encoding="utf-8")
    print(tdec.to_string())
    print(incl.round(3).to_string())
    print(t13.round(3).to_string())
    print(t13b.round(3).to_string())
    print(t14.round(4).to_string())
    print(t14b.round(4).to_string())
    print("conferência IGOV:", dif_igov)


if __name__ == "__main__":
    main()
