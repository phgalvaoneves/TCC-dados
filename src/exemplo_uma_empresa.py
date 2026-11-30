"""
Exemplo de extração para UMA empresa e UM ano (padrão: Petrobras, t = 2024).

Versão didática, que imprime cada passo. O pipeline completo, usado no piloto e na
base final, está em src/extracao.py (units, várias classes de PN, escala do nº de
ações, alertas).

Baixa os arquivos públicos da CVM e da B3, calcula as variáveis do TCC e
mostra de onde saiu cada número, para conferência manual.

Uso:
    python src/exemplo_uma_empresa.py
    python src/exemplo_uma_empresa.py --cnpj 33.000.167/0001-01 --ano 2024

Regra de datas (igual ao plano):
    - Q, ROA e preços:            ano t      (DFP t, COTAHIST t)
    - Propriedade (VOT, CFR):     ano t-1    (FRE t-1)
    - Governança (IGOV):          ano t-1    (arquivo CGVN t = exercício t-1)
    - Controles (tamanho, dívida): ano t-1   (coluna PENÚLTIMO da DFP t)
"""

import argparse
import io
import math
import zipfile
from pathlib import Path

import pandas as pd
import requests

from extracao import bloco_controlador  # mesma regra do pipeline completo (src/extracao.py)

CVM = "https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC"
B3 = "https://bvmf.bmfbovespa.com.br/InstDados/SerHist"
RAW = Path(__file__).resolve().parents[1] / "dados" / "raw"

# Itens do Informe do Código que ficam fora do IGOV:
#   1.1.1 "capital só com ações ON" -> é o próprio wedge (tornaria H3 circular)
#   1.2.1 acordos de acionistas     -> ligado à estrutura de controle
#   1.8.1, 1.8.2, 5.5.3             -> só se aplicam a estatais
ITENS_FORA_IGOV = {"1.1.1", "1.2.1", "1.8.1", "1.8.2", "5.5.3"}
PONTOS = {"Sim": 1.0, "Parcialmente": 0.5, "Não": 0.0}  # "Não se Aplica" sai do denominador


def baixar(url: str) -> Path:
    """Baixa o arquivo uma vez só e guarda em dados/raw/."""
    RAW.mkdir(parents=True, exist_ok=True)
    destino = RAW / url.rsplit("/", 1)[1]
    if not destino.exists():
        print(f"  baixando {url}")
        r = requests.get(url, timeout=600)
        r.raise_for_status()
        destino.write_bytes(r.content)
    return destino


def ler(zip_path: Path, nome_csv: str) -> pd.DataFrame:
    """CSVs da CVM: separador ';', codificação latin-1. Tudo como texto."""
    with zipfile.ZipFile(zip_path) as z:
        return pd.read_csv(z.open(nome_csv), sep=";", encoding="latin-1", dtype=str)


def num(s) -> float:
    return float(s) if pd.notna(s) else float("nan")


def conta(df: pd.DataFrame, cnpj: str, codigo: str, ordem: str = "ÚLTIMO") -> float:
    """Valor de uma conta da DFP em R$ (aplica a ESCALA_MOEDA)."""
    linha = df[(df.CNPJ_CIA == cnpj) & (df.CD_CONTA == codigo) & (df.ORDEM_EXERC == ordem)]
    if linha.empty:
        return float("nan")
    linha = linha.iloc[0]
    escala = 1000.0 if linha.ESCALA_MOEDA == "MIL" else 1.0
    return num(linha.VL_CONTA) * escala


