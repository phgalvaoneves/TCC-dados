"""
Conflito entre gestores e acionistas (agência Tipo I, H8), como fixado no adendo de 03/10/2026 do plano
de pré-análise (plano/PLANO_PRE_ANALISE.md, seção 9, registrado em 03/10/2026).

    python src/agencia_tipo1.py            (--teste: embaralha o Q e grava em resultados/_teste_embaralhado/)

Usa a mesma base congelada e a mesma amostra de regressão de src/analise.py e constrói as medidas de
Tipo I a partir dos arquivos brutos da CVM em dados/raw/ (VLMO, FRE e DFP). Grava:
    dados/processed/agencia_tipo1.csv    as medidas de cada empresa-ano (sem nome nem CPF de pessoa)
    resultados/AGENCIA_TIPO1.md          todas as tabelas + a decisão de H8
    resultados/tab15_tipo1_grupos.csv    medidas de Tipo I por grupo (seção 9.5)
    resultados/tab16_modelo6.csv         Modelo 6
    resultados/tab16b_inclinacoes_h8.csv inclinação de cada medida em cada grupo (b e b + c)
    resultados/tab17_robustez_h8.csv     robustez R10 a R21
    resultados/tab17b_precisao_h8.csv    bootstrap por empresa e retirada de uma empresa por vez (fora do plano)
    resultados/tab17c_exploratorias_h8.csv  análises exploratórias, feitas depois da primeira execução

A identificação de pessoas (CPF válido ou, na falta dele, o nome) só existe na memória, durante a
execução: nenhum arquivo gravado traz nome ou CPF.

Correções feitas depois da verificação independente da primeira execução (versão de 03/10/2026):
pessoas sem CPF válido deixaram de ser contadas como uma só (chaves); o nº de ações de 2020, que vem do
FRE 2019, passou a usar só linhas de capital aprovadas até 31/12/2019 e deixou de ser multiplicado por
1.000 pela checagem do LPA (TOTVS e Via Varejo 2020); e a AES Brasil 2021 passou a usar a DFP t−1 da
predecessora, como no painel.
"""

import re
import unicodedata
from functools import lru_cache

import numpy as np
import pandas as pd

from analise import CSV, FE, OUT, PROC, carregar, estrelas, md, ols, winsor
from extracao import PREDECESSORA, conta, ler, ultima_versao
from tipos_controle import ORDEM, wild_cluster

# VLMO: grupos de cargo que formam a "administração" (o do controlador fica de fora)
CARGOS_ADM = {"Conselho de Administração ou Vinculado": "ca", "Diretor ou Vinculado": "dir"}
# FRE, Cargo_Eletivo_Ocupado (plano, seção 9.2)
COD_CONSELHO = {20, 21, 22, 24, 25, 27, 29, 30, 31, 32, 33, 34, 35}  # conselheiros efetivos
COD_INDEP = {24, 25, 27}
COD_CEO = {10, 13, 30, 31, 33}
COD_PRES_CA = {20, 24, 30}
CTRL6 = "SEMCTRL + ESTATAL + ESTATAL_IND + TAM + ALAV + CRESC + NM + N2 + N1"
MEDIDAS = ("PART_ADM", "INDEP", "GA_REC")
# Papel de cada medida no Modelo 6 e sinal previsto da interação com SEMCTRL
PAPEL = {"PART_ADM": ("alinhamento", +1), "REM_ACOES": ("alinhamento", +1),
         "INDEP": ("monitoramento", +1), "CEO_CA": ("monitoramento", -1),
         "GA_REC": ("custo", -1), "GIRO": ("custo", +1)}
VARIAVEIS_REM = ["Bonus", "Participacao_Resultados", "Participacao_Reunioes", "Outros_Valores_Variaveis", "Comissoes"]


# ----------------------------------------------------------------------------- leitura
@lru_cache(maxsize=None)
def por_cnpj(conjunto, ano, sufixo=""):
    """Um CSV da CVM separado por companhia. Arquivo que não existe no zip (a DFP de 2019 não traz a
    composição do capital) devolve um dicionário vazio."""
    try:
        df = ler(conjunto, ano, sufixo)
    except KeyError:
        return {}
    col = "CNPJ_Companhia" if "CNPJ_Companhia" in df else "CNPJ_CIA"
    return {k: g for k, g in df.groupby(col)}


@lru_cache(maxsize=None)
def vlmo_saldos(ano):
    """Linhas de "Saldo Inicial" do VLMO de `ano`, na última versão de cada formulário mensal."""
    con = ler("VLMO", ano, "con")
    v = con.Versao.astype(int)
    con = con[v == v.groupby([con.CNPJ_Companhia, con.Data_Referencia]).transform("max")]
    return {k: g for k, g in con[con.Tipo_Movimentacao == "Saldo Inicial"].groupby("CNPJ_Companhia")}


@lru_cache(maxsize=None)
def vlmo_entregues(ano):
    """(CNPJ, mês) de cada formulário do VLMO de `ano`, pelo índice dos documentos entregues."""
    ix = ler("VLMO", ano)
    return set(zip(ix.CNPJ_Companhia, ix.Data_Referencia))


def soma_unit(texto):
    """'1 ação ordinária e 4 ações preferenciais', '1 ON / 2 PN', '1ON 4PNB' -> 5, 3, 5."""
    n = [int(x) for x in re.findall(r"\d+", str(texto))]
    return sum(n) if len(n) == 2 else None


@lru_cache(maxsize=None)
def acoes_por_unit():
    """Ações (ON + PN) por unit: a composição cadastrada no FCA; sem ela (a Copel não cadastra a unit no
    FCA), a mais frequente entre as descritas pela própria companhia no VLMO ("1ON 4PNB")."""
    textos = {}
    for ano in range(2019, 2025):
        con = ler("VLMO", ano, "con")
        u = con[con.Tipo_Ativo == "Units"]
        for cnpj, texto in zip(u.CNPJ_Companhia, u.Caracteristica_Valor_Mobiliario):
            if soma_unit(texto):
                textos.setdefault(cnpj, []).append(soma_unit(texto))
    comp = {cnpj: max(set(v), key=v.count) for cnpj, v in textos.items()}
    for ano in range(2018, 2026):
        vm = ler("FCA", ano, "valor_mobiliario")
        u = vm[(vm.Valor_Mobiliario == "Units") & vm.Composicao_BDR_Unit.notna()]
        for cnpj, texto in zip(u.CNPJ_Companhia, u.Composicao_BDR_Unit):
            if soma_unit(texto):
                comp[cnpj] = soma_unit(texto)
    return comp


# ----------------------------------------------------------------------------- pessoas (só em memória)
def cpf_valido(cpf):
    d = re.sub(r"\D", "", str(cpf))
    if len(d) != 11 or d == d[0] * 11:
        return None
    for n in (9, 10):
        s = sum(int(d[i]) * (n + 1 - i) for i in range(n))
        if s * 10 % 11 % 10 != int(d[n]):
            return None
    return d


def nome_normalizado(nome):
    s = unicodedata.normalize("NFKD", str(nome)).encode("ascii", "ignore").decode()
    return " ".join(re.sub(r"[^A-Z]", " ", s.upper()).split())


