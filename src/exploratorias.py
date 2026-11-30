"""
Análises EXPLORATÓRIAS, feitas depois de ver os resultados do plano de pré-análise e por isso
separadas dele (plano/PLANO_PRE_ANALISE.md, seção 7). Nada aqui decide hipótese.

    python src/analise.py && python src/exploratorias.py

Grava resultados/EXPLORATORIAS.md com:
  1. teste de Lind e Mehlum para U (convexo) em VOT, na amostra toda e só com controladas,
     porque o coeficiente de VOT² saiu positivo (o contrário de H1);
  2. magnitude econômica do IGOV (efeito de um desvio-padrão sobre o Q, em relação à mediana);
  3. desconto de valor das estatais (controle ESTATAL), em relação à mediana do Q;
  4. outros números citados no texto do TCC que não estão nas tabelas (intervalos de confiança,
     efeito no wedge médio, ESTATAL nas variações de robustez, ROA por grupo, composição da curva).
"""

import math

import pandas as pd
from scipy import stats

from analise import M1, M2, OUT, carregar, fe_firma, lind_mehlum, md, ols


def teste_u(r, xl, xh):
    """Lind-Mehlum para U convexo: inclinação < 0 em xl e > 0 em xh (unicaudal)."""
    lm = lind_mehlum(r, xl, xh)
    gl = r.n_firmas - 1
    p = max(stats.t.cdf(lm["t_p5"], gl), 1 - stats.t.cdf(lm["t_p95"], gl))
    return dict(b1=r.params["VOT"], b2=r.params["VOT2"], p_b2=r.pvalues["VOT2"], vertice=lm["vertice"],
                inclinacao_p5=lm["inclinacao_p5"], t_p5=lm["t_p5"], inclinacao_p95=lm["inclinacao_p95"],
                t_p95=lm["t_p95"], p_u_convexo=p)