def ultimo_preco(cotahist: Path, tickers: list[str]) -> dict:
    """Último fechamento do ano e nº de pregões com negócio (mercado à vista, TPMERC 010)."""
    out = {t: {"data": None, "preco": None, "dias": 0} for t in tickers}
    pregoes = set()
    with zipfile.ZipFile(cotahist) as z:
        nome = z.namelist()[0]
        for linha in io.TextIOWrapper(z.open(nome), encoding="latin-1"):
            if not linha.startswith("01"):
                continue
            pregoes.add(linha[2:10])
            cod = linha[12:24].strip()
            if cod in out and linha[24:27] == "010":
                fatcot = int(linha[210:217])
                out[cod].update(
                    data=linha[2:10],
                    preco=int(linha[108:121]) / 100 / fatcot,  # PREULT, 2 casas implícitas
                    dias=out[cod]["dias"] + 1,
                    especi=linha[39:49],
                )
    for t in out:
        out[t]["pregoes_ano"] = len(pregoes)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cnpj", default="33.000.167/0001-01")  # Petrobras
    ap.add_argument("--ano", type=int, default=2024)
    a = ap.parse_args()
    cnpj, t = a.cnpj, a.ano

    print("1) Baixando arquivos (ficam em dados/raw/)")
    fca = baixar(f"{CVM}/FCA/DADOS/fca_cia_aberta_{t}.zip")
    fre = baixar(f"{CVM}/FRE/DADOS/fre_cia_aberta_{t-1}.zip")
    dfp = baixar(f"{CVM}/DFP/DADOS/dfp_cia_aberta_{t}.zip")
    dfp_ant = baixar(f"{CVM}/DFP/DADOS/dfp_cia_aberta_{t-1}.zip")
    cgvn = baixar(f"{CVM}/CGVN/DADOS/cgvn_cia_aberta_{t}.zip")
    cot = baixar(f"{B3}/COTAHIST_A{t}.ZIP")

    # ---------------- FCA: cadastro, tickers, segmento ----------------
    geral = ler(fca, f"fca_cia_aberta_geral_{t}.csv")
    geral = geral[geral.CNPJ_Companhia == cnpj].iloc[0]
    vm = ler(fca, f"fca_cia_aberta_valor_mobiliario_{t}.csv")
    vm = vm[(vm.CNPJ_Companhia == cnpj) & vm.Codigo_Negociacao.notna()]
    tick_on = vm[vm.Valor_Mobiliario == "Ações Ordinárias"].Codigo_Negociacao.tolist()
    tick_pn = vm[vm.Valor_Mobiliario == "Ações Preferenciais"].Codigo_Negociacao.tolist()

    # ---------------- FRE t-1: bloco controlador ----------------
    idx = ler(fre, f"fre_cia_aberta_{t-1}.csv")
    idx = idx[idx.CNPJ_CIA == cnpj]
    pa = ler(fre, f"fre_cia_aberta_posicao_acionaria_{t-1}.csv")
    pa = pa[pa.CNPJ_Companhia == cnpj]
    versao_fre = pa.Versao.iloc[0]
    doc_fre = idx[idx.VERSAO == versao_fre].iloc[0]
    diretos, _ = bloco_controlador(pa)
    bloco = diretos[diretos.no_bloco]
    vot = bloco.Percentual_Acao_Ordinaria_Circulacao.astype(float).sum()
    cfr = bloco.Percentual_Total_Acoes_Circulacao.astype(float).sum()
    so_s = diretos[diretos.Acionista_Controlador == "S"]
    vot_s = so_s.Percentual_Acao_Ordinaria_Circulacao.astype(float).sum()
    cfr_s = so_s.Percentual_Total_Acoes_Circulacao.astype(float).sum()

    # ---------------- DFP t: contas e nº de ações ----------------
    bpa = ler(dfp, f"dfp_cia_aberta_BPA_con_{t}.csv")
    bpp = ler(dfp, f"dfp_cia_aberta_BPP_con_{t}.csv")
    dre = ler(dfp, f"dfp_cia_aberta_DRE_con_{t}.csv")
    dre_ant = ler(dfp_ant, f"dfp_cia_aberta_DRE_con_{t-1}.csv")
    cap = ler(dfp, f"dfp_cia_aberta_composicao_capital_{t}.csv")
    cap = cap[cap.CNPJ_CIA == cnpj].iloc[0]
    idx_dfp = ler(dfp, f"dfp_cia_aberta_{t}.csv")
    doc_dfp = idx_dfp[idx_dfp.CNPJ_CIA == cnpj].sort_values("VERSAO").iloc[-1]

    AT = conta(bpa, cnpj, "1")
    AC = conta(bpa, cnpj, "1.01")
    EST = conta(bpa, cnpj, "1.01.04")
    PC = conta(bpp, cnpj, "2.01")
    PNC = conta(bpp, cnpj, "2.02")
    EBIT = conta(dre, cnpj, "3.05")
    AT_ant = conta(bpa, cnpj, "1", "PENÚLTIMO")
    DIV_ant = conta(bpp, cnpj, "2.01.04", "PENÚLTIMO") + conta(bpp, cnpj, "2.02.01", "PENÚLTIMO")
    IMOB_ant = conta(bpa, cnpj, "1.02.03", "PENÚLTIMO")
    REC_ant = conta(dre, cnpj, "3.01", "PENÚLTIMO")
    REC_ant2 = conta(dre_ant, cnpj, "3.01", "PENÚLTIMO")

    n_on = int(cap.QT_ACAO_ORDIN_CAP_INTEGR) - int(cap.QT_ACAO_ORDIN_TESOURO)
    n_pn = int(cap.QT_ACAO_PREF_CAP_INTEGR) - int(cap.QT_ACAO_PREF_TESOURO)

    # ---------------- COTAHIST t: preços de fim de ano ----------------
    precos = ultimo_preco(cot, tick_on + tick_pn)
    p_on = precos[tick_on[0]]["preco"] if tick_on else None
    p_pn = precos[tick_pn[0]]["preco"] if tick_pn else 0.0
    liq = max(v["dias"] / v["pregoes_ano"] for v in precos.values())

    # ---------------- CGVN (arquivo t = exercício t-1) ----------------
    idx_cg = ler(cgvn, f"cgvn_cia_aberta_{t}.csv")
    doc_cg = idx_cg[idx_cg.CNPJ_Companhia == cnpj].sort_values("Versao").iloc[-1]
    pr = ler(cgvn, f"cgvn_cia_aberta_praticas_{t}.csv")
    pr = pr[(pr.CNPJ_Companhia == cnpj) & (pr.ID_Documento == doc_cg.ID_Documento)]

    def igov(df):
        aplic = df[df.Pratica_Adotada.isin(PONTOS)]
        return aplic.Pratica_Adotada.map(PONTOS).sum() / len(aplic), len(aplic)

    igov_54, n54 = igov(pr)
    igov_final, nfin = igov(pr[~pr.ID_Item.isin(ITENS_FORA_IGOV)])

    # ---------------- Variáveis ----------------
    VM_ON, VM_PN = n_on * p_on, n_pn * p_pn
    VM = VM_ON + VM_PN
    Q = (VM + PC + PNC - (AC - EST)) / AT
    ROA = EBIT / ((AT + AT_ant) / 2)
    estatal = geral.Especie_Controle_Acionario.startswith("Estatal")

    bi = lambda x: f"R$ {x/1e9:,.2f} bi"
    print(f"\n=== {geral.Nome_Empresarial} | CNPJ {cnpj} | CVM {geral.Codigo_CVM} | t = {t} ===")
    print(f"Setor: {geral.Setor_Atividade} | Controle (FCA): {geral.Especie_Controle_Acionario}")
    print(f"Tickers ON {tick_on} PN {tick_pn} | Segmento (FCA): {vm.Segmento.iloc[0]}")

    print(f"\n-- Propriedade: FRE {t-1}, versão {versao_fre} (ID_DOC {doc_fre.ID_DOC}, recebido {doc_fre.DT_RECEB})")
    print(diretos[["Acionista", "Percentual_Acao_Ordinaria_Circulacao",
                   "Percentual_Total_Acoes_Circulacao", "Acionista_Controlador", "no_bloco"]].to_string(index=False))
    print(f"Só quem está marcado 'S':  VOT {vot_s:.3f}%  CFR {cfr_s:.3f}%  WEDGE {vot_s-cfr_s:.3f} p.p.")
    print(f"Bloco (com controladas):   VOT {vot:.3f}%  CFR {cfr:.3f}%  WEDGE {vot-cfr:.3f} p.p.  <- usado no TCC")

    print(f"\n-- DFP {t} consolidada (ID_DOC {doc_dfp.ID_DOC}, versão {doc_dfp.VERSAO}, recebida {doc_dfp.DT_RECEB})")
    for nome, v in [("1 Ativo Total", AT), ("1.01 Ativo Circulante", AC), ("1.01.04 Estoques", EST),
                    ("2.01 Passivo Circulante", PC), ("2.02 Passivo Não Circulante", PNC),
                    ("3.05 EBIT", EBIT), (f"1 Ativo Total {t-1}", AT_ant)]:
        print(f"  {nome:32s} {bi(v)}")
    print(f"  Ações ON em circulação  {n_on:,} (integralizadas {int(cap.QT_ACAO_ORDIN_CAP_INTEGR):,} - tesouraria {int(cap.QT_ACAO_ORDIN_TESOURO):,})")
    print(f"  Ações PN em circulação  {n_pn:,} (integralizadas {int(cap.QT_ACAO_PREF_CAP_INTEGR):,} - tesouraria {int(cap.QT_ACAO_PREF_TESOURO):,})")

    print(f"\n-- COTAHIST {t} (B3)")
    for tk, v in precos.items():
        print(f"  {tk}: fechamento {v['preco']:.2f} em {v['data']} | negociou em {v['dias']}/{v['pregoes_ano']} pregões | ESPECI '{v.get('especi','')}'")

    print(f"\n-- CGVN arquivo {t} = exercício {doc_cg.Data_Fim_Exercicio_Social} (ID {doc_cg.ID_Documento}, entregue {doc_cg.Data_Entrega})")
    print(pr.Pratica_Adotada.value_counts().to_string())

    print("\n=== VARIÁVEIS FINAIS ===")
    print(f"Valor de mercado  = {n_on:,} x {p_on:.2f} + {n_pn:,} x {p_pn:.2f} = {bi(VM)}")
    print(f"Q de Tobin        = ({bi(VM)} + {bi(PC)} + {bi(PNC)} - ({bi(AC)} - {bi(EST)})) / {bi(AT)} = {Q:.3f}")
    print(f"ROA               = {bi(EBIT)} / média({bi(AT_ant)}; {bi(AT)}) = {ROA:.4f}")
    print(f"VOT (t-1)         = {vot:.3f}%")
    print(f"CFR (t-1)         = {cfr:.3f}%")
    print(f"WEDGE (t-1)       = {vot-cfr:.3f} p.p.")
    print(f"IGOV (t-1)        = {igov_final:.4f}  ({nfin} práticas aplicáveis; com os 54 itens seria {igov_54:.4f} sobre {n54})")
    print(f"ESTATAL           = {int(estatal)}   SEMCTRL = {int(bloco.empty)}")
    print(f"Tamanho (t-1)     = ln({AT_ant:,.0f}) = {math.log(AT_ant):.3f}")
    print(f"Alavancagem (t-1) = (2.01.04 + 2.02.01) / AT = {DIV_ant/AT_ant:.4f}")
    print(f"Tangibilidade(t-1)= 1.02.03 / AT = {IMOB_ant/AT_ant:.4f}")
    print(f"Crescimento (t-1) = ln({REC_ant/1e9:,.1f} / {REC_ant2/1e9:,.1f}) = {math.log(REC_ant/REC_ant2):.4f}")
    print(f"Liquidez          = {liq:.0%} dos pregões (filtro: >= 50%)")


if __name__ == "__main__":
    main()