def chaves(df):
    """Uma chave por linha: o CPF válido; sem ele, o CPF que o mesmo nome tem em outra linha do mesmo
    formulário; sem nenhum dos dois, o nome normalizado."""
    # Lista, e não Series: o pandas transforma o None de cpf_valido em NaN, e NaN é verdadeiro no `or`
    # (na primeira execução, todas as pessoas sem CPF válido de um formulário viravam uma só).
    nomes = [nome_normalizado(n) for n in df.Nome]
    cpfs = [cpf_valido(c) for c in df.CPF]
    cpf_do_nome = {n: c for n, c in zip(nomes, cpfs) if c}
    k = [c or cpf_do_nome.get(n) or "nome:" + n for c, n in zip(cpfs, nomes)]
    assert all(isinstance(x, str) for x in k)
    return pd.Series(k, index=df.index)


# ----------------------------------------------------------------------------- medidas
def capital_fre(cnpj, ano, ate=None):
    """Nº de ações do capital no FRE de `ano`, na última versão: capital integralizado, senão emitido, senão
    subscrito (nunca o autorizado), na linha de aprovação mais recente, como na checagem de escala do painel.
    Com `ate` (AAAA-MM-DD), a linha mais recente aprovada até essa data, se houver: a última versão do FRE
    2019 costuma ser de 2020 e já trazer desdobramentos e aumentos de 2020 (TOTVS)."""
    fre = por_cnpj("FRE", ano, "capital_social").get(cnpj)
    if fre is None:
        return np.nan
    fre = ultima_versao(fre, "CNPJ_Companhia", "Versao").sort_values("Data_Autorizacao_Aprovacao")
    fre = fre[pd.to_numeric(fre.Quantidade_Total_Acoes, errors="coerce") > 0]
    for tipo in ("Capital Integralizado", "Capital Emitido", "Capital Subscrito"):
        if (fre.Tipo_Capital == tipo).any():
            fre = fre[fre.Tipo_Capital == tipo]
            break
    else:
        return np.nan
    if ate is not None and (fre.Data_Autorizacao_Aprovacao.fillna("9999") <= ate).any():
        fre = fre[fre.Data_Autorizacao_Aprovacao.fillna("9999") <= ate]
    return float(fre.Quantidade_Total_Acoes.iloc[-1])


def acoes_lpa(cnpj, ano, tipo):
    """Ações implícitas no lucro por ação da DFP de `ano` (lucro dos controladores ÷ LPA básico)."""
    for tp in (tipo, "ind" if tipo == "con" else "con"):
        dre = dfp_ano("DRE", ano, tp, cnpj)
        lpa = pd.to_numeric(dre[dre.CD_CONTA.str.startswith("3.99.01.") & (dre.ORDEM_EXERC == "ÚLTIMO")].VL_CONTA,
                            errors="coerce")
        lpa = lpa[lpa.abs() > 1e-6]
        lucro = conta(dre, "3.11.01")
        if np.isnan(lucro):
            lucro = conta(dre, "3.11")
        if len(lpa) and lucro and not np.isnan(lucro):
            return abs(lucro / lpa.iloc[0])
    return np.nan


def acoes_31dez(cnpj, t, tipo, n_t1, n_t):
    """Total de ações integralizadas (ON + PN) em 31/12/t−1, pela composição do capital da DFP t−1; a DFP
    de 2019 não traz a composição, e para t = 2020 (ou com a composição zerada) vale o capital do FRE t−1,
    só com linhas aprovadas até 31/12/t−1.

    Escala, com a regra do painel (src/extracao.py): razão entre 0,0002 e 0,002 contra uma referência indica
    milhares (×1.000); entre 0,5 e 2 (0,3 e 3 contra o LPA) confirma. A referência é o nº de ações que o
    próprio painel calculou para a empresa em t−1 (n_t1, mesma data); sem ele, o capital do FRE t−2 (só para
    o nº da DFP: a linha do FRE t−2 pode ser a mesma linha velha do FRE t−1, como na Altona), as ações
    implícitas no LPA da DFP t−1 e o nº do painel em t. O nº do FRE, que vem em unidades, nunca é
    multiplicado por 1.000 (o LPA da DFP 2019 da Via Varejo está declarado em milhares). Se nenhuma
    referência confirma (Copel 2021, desdobramento depois de 31/12; Altona 2020, linha de capital de 2016 no
    FRE 2019) ou não há nº de ações, vale o nº do painel em t−1 ou, sem ele, em t."""
    ano = t - 1
    x, fonte = np.nan, None
    cap = por_cnpj("DFP", ano, "composicao_capital").get(cnpj)
    if cap is not None:
        dez = cap[cap.DT_REFER == f"{ano}-12-31"]
        cap = ultima_versao(dez if len(dez) else cap, "CNPJ_CIA", "VERSAO")
        v = pd.to_numeric(cap.QT_ACAO_TOTAL_CAP_INTEGR, errors="coerce").iloc[0]
        if v > 0:
            x, fonte = v, f"DFP {ano}"
    if not x > 0:
        v = capital_fre(cnpj, ano, ate=f"{ano}-12-31")
        if v > 0:
            x, fonte = v, f"FRE {ano}"
    if n_t1 > 0:
        refs = [(n_t1, "painel em t−1", 0.5, 2)]
    else:
        refs = ([(capital_fre(cnpj, ano - 1), f"FRE {ano - 1}", 0.5, 2)] if fonte == f"DFP {ano}" else []) + [
            (acoes_lpa(cnpj, ano, tipo), f"LPA da DFP {ano}", 0.3, 3), (n_t, "painel em t", 0.5, 2)]
    escala = "não confirmada"
    do_fre = fonte == f"FRE {ano}"
    if x > 0:
        for ref, rotulo, lo, hi in refs:
            if not ref > 0:
                continue
            r = x / ref
            if not do_fre and 2e-4 < r < 2e-3:
                x, escala = x * 1000, f"×1.000 ({rotulo})"
                break
            if lo < r < hi:
                escala = f"confirmada ({rotulo})"
                break
    # Nenhuma referência confirma (linha de capital desatualizada no FRE, como a da Altona em 2019) ou não há
    # nº de ações: vale o nº do painel em t−1 ou, sem ele, em t.
    if (escala == "não confirmada" or not x > 0) and n_t1 > 0:
        x, fonte, escala = n_t1, "painel em t−1", "—"
    elif (escala == "não confirmada" or not x > 0) and n_t > 0:
        x, fonte, escala = n_t, "painel em t", "—"
    return x, fonte, escala