def main():
    _, b = carregar()
    a = b[b.na_regressao].copy()
    a["IGOVc"] = a.IGOV - a.IGOV.mean()
    a["WxI"] = a.WEDGE * a.IGOVc
    linhas = {}
    for nome, df in [("amostra toda", a), ("só com controlador", a[a.SEMCTRL == 0])]:
        p5, p95 = df.VOT.quantile([.05, .95])
        linhas[nome] = teste_u(ols("Q ~ " + M1, df), p5, p95) | {"P5": p5, "P95": p95, "N": len(df)}
    t1 = pd.DataFrame(linhas).T

    r2 = ols("Q ~ " + M2, a)
    dp_igov, med_q = a.IGOV.std(), a.Q.median()
    ef = r2.params["IGOVc"] * dp_igov
    ic = r2.conf_int().loc["IGOVc"] * dp_igov
    est = r2.params["ESTATAL"]
    ic_e = r2.conf_int().loc["ESTATAL"]
    t2 = pd.DataFrame({
        "efeito no Q": [ef, est],
        "IC 95% inferior": [ic[0], ic_e[0]],
        "IC 95% superior": [ic[1], ic_e[1]],
        "em % da mediana do Q": [ef / med_q * 100, est / med_q * 100],
    }, index=["IGOV: +1 desvio-padrão", "ESTATAL = 1"])

    # 4. Outros números citados no texto
    r1 = ols("Q ~ " + M1, a)
    ci1 = r1.conf_int()
    w1 = a.loc[a.WEDGE > 0.01, "WEDGE"]
    linhas3 = [
        ("VOT² (Modelo 1)", r1.params["VOT2"], r1.pvalues["VOT2"], *ci1.loc["VOT2"]),
        ("WEDGE × IGOVc (Modelo 2)", r2.params["WxI"], r2.pvalues["WxI"], *r2.conf_int().loc["WxI"]),
        ("ESTATAL (Modelo 1)", r1.params["ESTATAL"], r1.pvalues["ESTATAL"], *ci1.loc["ESTATAL"]),
        ("ESTATAL (Modelo 1), em % da mediana do Q", r1.params["ESTATAL"] / med_q * 100, float("nan"),
         *(ci1.loc["ESTATAL"] / med_q * 100)),
        (f"WEDGE no wedge médio das {len(w1)} empresas-ano com wedge > 1 p.p. ({w1.mean():.3f}; "
         f"{a.loc[w1.index, 'cnpj'].nunique()} empresas), Modelo 1", r1.params["WEDGE"] * w1.mean(),
         r1.pvalues["WEDGE"], *(ci1.loc["WEDGE"] * w1.mean())),
        ("Novo Mercado (Modelo 1)", r1.params["NM"], r1.pvalues["NM"], *ci1.loc["NM"]),
        ("Novo Mercado (Modelo 2)", r2.params["NM"], r2.pvalues["NM"], *r2.conf_int().loc["NM"]),
    ]
    for nome, mod in (("Modelo 1", M1), ("Modelo 2", M2)):
        rr = ols("ROA ~ " + mod, a)
        linhas3.append((f"ESTATAL no ROA, robustez (a), {nome}", rr.params["ESTATAL"], rr.pvalues["ESTATAL"],
                        *rr.conf_int().loc["ESTATAL"]))
        if "IGOVc" in rr.params:
            linhas3.append((f"IGOVc no ROA, robustez (a), {nome}", rr.params["IGOVc"], rr.pvalues["IGOVc"],
                            *rr.conf_int().loc["IGOVc"]))
    t3 = pd.DataFrame(linhas3, columns=["número", "coeficiente", "p", "IC 95% inferior", "IC 95% superior"])
    t3 = t3.set_index("número")

    # ESTATAL nas variações de robustez (mesmas amostras de analise.py)
    variacoes = {
        "principal": (a, "Q"), "a) ROA": (a, "ROA"),
        "c) só com controlador": (a[a.SEMCTRL == 0], "Q"), "e) sem mudança de controle": (a[a.MUDANCA == 0], "Q"),
        "f) sem teto de voto": (a[a.TETO == 0], "Q"), "g) sem preço imputado": (a[a.IMPUTADO == 0], "Q"),
        "h) wedge pela cadeia": (a.assign(WEDGE=a.WEDGE_ULT, WxI=a.WEDGE_ULT * a.IGOVc), "Q"),
        "i) VM/ativo": (a, "VMAT"), "j) sem winsorização": (a.assign(Q=a.Q_bruto, ALAV=a.ALAV_bruto,
                                                                  CRESC=a.CRESC_bruto), "Q"),
    }
    est = []
    for nome, (df, dep) in variacoes.items():
        ra, rb = ols(f"{dep} ~ " + M1, df), ols(f"{dep} ~ " + M2, df)
        est.append(dict(variacao=nome, M1=ra.params["ESTATAL"], p_M1=ra.pvalues["ESTATAL"],
                        M2=rb.params["ESTATAL"], p_M2=rb.pvalues["ESTATAL"]))
    rfe = fe_firma(a)
    if "ESTATAL" in rfe.params:
        est.insert(3, dict(variacao="d) EF de firma", M1=rfe.params["ESTATAL"], p_M1=rfe.pvalues["ESTATAL"],
                           M2=float("nan"), p_M2=float("nan")))
    t4 = pd.DataFrame(est).set_index("variacao")

    # ROA médio por grupo e composição da curva de VOT
    grupo = pd.Series("privado", index=a.index)
    grupo[(a.ESTATAL == 1) | (a.ESTATAL_IND == 1)] = "Estatal (ESTATAL ou ESTATAL_IND)"
    grupo[a.SEMCTRL == 1] = "sem controlador"
    roa = a.groupby(grupo).ROA.agg(["mean", "size"])
    roa.loc["só ESTATAL = 1"] = [a.loc[a.ESTATAL == 1, "ROA"].mean(), int((a.ESTATAL == 1).sum())]
    comp = pd.DataFrame({
        "empresas-ano": [int((a.VOT < 0.50).sum()), int((a.VOT < 0.30).sum())],
        "% sem controlador": [a.loc[a.VOT < 0.50, "SEMCTRL"].mean() * 100, a.loc[a.VOT < 0.30, "SEMCTRL"].mean() * 100],
    }, index=["VOT < 0,50", "VOT < 0,30"])

    texto = ["# Análises exploratórias\n\n",
             "**Atenção:** feitas depois de ver os resultados do plano de pré-análise. Não decidem "
             "hipótese nenhuma; servem para descrever o padrão que apareceu e sugerir pesquisa futura.\n\n",
             "## 1. Teste de U convexo em VOT (Lind e Mehlum, invertendo o sentido)\n\n",
             "O coeficiente de VOT² saiu positivo no Modelo 1, ao contrário do U invertido de H1. O teste "
             "abaixo pergunta se a curva é um U **convexo**: inclinação negativa no P5 e positiva no P95 "
             "de VOT, ambas a 5% (unicaudal).\n\n", md(t1), "\n",
             "## 2. Magnitude econômica (Modelo 2)\n\n",
             f"Desvio-padrão do IGOV: {dp_igov:.3f}. Mediana do Q: {med_q:.3f}.\n\n", md(t2), "\n",
             "## 3. Outros números citados no texto do TCC\n\n",
             "Reexpressam coeficientes dos Modelos 1 e 2 do plano; não são testes novos.\n\n", md(t3), "\n",
             "ESTATAL nas variações de robustez (Modelos 1 e 2; em (d), efeitos fixos de firma e de ano):\n\n",
             md(t4), "\n", "ROA médio por grupo (amostra de regressão):\n\n", md(roa), "\n",
             "Composição do trecho inferior da curva de VOT:\n\n", md(comp), "\n"]
    (OUT / "EXPLORATORIAS.md").write_text("".join(texto), encoding="utf-8")
    print(t1.round(3).to_string())
    print(t2.round(3).to_string())


if __name__ == "__main__":
    main()