def part_adm(cnpj, t, den):
    """PART_ADM: ações e units da companhia detidas pelo conselho e pela diretoria no "Saldo Inicial" de
    janeiro de t (posição em 31/12/t−1) ÷ ações integralizadas em 31/12/t−1. Sem o formulário de janeiro
    de t, o mês mais recente de t−1 com saldo informado."""
    out = dict(PART_ADM=np.nan, part_ca=np.nan, part_dir=np.nan, vlmo_mes=None, part_obs="")
    if (cnpj, f"{t}-01-01") in vlmo_entregues(t):
        # formulário entregue sem linha de saldo para o conselho ou a diretoria: participação zero
        g = vlmo_saldos(t).get(cnpj, pd.DataFrame(columns=ler("VLMO", t, "con").columns))
        s, mes = g[g.Data_Referencia == f"{t}-01-01"], f"{t}-01"
    else:
        g = vlmo_saldos(t - 1).get(cnpj)
        if g is None:
            out["part_obs"] = "sem VLMO em janeiro de t nem em t−1"
            return out
        mes = g.Data_Referencia.max()
        s, mes = g[g.Data_Referencia == mes], mes[:7]
    out["vlmo_mes"] = mes
    s = s[(s.Tipo_Empresa == "Companhia") & s.Tipo_Cargo.isin(CARGOS_ADM) & s.Tipo_Ativo.isin(["Ações", "Units"])]
    q = pd.to_numeric(s.Quantidade, errors="coerce").fillna(0).clip(lower=0)  # saldo negativo conta como zero
    unit = s.Tipo_Ativo == "Units"
    if unit.any():
        k = acoes_por_unit().get(cnpj)
        if k is None:
            out["part_obs"] = "units sem composição"
            return out
        q = q.where(~unit, q * k)
        out["part_obs"] = f"units convertidas ({k} ações por unit)"
    if not den > 0:
        out["part_obs"] = "sem nº de ações"
        return out
    out["part_ca"] = q[s.Tipo_Cargo == "Conselho de Administração ou Vinculado"].sum() / den
    out["part_dir"] = q[s.Tipo_Cargo == "Diretor ou Vinculado"].sum() / den
    p = out["part_ca"] + out["part_dir"]
    if p > 1:
        out.update(part_obs=f"acima de 1 ({p:.2f}): faltante", part_ca=np.nan, part_dir=np.nan)
    else:
        out["PART_ADM"] = p
    return out


def conselho(cnpj, ano, versao=None, incluir_39=False):
    """INDEP, CEO_CA e DUAL no FRE de `ano`, na versão dada (a da propriedade) ou na última. Com
    incluir_39 (só na análise exploratória), o código 39, 'Outros Conselheiros / Diretores', conta como
    conselheiro não independente quando o texto do cargo não fala em suplente."""
    out = dict(INDEP=np.nan, CEO_CA=np.nan, DUAL=np.nan, n_conselho=np.nan, n_indep=np.nan)
    g = por_cnpj("FRE", ano, "administrador_membro_conselho_fiscal").get(cnpj)
    if g is None:
        return out
    g = g[g.Versao.astype(int) == versao] if versao is not None else ultima_versao(g, "CNPJ_Companhia", "Versao")
    if g.empty:
        return out
    cod = pd.to_numeric(g.Cargo_Eletivo_Ocupado.str.extract(r"^\s*(\d+)")[0], errors="coerce")
    if incluir_39:
        suplente = g.Complemento_Cargo_Eletivo_Ocupado.fillna("").str.contains("suplente", case=False)
        cod = cod.where(~((cod == 39) & ~suplente), 22)
    k = chaves(g)
    cons, indep = set(k[cod.isin(COD_CONSELHO)]), set(k[cod.isin(COD_INDEP)])
    ceo, pres = set(k[cod.isin(COD_CEO)]), set(k[cod.isin(COD_PRES_CA)])
    out.update(n_conselho=len(cons), n_indep=len(indep))
    if cons:
        out["INDEP"] = len(indep) / len(cons)
    if ceo:
        out["CEO_CA"] = float(bool(ceo & cons))
    if (cod == 30).any():
        out["DUAL"] = 1.0
    elif ceo and pres:
        out["DUAL"] = float(bool(ceo & pres))
    return out


def comite_auditoria(cnpj, ano, versao):
    """1 se o FRE lista membros de comitê de auditoria, inclusive os combinados lançados como "Outros
    Comitês" (ex.: "Comitê de Auditoria e Riscos")."""
    g = por_cnpj("FRE", ano, "membro_comite").get(cnpj)
    if g is None:
        return 0.0
    g = g[g.Versao.astype(int) == versao] if versao is not None else ultima_versao(g, "CNPJ_Companhia", "Versao")
    aud = (g.Tipo_Comite == "Comitê de Auditoria") | (
        (g.Tipo_Comite == "Outros Comitês") & g.Descricao_Outros_Comites.fillna("").str.contains("auditoria", case=False))
    return float(aud.any())


def remuneracao(cnpj, t):
    """REM_ACOES e REM_VAR da diretoria estatutária no exercício t−1 (realizado), pelo FRE de t."""
    out = dict(REM_ACOES=np.nan, REM_VAR=np.nan, rem_total=np.nan, rem_fora=0)
    g = por_cnpj("FRE", t, "remuneracao_total_orgao").get(cnpj)
    if g is None:
        return out
    g = ultima_versao(g, "CNPJ_Companhia", "Versao")
    g = g[(g.Orgao_Administracao == "Diretoria Estatutária") & (g.Data_Fim_Exercicio_Social == f"{t - 1}-12-31")]
    if g.empty:
        return out
    r = g.iloc[0]
    num = lambda c: pd.to_numeric(r[c], errors="coerce")
    tot = num("Total_Remuneracao_Orgao")
    out["rem_total"] = tot
    if tot > 0:
        # fração fora de 0 a 1 (reversão de despesa com ações, componentes que não somam o total) fica faltante
        acoes, var = num("Baseada_Acoes") / tot, sum(np.nan_to_num(num(c)) for c in VARIAVEIS_REM) / tot
        fora = lambda x: pd.notna(x) and not 0 <= x <= 1
        out["REM_ACOES"] = np.nan if fora(acoes) else acoes
        out["REM_VAR"] = np.nan if fora(var) else var
        out["rem_fora"] = int(fora(acoes)) + 2 * int(fora(var))
    return out


def dfp_ano(demo, ano, tipo, cnpj):
    g = por_cnpj("DFP", ano, f"{demo}_{tipo}").get(cnpj)
    if g is None:
        return pd.DataFrame(columns=["CD_CONTA", "ORDEM_EXERC", "VL_CONTA", "ESCALA_MOEDA"])
    dez = g[g.DT_REFER == f"{ano}-12-31"]
    return ultima_versao(dez if len(dez) else g, "CNPJ_CIA", "VERSAO")


def contabeis(cnpj, t, tipo, ativo_t=np.nan):
    """GA_REC, GIRO e CAIXA_AT da DFP de t−1 original (coluna ÚLTIMO; os controles do painel usam a coluna
    reapresentada da DFP t), no tipo de demonstração do painel (consolidada ou individual); se a DFP t−1 não
    tem esse tipo, o outro. Se a DFP t−1 é de uma casca (ativo abaixo de 1% do ativo de t) e há predecessora
    na reorganização (AES Brasil 2021), usa a DFP t−1 da predecessora, como o painel."""
    out = dict(GA_REC=np.nan, GIRO=np.nan, CAIXA_AT=np.nan, dfp_tipo_t1=None)
    candidatos = [(cnpj, tp) for tp in (tipo, "ind" if tipo == "con" else "con")]
    if cnpj in PREDECESSORA:
        candidatos += [(PREDECESSORA[cnpj], tp) for tp in ("con", "ind")]
    for cia, tp in candidatos:
        dre, bpa = dfp_ano("DRE", t - 1, tp, cia), dfp_ano("BPA", t - 1, tp, cia)
        rec, at = conta(dre, "3.01"), conta(bpa, "1")
        casca = cnpj in PREDECESSORA and cia == cnpj and at < 0.01 * ativo_t
        if not np.isnan(rec) and at > 0 and not casca:
            break
    else:
        return out
    if cia != cnpj:
        tp = f"{tp} (predecessora)"
    ga = abs(conta(dre, "3.04.02"))
    out.update(dfp_tipo_t1=tp, CAIXA_AT=conta(bpa, "1.01.01") / at)
    if rec > 0:
        out["GA_REC"] = ga / rec
    if rec >= 0:
        out["GIRO"] = rec / at
    return out


@lru_cache(maxsize=None)
def vlmo_series():
    """Saldo inicial e movimentações mensais (líquidas e brutas) do conselho e da diretoria, em ações da
    companhia (units convertidas), por (CNPJ, grupo de cargo), na última versão de cada formulário."""
    partes = []
    for ano in range(2019, 2025):
        c = ler("VLMO", ano, "con")
        v = c.Versao.astype(int)
        c = c[v == v.groupby([c.CNPJ_Companhia, c.Data_Referencia]).transform("max")]
        partes.append(c[(c.Tipo_Empresa == "Companhia") & c.Tipo_Ativo.isin(["Ações", "Units"])
                        & c.Tipo_Cargo.isin(CARGOS_ADM)])
    c = pd.concat(partes)
    q = pd.to_numeric(c.Quantidade, errors="coerce").fillna(0)
    q = q.where(c.Tipo_Ativo != "Units", q * c.CNPJ_Companhia.map(acoes_por_unit()).fillna(1))
    c = c.assign(q=q, cargo=c.Tipo_Cargo.map(CARGOS_ADM))
    chave = ["CNPJ_Companhia", "cargo", "Data_Referencia"]
    saldo = c[c.Tipo_Movimentacao == "Saldo Inicial"].assign(q=lambda x: x.q.clip(lower=0)).groupby(chave).q.sum()
    mov = c[c.Tipo_Movimentacao != "Saldo Inicial"]
    liq = mov.assign(q=np.where(mov.Tipo_Operacao == "Débito", -mov.q, mov.q)).groupby(chave).q.sum()
    bruto = mov.groupby(chave).q.sum()
    dic = lambda s: {k: g.droplevel([0, 1]) for k, g in s.groupby(level=[0, 1])}
    return dic(saldo), dic(liq), dic(bruto)


def _meses(a, b):
    return (int(b[:4]) - int(a[:4])) * 12 + int(b[5:7]) - int(a[5:7])


def saldo_suspeito(cnpj, t, den):
    """Triagem de dupla contagem no VLMO consolidado (só para a análise exploratória): o saldo inicial de
    janeiro de t do conselho ou da diretoria é 2, 3 ou 4 vezes (±1%) o saldo do mês mais próximo, até 12
    meses antes ou depois, com o qual há um múltiplo inteiro; a diferença passa de 0,5% das ações; e algum
    salto entre os dois meses não é explicado pelas movimentações declaradas. Ex.: Restoque, conselho com
    30,1 mi de ações em ago/2020, 60,1 mi em set/2020 e 31,0 mi em jul/2022, sem negócios.
    Devolve {grupo: (múltiplo, saldo de referência)}."""
    saldo, liq, bruto = vlmo_series()
    jan, out = f"{t}-01-01", {}
    for cargo in ("ca", "dir"):
        s = saldo.get((cnpj, cargo))
        if s is None or jan not in s.index or not s[jan] > 0:
            continue
        J = s[jan]
        perto = sorted((m for m in s.index if m != jan and abs(_meses(m, jan)) <= 12), key=lambda m: abs(_meses(m, jan)))
        for m in perto:
            L = s[m]
            k = next((k for k in (2, 3, 4) if L > 0 and abs(J / (k * L) - 1) < 0.01), None)
            if k is None or not abs(J - L) > 0.005 * den:
                continue
            lo, hi = sorted([m, jan])
            seq = [x for x in s.index if lo <= x <= hi]
            nl, nb = liq.get((cnpj, cargo), pd.Series(dtype=float)), bruto.get((cnpj, cargo), pd.Series(dtype=float))
            inexplicado = any(abs(s[x1] - s[x0]) >= 0.3 * abs(J - L)
                              and abs(s[x1] - s[x0] - nl.get(x0, 0)) > 0.5 * abs(s[x1] - s[x0])
                              and nb.get(x0, 0) < 0.5 * abs(s[x1] - s[x0])
                              for x0, x1 in zip(seq, seq[1:]))
            if inexplicado:
                out[cargo] = (k, L)
            break
    return out


def medidas(b, d):
    """Medidas de Tipo I de cada empresa-ano de b; d (a base inteira) dá o nº de ações do painel em t−1."""
    n_painel = d.set_index(["cnpj", "ano"])[["n_on", "n_pn"]].sum(axis=1, min_count=1)
    linhas = []
    for r in b.itertuples():
        t = int(r.ano)
        # estreia na bolsa em t, depois do FRE t−1: o painel usou o FRE t (src/extracao.py)
        ano_fre = t if "usada a estrutura do FRE t" in r.alertas else t - 1
        versao = int(r.fre_versao) if pd.notna(r.fre_versao) else None
        den, fonte, escala = acoes_31dez(r.cnpj, t, r.dfp_tipo, n_painel.get((r.cnpj, t - 1), np.nan),
                                         n_painel.get((r.cnpj, t), np.nan))
        lin = dict(cnpj=r.cnpj, ano=t, nome=r.nome, fre_ano=ano_fre, fre_versao=versao,
                   acoes_31dez_t1=den, acoes_fonte=fonte, acoes_escala=escala)
        lin.update(part_adm(r.cnpj, t, den))
        # análise exploratória: saldos do VLMO suspeitos de dupla contagem e PART_ADM com eles divididos
        susp = saldo_suspeito(r.cnpj, t, den) if lin["vlmo_mes"] == f"{t}-01" and den > 0 else {}
        lin["vlmo_suspeito"] = int(bool(susp))
        lin["PART_ADM_corr"] = lin["PART_ADM"]
        if susp and pd.notna(lin["PART_ADM"]):
            lin["PART_ADM_corr"] = sum(susp[g][1] / den if g in susp else lin["part_" + g] for g in ("ca", "dir"))
        lin.update(conselho(r.cnpj, ano_fre, versao))
        lin["INDEP_39"] = conselho(r.cnpj, ano_fre, versao, incluir_39=True)["INDEP"]
        lin["COMITE_AUD"] = comite_auditoria(r.cnpj, ano_fre, versao)
        lin["INDEP_T2"] = conselho(r.cnpj, t - 2)["INDEP"]
        lin.update(remuneracao(r.cnpj, t))
        lin.update(contabeis(r.cnpj, t, r.dfp_tipo, r.ativo_total))
        lin["ga_zero"] = int(lin["GA_REC"] == 0)
        linhas.append(lin)
    return pd.DataFrame(linhas)


# ----------------------------------------------------------------------------- estimação
def preparar6(df, dep="Q", med=MEDIDAS, extra=(), por_grupo=False):
    """Amostra e fórmula do Modelo 6 (ou de uma variação): cada medida centrada na média da amostra do
    modelo e interagida com SEMCTRL. Com por_grupo, a mesma regressão parametrizada com a inclinação de
    cada grupo (medida_com e medida_sem), para o bootstrap das inclinações."""
    base = [dep, *med, "TAM", "ALAV", "CRESC", "SEMCTRL", "ESTATAL", "ESTATAL_IND", "NM", "N2", "N1", "setor", "ano"]
    df = df.dropna(subset=base + [c for c in extra if c != "IGOVc"] + (["IGOV"] if "IGOVc" in extra else [])).copy()
    termos = []
    for m in med:
        df[m + "c"] = df[m] - df[m].mean()
        df[m + "c_S"] = df[m + "c"] * df.SEMCTRL
        if por_grupo:
            df[m + "_com"], df[m + "_sem"] = df[m + "c"] * (1 - df.SEMCTRL), df[m + "c_S"]
            termos += [m + "_com", m + "_sem"]
        else:
            termos += [m + "c", m + "c_S"]
    if "IGOVc" in extra:
        df["IGOVc"] = df.IGOV - df.IGOV.mean()
    return df, f"{dep} ~ " + " + ".join(termos) + f" + {CTRL6}" + "".join(f" + {c}" for c in extra) + f" + {FE}"


def modelo6(df, dep="Q", med=MEDIDAS, extra=()):
    """Modelo 6 (ou uma variação): MQO com EF de setor e ano, erro agrupado por empresa (p e intervalos
    pela normal, como nos Modelos 1 a 5)."""
    df, f = preparar6(df, dep, med, extra)
    r = ols(f, df)
    r.medidas = med
    return r


def inclinacoes(r):
    linhas = []
    for m in r.medidas:
        for grupo, h in [("Com controlador", f"{m}c = 0"), ("Sem controlador", f"{m}c + {m}c_S = 0")]:
            t = r.t_test(h)
            ic = t.conf_int()[0]
            linhas.append(dict(medida=m, grupo=grupo, inclinacao=float(t.effect[0]), ep=float(t.sd[0][0]),
                               p=float(t.pvalue), ic_inf=ic[0], ic_sup=ic[1]))
    return pd.DataFrame(linhas).set_index(["medida", "grupo"])


def decide(est, p, sinal):
    if est * sinal > 0 and p < 0.05:
        return "Confirmada"
    return "Não confirmada (sinal oposto)" if est * sinal < 0 else "Não confirmada"


def tabela(modelos, variaveis):
    linhas = {}
    for v in variaveis:
        linhas[v] = [f"{r.params[v]:.3f}{estrelas(r.pvalues[v])}" if v in r.params else "" for r in modelos.values()]
        linhas[v + " (ep)"] = [f"({r.bse[v]:.3f})" if v in r.params else "" for r in modelos.values()]
    t = pd.DataFrame(linhas, index=list(modelos)).T
    t.loc["N"] = [int(r.nobs) for r in modelos.values()]
    t.loc["Empresas"] = [r.n_firmas for r in modelos.values()]
    t.loc["Empresas-ano sem controlador"] = [int(r.amostra.SEMCTRL.sum()) for r in modelos.values()]
    t.loc["R² ajustado"] = [f"{r.rsquared_adj:.3f}" for r in modelos.values()]
    t.index = [i.replace("c_S", "c × SEMCTRL") for i in t.index]
    return t


def linha_robustez(nome, r):
    lin = dict(variacao=nome, N=int(r.nobs), empresas=r.n_firmas, sem_controlador=int(r.amostra.SEMCTRL.sum()))
    for m in r.medidas:
        papel, sinal = PAPEL[m]
        lin.update({f"{papel}: medida": m, f"{papel}: b": r.params[m + "c"], f"{papel}: p_b": r.pvalues[m + "c"],
                    f"{papel}: c": r.params[m + "c_S"], f"{papel}: p_c": r.pvalues[m + "c_S"],
                    f"{papel}: decisão": decide(r.params[m + "c_S"], r.pvalues[m + "c_S"], sinal)})
    return lin


# ----------------------------------------------------------------------------- descritivas
DESCR = [("PART_ADM", "Participação acionária do conselho e da diretoria"),
         ("REM_ACOES", "Remuneração baseada em ações ÷ total (diretoria)"),
         ("REM_VAR", "Parcela variável da remuneração (diretoria)"),
         ("INDEP", "Conselheiros independentes ÷ conselho"),
         ("CEO_CA", "Diretor-presidente no conselho (0/1)"),
         ("DUAL", "Diretor-presidente preside o conselho (0/1)"),
         ("COMITE_AUD", "Comitê de auditoria (0/1)"),
         ("GA_REC", "Despesas gerais e administrativas ÷ receita"),
         ("GIRO", "Receita ÷ ativo"),
         ("CAIXA_AT", "Caixa e equivalentes ÷ ativo")]


def descritivas(a):
    linhas = []
    for v, rotulo in DESCR:
        lin = {"medida": v, "descrição": rotulo}
        for g in ORDEM:
            s = a.loc[a.grupo == g, v]
            lin[f"média: {g}"] = s.mean()
            lin[f"mediana: {g}"] = s.median()
        rr = ols(f"{v} ~ SEMCTRL + ESTATAL + ESTATAL_IND + C(ano)", a)
        for c, rot in [("SEMCTRL", "sem controlador"), ("ESTATAL", "estatal"), ("ESTATAL_IND", "estatal indireta")]:
            lin[f"dif. {rot}"] = rr.params.get(c, np.nan)
            lin[f"p {rot}"] = rr.pvalues.get(c, np.nan)
        lin["empresas-ano"] = int(a[v].notna().sum())
        linhas.append(lin)
    return pd.DataFrame(linhas).set_index("medida")


# ----------------------------------------------------------------------------- principal
def main(teste=False):
    global OUT
    d, b = carregar()
    med = medidas(b, d)
    destino = PROC / "agencia_tipo1.csv"
    if teste:
        # Modo de teste do código, como em src/analise.py: embaralha as variáveis dependentes entre as
        # empresas-ano, para depurar a construção das medidas sem ver a associação real com o Q.
        OUT = OUT / "_teste_embaralhado"
        OUT.mkdir(exist_ok=True, parents=True)
        destino = OUT / "agencia_tipo1.csv"
        rng = np.random.default_rng(1)
        for c in ("Q", "Q_bruto", "ROA", "VMAT"):
            b[c] = rng.permutation(b[c].values)
    med.drop(columns=["nome"]).merge(b[["cnpj", "ano", "nome"]], on=["cnpj", "ano"]).to_csv(
        destino, index=False, **CSV)
    b = b.merge(med.drop(columns=["nome"]), on=["cnpj", "ano"], how="left")
    # GA_REC e GIRO winsorizadas no 1º e no 99º percentil da especificação principal, como os demais
    # índices contábeis; brutas para R21
    for v in ("GA_REC", "GIRO"):
        b[v + "_bruto"] = b[v]
        b[v] = winsor(b[v])
    a = b[b.na_regressao].copy()
    a["grupo"] = np.select([a.SEMCTRL == 1, a.ESTATAL == 1, a.ESTATAL_IND == 1], ORDEM[1:], ORDEM[0])

    # Modelo 6 e decisão
    r6 = modelo6(a)
    incl = inclinacoes(r6)
    ic = r6.conf_int()
    dec = []
    for h, m, enun in [("H8a", "PART_ADM", "Participação dos administradores × Q mais positiva sem controlador"),
                       ("H8b", "INDEP", "Independentes × Q mais positiva sem controlador"),
                       ("H8c", "GA_REC", "Despesas G&A ÷ receita × Q mais negativa sem controlador")]:
        v = m + "c_S"
        c, p = r6.params[v], r6.pvalues[v]
        dec.append((h, enun, f"c = {c:+.3f} (p = {fmt_p(p)}; IC {ic.loc[v, 0]:.3f} a {ic.loc[v, 1]:.3f})",
                    decide(c, p, PAPEL[m][1])))
    tdec = pd.DataFrame(dec, columns=["Hipótese", "Enunciado", "Estimativa", "Decisão pelo plano"]).set_index("Hipótese")
    t16 = tabela({"Modelo 6 (H8)": r6},
                 [x for m in MEDIDAS for x in (m + "c", m + "c_S")]
                 + ["SEMCTRL", "ESTATAL", "ESTATAL_IND", "TAM", "ALAV", "CRESC", "NM", "N2", "N1"])

    # Robustez R10 a R21
    estrita = a[(a.SEMCTRL == 0) | ((a.VOT < 0.20) & (a.TETO == 0))]
    bruto = a.assign(Q=a.Q_bruto, ALAV=a.ALAV_bruto, CRESC=a.CRESC_bruto, GA_REC=a.GA_REC_bruto)
    variacoes = [
        ("Principal (Modelo 6)", a, "Q", MEDIDAS, ()),
        ("R10 ROA", a, "ROA", MEDIDAS, ()),
        ("R11 VM/ativo", a, "VMAT", MEDIDAS, ()),
        ("R12 Só PART_ADM", a, "Q", ("PART_ADM",), ()),
        ("R12 Só INDEP", a, "Q", ("INDEP",), ()),
        ("R12 Só GA_REC", a, "Q", ("GA_REC",), ()),
        ("R13 REM_ACOES no lugar de PART_ADM", a, "Q", ("REM_ACOES", "INDEP", "GA_REC"), ()),
        ("R14 CEO_CA no lugar de INDEP", a, "Q", ("PART_ADM", "CEO_CA", "GA_REC"), ()),
        ("R15 GIRO no lugar de GA_REC", a, "Q", ("PART_ADM", "INDEP", "GIRO"), ()),
        ("R16 Sem controlador estrito", estrita, "Q", MEDIDAS, ()),
        ("R17 Só Novo Mercado", a[a.NM == 1], "Q", MEDIDAS, ()),
        ("R18 Sem estatais diretas e indiretas", a[(a.ESTATAL == 0) & (a.ESTATAL_IND == 0)], "Q", MEDIDAS, ()),
        ("R19 Com IGOVc, VOT, VOT², WEDGE e PIRAMIDE", a, "Q", MEDIDAS, ("IGOVc", "VOT", "VOT2", "WEDGE", "PIRAMIDE")),
        ("R20 INDEP pelo FRE de t−2", a.assign(INDEP=a.INDEP_T2), "Q", MEDIDAS, ()),
        ("R21 Sem winsorização", bruto, "Q", MEDIDAS, ()),
    ]
    rob, modelos_rob = [], {}
    for nome, df, dep, ms, extra in variacoes:
        r = modelo6(df, dep, ms, extra)
        modelos_rob[nome] = r
        rob.append(linha_robustez(nome, r))
    t17 = pd.DataFrame(rob).set_index("variacao")
    r19 = modelos_rob["R19 Com IGOVc, VOT, VOT², WEDGE e PIRAMIDE"]

    # Descritivas (seção 9.5)
    t15 = descritivas(a)
    cobertura = pd.DataFrame({g: a.loc[a.grupo == g, [v for v, _ in DESCR]].notna().sum() for g in ORDEM})
    cobertura["Todas"] = a[[v for v, _ in DESCR]].notna().sum()
    corr = a[["PART_ADM", "REM_ACOES", "INDEP", "CEO_CA", "GA_REC", "GIRO", "IGOV", "VOT", "TAM", "Q"]].corr(method="spearman")

    # Precisão (fora do plano, como a Tabela 14 de H5 a H7): bootstrap por empresa (wild cluster, pesos de
    # Webb, B = 9.999) e retirada de uma empresa por vez. Não muda a regra de decisão.
    df6, f6 = preparar6(a)
    dfg, fg = preparar6(a, por_grupo=True)
    boot = []
    for rot, dfx, fx, v in [("c1: PART_ADMc × SEMCTRL", df6, f6, "PART_ADMc_S"),
                            ("c2: INDEPc × SEMCTRL", df6, f6, "INDEPc_S"),
                            ("c3: GA_RECc × SEMCTRL", df6, f6, "GA_RECc_S"),
                            ("SEMCTRL", df6, f6, "SEMCTRL")] + [
            (f"Inclinação de {m} {'sem' if s == 'sem' else 'com'} controlador", dfg, fg, f"{m}_{s}")
            for s in ("sem", "com") for m in MEDIDAS]:
        boot.append(dict(estimativa=rot, **wild_cluster(dfx, fx, v, "SEMCTRL")))
    t17b = pd.DataFrame(boot).set_index("estimativa")
    # Holm sobre as seis inclinações (b e b + c), que o plano manda reportar mas não testa como hipóteses
    inc = t17b[t17b.index.str.startswith("Inclinação")].p_normal.sort_values()
    holm = (inc * np.arange(len(inc), 0, -1)).cummax().clip(upper=1)
    t17b["p_holm"] = holm.reindex(t17b.index)
    loo = []
    for cnpj in r6.amostra.cnpj.unique():
        r = modelo6(a[a.cnpj != cnpj])
        loo.append({"cnpj": cnpj, **{k: r.params[m + "c_S"] for k, m in zip(("c1", "c2", "c3"), MEDIDAS)},
                    **{"p_" + k: r.pvalues[m + "c_S"] for k, m in zip(("c1", "c2", "c3"), MEDIDAS)}})
    loo = pd.DataFrame(loo).merge(a.groupby("cnpj").nome.last().rename("empresa"), on="cnpj")
    resumo_loo = []
    for k, m in zip(("c1", "c2", "c3"), MEDIDAS):
        sinal = PAPEL[m][1]
        lo, hi = loo.loc[loo[k].idxmin()], loo.loc[loo[k].idxmax()]
        resumo_loo.append({"interação": k, "estimativa": r6.params[m + "c_S"], "mínimo": lo[k], "sem (mínimo)": lo.empresa,
                           "máximo": hi[k], "sem (máximo)": hi.empresa,
                           "trocas de sinal": int((np.sign(loo[k]) != np.sign(r6.params[m + "c_S"])).sum()),
                           "p < 0,05 no sinal previsto": int(((loo["p_" + k] < 0.05) & (loo[k] * sinal > 0)).sum()),
                           "p < 0,05 no sinal oposto": int(((loo["p_" + k] < 0.05) & (loo[k] * sinal < 0)).sum()),
                           "p ≥ 0,10": int((loo["p_" + k] >= 0.10).sum()), "retiradas": len(loo)})
    t_loo = pd.DataFrame(resumo_loo).set_index("interação")
    # Tamanho: c por desvio-padrão da medida nas empresas sem controlador e efeito mínimo detectável
    # (80% de poder a 5%, cerca de 2,8 erros-padrão)
    am6 = r6.amostra
    tam = []
    for m in MEDIDAS:
        dp_ = am6.loc[am6.SEMCTRL == 1, m].std()
        v = m + "c_S"
        tam.append({"medida": m, "dp nas sem controlador": dp_, "c por dp": r6.params[v] * dp_,
                    "IC inf por dp": ic.loc[v, 0] * dp_, "IC sup por dp": ic.loc[v, 1] * dp_,
                    "efeito mínimo detectável por dp": 2.8 * r6.bse[v] * dp_})
    t_tam = pd.DataFrame(tam).set_index("medida")
    # SEMCTRL avaliado nas médias de cada grupo (o coeficiente do Modelo 6 usa as médias da amostra inteira)
    L = pd.Series(0.0, index=r6.params.index)
    L["SEMCTRL"] = 1
    privado = am6.grupo == "Controle privado"
    for m in MEDIDAS:
        mu_s, mu_p, mu = am6.loc[am6.SEMCTRL == 1, m].mean(), am6.loc[privado, m].mean(), am6[m].mean()
        L[m + "c"], L[m + "c_S"] = mu_s - mu_p, mu_s - mu
    tt = r6.t_test(L.values)
    semctrl_grupos = (float(tt.effect[0]), float(tt.sd[0][0]), float(tt.pvalue))

    # Análises exploratórias (depois da primeira execução e da verificação; não decidem hipótese)
    expl_def = [
        ("E1 Sem as empresas-ano com saldo do VLMO suspeito de dupla contagem", a[a.vlmo_suspeito != 1]),
        ("E2 Saldos suspeitos divididos pelo múltiplo", a.assign(PART_ADM=a.PART_ADM_corr)),
        ("E3 Sem as empresas-ano sem controlador com PART_ADM > 0,5", a[~((a.SEMCTRL == 1) & (a.PART_ADM > 0.5))]),
        ("E4 GA_REC faltante quando a conta 3.04.02 vem zerada", a.assign(GA_REC=a.GA_REC.where(a.ga_zero != 1))),
        ("E5 Código 39 sem suplente no conselho", a.assign(INDEP=a.INDEP_39)),
    ]
    expl = []
    for nome, dfx in expl_def:
        r = modelo6(dfx)
        lin = dict(analise=nome, N=int(r.nobs), sem_controlador=int(r.amostra.SEMCTRL.sum()))
        for k, m in zip(("c1", "c2", "c3"), MEDIDAS):
            lin[k], lin["p_" + k] = r.params[m + "c_S"], r.pvalues[m + "c_S"]
        expl.append(lin)
    comum = a.dropna(subset=list(MEDIDAS))
    for k, m in zip(("c1", "c2", "c3"), MEDIDAS):
        r = modelo6(comum, med=(m,))
        expl.append({"analise": f"E6 R12 na amostra do Modelo 6: só {m}", "N": int(r.nobs),
                     "sem_controlador": int(r.amostra.SEMCTRL.sum()), k: r.params[m + "c_S"], "p_" + k: r.pvalues[m + "c_S"]})
    t17c = pd.DataFrame(expl).set_index("analise")

    # Conferências da construção
    am = a
    conf = {
        "Formulário VLMO de janeiro de t": int((am.vlmo_mes == am.ano.astype(str) + "-01").sum()),
        "VLMO: mês mais recente de t−1 (sem o de janeiro de t)": int((am.vlmo_mes.notna() & (am.vlmo_mes != am.ano.astype(str) + "-01")).sum()),
        "Sem VLMO em janeiro de t nem em t−1": int(am.vlmo_mes.isna().sum()),
        "PART_ADM acima de 1 (faltante)": int(am.part_obs.fillna("").str.startswith("acima").sum()),
        "Units convertidas em ações": int(am.part_obs.fillna("").str.startswith("units convertidas").sum()),
        "Units sem composição (faltante)": int((am.part_obs == "units sem composição").sum()),
        "Nº de ações em 31/12/t−1 pela DFP t−1": int(am.acoes_fonte.fillna("").str.startswith("DFP").sum()),
        "Nº de ações pelo FRE t−1 (linhas aprovadas até 31/12/t−1; t = 2020 e DFP zerada)": int(am.acoes_fonte.fillna("").str.startswith("FRE").sum()),
        "Nº de ações do painel em t−1 (escala não confirmada)": int((am.acoes_fonte == "painel em t−1").sum()),
        "Nº de ações do painel em t (escala não confirmada ou sem número, sem painel em t−1)": int((am.acoes_fonte == "painel em t").sum()),
        "Escala confirmada pelo nº do painel em t−1": int(am.acoes_escala.fillna("").str.contains("confirmada \\(painel em t−1").sum()),
        "Nº de ações em milhares, multiplicado por 1.000": int(am.acoes_escala.fillna("").str.startswith("×1.000").sum()),
        "Escala confirmada por outra referência (FRE t−2, LPA ou painel em t)": int((am.acoes_escala.fillna("").str.startswith("confirmada") & ~am.acoes_escala.fillna("").str.contains("painel em t−1")).sum()),
        "Saldo do VLMO suspeito de dupla contagem (triagem exploratória)": int(am.vlmo_suspeito.sum()),
        "  dos quais sem controlador": int(am.loc[am.SEMCTRL == 1, "vlmo_suspeito"].sum()),
        "REM_ACOES fora de 0 a 1 (faltante)": int((am.rem_fora % 2 == 1).sum()),
        "Parcela variável da remuneração fora de 0 a 1 (faltante)": int((am.rem_fora >= 2).sum()),
        "DFP t−1 do outro tipo (o do painel não existia em t−1)": sum(isinstance(x, str) and x != y and "predecessora" not in x
                                                                        for x, y in zip(am.dfp_tipo_t1, am.dfp_tipo)),
        "DFP t−1 da predecessora (casca na reorganização)": int(am.dfp_tipo_t1.fillna("").str.contains("predecessora").sum()),
        "GA_REC = 0 (conta 3.04.02 zerada)": int(am.ga_zero.sum()),
        "Conselho pelo FRE de t (estreia na bolsa em t)": int((am.fre_ano == am.ano).sum()),
        "CEO não identificado pelo código do cargo (CEO_CA faltante)": int(am.CEO_CA.isna().sum()),
    }
    tconf = pd.DataFrame({"empresas-ano": conf})

    # Gravação
    t15.to_csv(OUT / "tab15_tipo1_grupos.csv", **CSV)
    t16.to_csv(OUT / "tab16_modelo6.csv", **CSV)
    incl_plana = incl.reset_index()
    incl_plana.to_csv(OUT / "tab16b_inclinacoes_h8.csv", index=False, **CSV)
    texto = [c for c in t17.columns if c.endswith("medida") or c.endswith("decisão")]
    t17[texto] = t17[texto].fillna("")
    t17.to_csv(OUT / "tab17_robustez_h8.csv", **CSV)
    pd.concat({"bootstrap": t17b.reset_index().set_index("estimativa"),
               "retirada de uma empresa": t_loo.rename_axis("estimativa")}).to_csv(OUT / "tab17b_precisao_h8.csv", **CSV)
    t17c.to_csv(OUT / "tab17c_exploratorias_h8.csv", **CSV)
    medias = t15[[f"média: {g}" for g in ORDEM] + ["dif. sem controlador", "p sem controlador", "dif. estatal",
                                                    "p estatal", "dif. estatal indireta", "p estatal indireta",
                                                    "empresas-ano"]]
    medianas = t15[[f"mediana: {g}" for g in ORDEM]]
    ic_txt = "\n".join(f"- {v.replace('c_S', 'c × SEMCTRL')}: {r6.params[v]:.3f} (IC 95% {ic.loc[v, 0]:.3f} a "
                       f"{ic.loc[v, 1]:.3f}; p = {fmt_p(r6.pvalues[v])})"
                       for v in [x for m in MEDIDAS for x in (m + "c", m + "c_S")] + ["SEMCTRL"])
    rel = ["# Conflito entre gestores e acionistas (H8)\n\n",
           "Plano: `plano/PLANO_PRE_ANALISE.md`, seção 9 (registrado em 03/10/2026). Amostra de regressão de `src/analise.py` "
           f"(N = {len(a)}, {a.cnpj.nunique()} empresas); o Modelo 6 usa as empresas-ano com as três medidas "
           f"preenchidas: N = {int(r6.nobs)}, {r6.n_firmas} empresas, {int(r6.amostra.SEMCTRL.sum())} empresas-ano "
           f"sem controlador ({r6.amostra.loc[r6.amostra.SEMCTRL == 1, 'cnpj'].nunique()} empresas). Medidas por "
           "empresa-ano em `dados/processed/agencia_tipo1.csv`.\n\n"
           "Primeira execução: versão de 03/10/2026. Depois dela, a verificação independente achou e corrigiu erros de "
           "construção (pessoas sem CPF contadas como uma só; nº de ações de 2020 com linhas de capital de 2020; "
           "×1.000 indevido na Via Varejo 2020; DFP de casca na AES Brasil 2021). Nenhuma decisão mudou.\n\n",
           "## Decisão sobre H8\n", md(tdec), "\n",
           "A decisão usa só o p do erro agrupado a 5%, como no plano.\n\n",
           "## Modelo 6 (Q; MQO, EF de setor e ano, erro agrupado por empresa)\n",
           "PART_ADM, INDEP e GA_REC centradas na média da amostra do modelo; o coeficiente da medida é a "
           "inclinação nas empresas com controlador (b) e o da interação é a diferença nas sem controlador (c). "
           "*** p < 0,01; ** p < 0,05; * p < 0,10, pelo erro agrupado com referência normal (as estrelas usam "
           "o p sem arredondar). SEMCTRL compara com o controle privado empresas com as três medidas na média "
           "da amostra inteira.\n\n",
           md(t16), "\nIntervalos de 95%:\n", ic_txt, "\n\n",
           "Inclinação de cada medida em cada grupo (b e b + c):\n\n", md(incl_plana.set_index("medida")), "\n",
           f"SEMCTRL avaliado nas médias de cada grupo (sem controlador × controle privado): {semctrl_grupos[0]:.3f} "
           f"(ep {semctrl_grupos[1]:.3f}; p = {semctrl_grupos[2]:.3f}).\n\n",
           "Tamanho: c por desvio-padrão da medida nas empresas sem controlador, com o intervalo de 95% e o efeito "
           "mínimo detectável (80% de poder a 5%, 2,8 erros-padrão):\n\n", md(t_tam), "\n",
           "## Robustez R10 a R21\n",
           "b: inclinação com controlador; c: diferença nas sem controlador (interação); decisão pela regra de H8 "
           "aplicada à interação, com o sinal previsto de cada medida (REM_ACOES e GIRO: c > 0; CEO_CA: c < 0). "
           "Cada variação usa as empresas-ano da amostra de regressão com as suas próprias medidas preenchidas "
           "(por isso R12, R13, R14 e R20 têm N diferente do Modelo 6). Em R11, o VM/ativo é winsorizado, como "
           "em (i) e R2. Controles constantes na subamostra saem do modelo (R17: NM, N2, N1 e ESTATAL_IND; R18: "
           "ESTATAL e ESTATAL_IND).\n\n",
           md(t17), "\n",
           "Coeficientes de IGOVc, VOT, VOT², WEDGE e PIRAMIDE em R19: "
           + "; ".join(f"{v} = {r19.params[v]:.3f} (p = {r19.pvalues[v]:.3f})"
                       for v in ["IGOVc", "VOT", "VOT2", "WEDGE", "PIRAMIDE"] if v in r19.params) + ".\n\n",
           "## Precisão (fora do plano; não muda a decisão)\n",
           "Wild cluster bootstrap por empresa (pesos de Webb, B = 9.999): restrito (p_wcr) e não restrito "
           "(p_wcu), como na Tabela 14 de H5 a H7. p_holm: p das seis inclinações ajustado por Holm.\n\n",
           md(t17b, "{:.3f}"), "\n",
           "Retirada de uma empresa por vez (todas as empresas da amostra do Modelo 6):\n\n", md(t_loo), "\n",
           "## Análises exploratórias (feitas depois da primeira execução; não decidem hipótese)\n",
           "E1 e E2: triagem de dupla contagem no VLMO consolidado (saldo de janeiro igual a 2, 3 ou 4 vezes o "
           "saldo de um mês vizinho, sem movimentação que explique o salto; ver saldo_suspeito). E3: as empresas "
           "sem controlador em que conselho e diretoria têm mais da metade das ações. E4: conta 3.04.02 zerada "
           "porque a empresa lança as despesas gerais e administrativas em outra linha. E5: o código 39 "
           "(conselheiro que também é diretor) entra no conselho como não independente. E6: R12 na amostra comum.\n\n",
           md(t17c), "\n",
           "## Medidas de Tipo I por grupo (descritiva, seção 9.5)\n",
           "Médias por grupo e diferença de cada grupo em relação ao controle privado por MQO com EF de ano e erro "
           "agrupado por empresa, sem outros controles. GA_REC e GIRO winsorizadas. ESTATAL_IND = 1 em só duas "
           "empresas: o p dessa coluna não deve ser interpretado; o grupo estatal tem 11 empresas, e o erro "
           "agrupado com referência normal tende a subestimar a incerteza nessa coluna.\n\n", md(medias), "\n",
           "Medianas:\n\n", md(medianas), "\n",
           "Empresas-ano com cada medida preenchida, por grupo:\n\n", md(cobertura.astype(int)), "\n",
           "Correlações de Spearman (amostra de regressão, par a par):\n\n", md(corr, "{:.2f}"), "\n",
           "## Conferências da construção\n", md(tconf), "\n"]
    (OUT / "AGENCIA_TIPO1.md").write_text("".join(rel), encoding="utf-8")
    print(tdec.to_string())
    print(incl.round(3).to_string())
    print(t17.round(3).to_string())
    print(t17b.round(4).to_string())
    print(t_loo.to_string())
    print(t17c.round(3).to_string())
    print(t_tam.round(3).to_string(), semctrl_grupos)
    print(medias.round(3).to_string())
    print(tconf.to_string())


def fmt_p(p):
    """p com 3 casas; com 4 perto de 0,01, 0,05 e 0,10, para não parecer que cruzou o limiar."""
    return f"{p:.4f}" if any(abs(p - x) < 0.0005 for x in (0.01, 0.05, 0.10)) else f"{p:.3f}"


if __name__ == "__main__":
    import sys
    main(teste="--teste" in sys.argv)
