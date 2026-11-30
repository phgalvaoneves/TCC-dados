"""
Núcleo do pipeline: extrai as variáveis do TCC para uma lista de empresas e anos.

Tudo vem de arquivos públicos (CVM e B3). Cada firma-ano sai com uma coluna
`alertas`, que lista o que precisa de conferência manual.

Regra de datas (igual ao plano):
    - Q, ROA, preços e nº de ações:   ano t   (DFP t, COTAHIST t)
    - Propriedade (VOT, CFR, WEDGE):  ano t-1 (FRE t-1, última versão)
    - Governança (IGOV):              ano t-1 (arquivo CGVN t = exercício t-1)
    - Controles:                      ano t-1 (coluna PENÚLTIMO da DFP t)
"""

import io
import math
import re
import zipfile
from functools import lru_cache
from pathlib import Path

import pandas as pd
import requests

CVM = "https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC"
B3 = "https://bvmf.bmfbovespa.com.br/InstDados/SerHist"
RAIZ = Path(__file__).resolve().parents[1]
RAW = RAIZ / "dados" / "raw"

IGNORAR = {"Outros", "Ações Tesouraria"}
# Itens do Informe do Código fora do IGOV: 1.1.1 é o próprio wedge, 1.2.1 trata de
# acordos de acionistas (estrutura de controle) e 1.8.1, 1.8.2 e 5.5.3 só valem para estatais.
ITENS_FORA_IGOV = {"1.1.1", "1.2.1", "1.8.1", "1.8.2", "5.5.3"}
PONTOS = {"Sim": 1.0, "Parcialmente": 0.5, "Não": 0.0}
# Nomes abreviados que o FCA usa só na versão "Emp. Adm. Part. - ..." do setor.
SETOR_ABREVIADO = {"Máqs., Equip., Veíc. e Peças": "Máquinas, Equipamentos, Veículos e Peças",
                   "Const. Civil, Mat. Const. e Decoração": "Construção Civil, Mat. Constr. e Decoração"}
SETORES_FINANCEIROS = re.compile(r"banc|intermedia|seguradora|arrendamento|securitiza|crédito imob|bolsa", re.I)

# Entes públicos brasileiros, agregados por controle comum (art. 116 da Lei 6.404).
# Só veículos do próprio ente: gestoras de fundos de terceiros (BB DTVM, Caixa DTVM)
# e fundos de pensão (Previ, Petros) ficam de fora.
FEDERAL = re.compile(r"^uni[aã]o(\s+f\w*)?\s*(\(.*\))?$|banco nacional de desenvolvimento|\bbndes\b|bndespar"  # inclui "UNIÃO FDERAL"
                     r"|fundo nacional de desenvolvimento|^banco do nordeste|fghab|caixa econ[oô]mica federal"
                     r"|financiadora de estudos e projetos|\bfinep\b|tesouro nacional", re.I)
ESTADUAL = re.compile(r"(?:estado|governo do estado|fazenda do estado) d[eo] ([a-zà-ú ]+?)(?:\s*\(|$|\s*-)", re.I)
VEICULOS_ESTADUAIS = {"companhia paulista de parcerias": "SÃO PAULO",
                      "companhia do metropolitano de são paulo": "SÃO PAULO"}  # Metrô (97% da Fazenda de SP), na EMAE
MUNICIPAL = re.compile(r"munic[ií]pio d[eo]|prefeitura", re.I)

# Teto estatutário de votos por acionista (o FRE não registra): cnpj -> (teto %, primeiro t).
# Eletrobras: Lei 14.182/2021, vigente após a desestatização de jun/2022 (FRE 2022 -> t = 2023).
# Copel: estatuto após a oferta de ago/2023 (FRE 2023 -> t = 2024). Embraer: art. 14 do estatuto.
TETO_VOTO = {"00.001.180/0001-26": (10.0, 2023), "76.483.817/0001-20": (10.0, 2024),
             "07.689.002/0001-89": (5.0, 2000)}

# PN com múltiplo dos direitos econômicos da ON (estatuto): usado para precificar a ON sem negócio.
# Azul: cada PN = 75 ON (convertidas nessa razão em 2025). GOL: "super PN" = 35 ON.
# Track & Field: cada PN = 10 ON em direitos econômicos, e a PN também vota.
RAZAO_ECONOMICA_PN = {"09.305.994/0001-29": 75.0, "06.164.253/0001-87": 35.0, "59.418.806/0001-47": 10.0}
PN_COM_VOTO = {"59.418.806/0001-47"}

# Acordos de acionistas VERIFICADOS como acordos de controle: os signatários entram no bloco
# mesmo sem a marca "S". A flag de acordo do FRE sozinha não basta: na JBS ela continua "S" para
# o BNDESPar, mas o acordo deixou de valer em 01/01/2020 (Fato Relevante da JBS).
# cnpj -> (signatários que entram no bloco, primeiro e último ano t em que o acordo vale no início
# do ano). Cada linha foi conferida no acordo arquivado na CVM (IPE) ou no quadro de acordos do
# FRE; fonte e observação em dados/log_revisao_manual.csv.
ACORDOS_CONTROLE = {
    "42.150.391/0001-70": (r"petr[oó]leo brasileiro|petrobras", 2000, 2100),   # Braskem: Novonor + Petrobras
    "07.526.557/0001-00": (r"zerrenner|ambrew", 2000, 2100),                   # Ambev: AB InBev + FAHZ
    "83.878.892/0001-55": (r"celos|funda[cç][aã]o celesc", 2000, 2100),        # Celesc: Estado de SC + CELOS (2015)
    "59.717.553/0001-02": (r"ostrowiecki|dragon gem|feder|poroger", 2000, 2022),  # Multilaser: 4 núcleos familiares até 30/11/2022
    "24.230.275/0001-80": (r"cyrela|uchoa luna|uhlendorff", 2000, 2100),       # Plano & Plano: acordo de 30/06/2020 (6 anos)
    "27.093.558/0001-15": (r"nacht|snow petrel|sun fundo|scg fundo|sullair", 2000, 2100),  # Mills: família Nacht + SCG/Sun + Sullair (2019); Axxon fora
    "04.752.991/0001-10": (r"mares guia|emrich|gaetani|tmg|emvest", 2000, 2023),  # Biomm: acordo de controladores até 27/10/2023
    "45.453.214/0001-51": (r"bmk|bpl brazil", 2000, 2100),                     # Profarma: BMK + BPL votam em bloco (2014, até 2034)
    "12.181.987/0001-77": (r"even construtora|melnick participa", 2000, 2024),  # Melnick: Even + Melnick Participações até 15/04/2024
    "08.534.605/0001-74": (r"ap energias|amaral figueiredo|caetit", 2022, 2100),  # Renova: 1º aditivo de 11/11/2021
    "45.987.245/0001-92": (r"jv educa|fairfax|guilherme affonso ferreira", 2021, 2100),  # Bahema: acordo de 15/12/2020
    "06.047.087/0001-39": (r"moll|larragoiti|de segur\b|sulasapar|lako part|sulaver|sularis|sultaso|sulemisa|delta fm|chardonnay|piemonte|riesling|videiras",
                           2023, 2100),                                          # Rede D'Or: acordo SASA (Moll + Larragoiti), eficaz em 26/12/2022
    "33.042.730/0001-04": (r"vicunha|rio iaco|cfl ana", 2023, 2100),          # CSN: Vicunha + CFL Ana (30/03/2023), voto na eleição do conselho
    "67.620.377/0001-14": (r"vdq|salic", 2000, 2100),                         # Minerva: VDQ + SALIC, reunião prévia vinculante (2015-2031)
    "42.500.384/0001-51": (r"tarpon|lambda|alpha brazil", 2023, 2100),        # Serena: controladores + Actis (27/06/2022)
    "10.215.988/0001-60": (r"guerra de resende|rcc participa|sf 166|pingnatti|memoria porto|enterprise holdings", 2000, 2022),  # Locamerica
    "09.347.516/0001-81": (r"vesuvius|globo comunica", 2024, 2100),           # Eletromidia: Vesuvius + Globo (03/08/2023)
    "02.846.056/0001-97": (r"itaúsa|itausa|sincro|soares penido|sucea|votorantim", 2023, 2100),  # CCR: acordo de 12/09/2022
    "10.285.590/0001-08": (r".*", 2021, 2021),                                 # Soma 2021: acordo para "preservar o Controle" (19 signatários)
    "12.528.708/0001-07": (r"alexandre sarnes negr|c[aá]ssio cancela", 2022, 2023),  # Aeris: reunião prévia, voto em bloco
    "02.387.241/0001-60": (r"arduini|koranyi", 2020, 2020),                    # Rumo 2020: Julia Arduini vota com a Cosan "como um só bloco"
    "33.958.695/0001-78": (r"anibal do vale|barra f", 2020, 2100),             # Unipar: votam conforme a Vila Velha (Anibal até 03/2023; Barra FIM desde 12/2022)
}

# Marcações de "participante de acordo" no FRE que não valem como bloco de voto, conferidas na
# fonte (lote C): signatário que já não é parte, acordo de proteção ou assinado depois de t-1.
# cnpj -> (nomes; ".*" = todos, primeiro e último ano t).
ACORDO_NAO_VALE = {
    "09.114.805/0001-30": (r"dyna ii", 2000, 2100),        # Oceanpact: o acordo do DYNA II acabou no IPO (fev/2021)
    "34.274.233/0001-02": (r"\bgic\b|government of singapore", 2000, 2100),  # Vibra: GIC marcada por erro
    "12.091.809/0001-55": (r".*", 2024, 2024),             # Brava: acordo de 17/05/2024, depois de t-1
    "08.078.847/0001-09": (r".*", 2000, 2100),             # LPS: acordo com o Itaú é só de proteção (100 ações)
}

# Gestoras de recursos de terceiros nunca são controladoras: a marcação "S" delas é erro de
# preenchimento (BlackRock na CCR, Cogna, Iguatemi e Natura; Norges Bank na Iguatemi; Dynamo na
# Cyrela e na CM Hospitalar; Safra Asset na Trisul). Vale para todas as empresas e anos.
GESTORAS = r"blackrock|norges bank|dynamo adm|dynamo internacional|safra asset|vanguard group"

# Empresa nova que sucede outra numa reorganização: os valores de t-1 vêm da predecessora
# quando a DFP da nova traz o ano anterior de uma casca (AES Brasil 2021: ativo de R$ 500).
PREDECESSORA = {"37.663.076/0001-07": "04.128.563/0001-10"}  # AES Brasil <- AES Tietê

# Acionistas marcados "S" no FRE que NÃO são do bloco (erro de preenchimento ou acordo extinto),
# conferidos na fonte primária. cnpj -> (nomes, primeiro e último ano t).
EXCLUIR_DO_BLOCO = {
    "02.846.056/0001-97": (r"blackrock", 2000, 2100),                         # CCR: BlackRock marcada S no FRE 2023 por erro
    "02.800.026/0001-40": (r"blackrock", 2000, 2100),                         # Cogna: BlackRock marcada S por erro (sem acordo)
    "02.998.611/0001-04": (r"centrais el[eé]tricas brasileiras|eletrobras", 2024, 2024),  # ISA Energia: Eletrobras S só no FRE 2023
    "10.338.320/0001-00": (r"previ|caixa de previd", 2000, 2100),    # Afluente: Previ marcada S na cadeia da Neoenergia; acordo não é de controle
    "15.139.629/0001-94": (r"previ|caixa de previd", 2000, 2100),    # Coelba: idem
    "06.047.087/0001-39": (r"hpt ii", 2022, 2022),                   # Rede D'Or 2022: o FRE 2021 copia a tabela da companhia como cadeia do HPT II (Carlyle)
    "09.347.516/0001-81": (r"^(?!.*vesuvius).*$", 2021, 2022),                # Eletromidia: marcas S de acordos extintos no IPO
}

# Veículos do mesmo grupo que o FRE de alguns anos não liga ao controlador pela cadeia
# (a ligação aparece no FRE de outro ano). cnpj -> nomes que entram no bloco.
GRUPO_MANUAL = {
    "61.584.140/0001-49": r"energisa",  # Rede Energia: Energisa Participações Minoritárias (cadeia só no FRE 2023)
}


def grupo_publico(nome) -> str | None:
    """Chave do ente público que controla o acionista, ou None."""
    n = str(nome).strip()
    if FEDERAL.search(n):
        return "União"
    if re.search(r"distrito federal", n, re.I):
        return "Estado: DISTRITO FEDERAL"
    m = ESTADUAL.search(n)
    if m:
        return "Estado: " + m.group(1).strip().upper()
    for veiculo, estado in VEICULOS_ESTADUAIS.items():
        if veiculo in n.lower():
            return "Estado: " + estado
    if MUNICIPAL.search(n):
        return "Município: " + n.upper()
    return None


# ---------------------------------------------------------------- arquivos

def baixar(url: str) -> Path:
    """Baixa uma vez só e guarda em dados/raw/."""
    RAW.mkdir(parents=True, exist_ok=True)
    destino = RAW / url.rsplit("/", 1)[1]
    if not destino.exists():
        print(f"  baixando {url}")
        r = requests.get(url, timeout=600)
        r.raise_for_status()
        destino.write_bytes(r.content)
    return destino


@lru_cache(maxsize=None)
def ler(conjunto: str, ano: int, sufixo: str = "") -> pd.DataFrame:
    """Lê um CSV da CVM. Ex.: ler('FRE', 2023, 'posicao_acionaria')."""
    zip_path = baixar(f"{CVM}/{conjunto}/DADOS/{conjunto.lower()}_cia_aberta_{ano}.zip")
    nome = f"{conjunto.lower()}_cia_aberta_{sufixo + '_' if sufixo else ''}{ano}.csv"
    with zipfile.ZipFile(zip_path) as z:
        return pd.read_csv(z.open(nome), sep=";", encoding="latin-1", dtype=str)


@lru_cache(maxsize=None)
def cotacoes(ano: int) -> tuple[pd.DataFrame, list[str]]:
    """
    Lê o COTAHIST do ano (mercado à vista, TPMERC 010) e devolve, por ticker:
    último fechamento, data, nº de dias com negócio, classe (ESPECI) e segmento.
    """
    zip_path = baixar(f"{B3}/COTAHIST_A{ano}.ZIP")
    ult, dias, pri, pregoes = {}, {}, {}, set()
    with zipfile.ZipFile(zip_path) as z:
        for linha in io.TextIOWrapper(z.open(z.namelist()[0]), encoding="latin-1"):
            if not linha.startswith("01"):
                continue
            data = linha[2:10]
            pregoes.add(data)
            if linha[24:27] != "010":
                continue
            tk = linha[12:24].strip()
            dias[tk] = dias.get(tk, 0) + 1
            pri[tk] = min(pri.get(tk, data), data)
            # O COTAHIST não vem ordenado por data (≈160 mil quebras de ordem em 2022): guarda o
            # registro do pregão mais recente, e não o último lido.
            if tk not in ult or data >= ult[tk][0]:
                ult[tk] = (data, int(linha[108:121]) / 100 / int(linha[210:217]), linha[39:49], linha[230:242])
    df = pd.DataFrame(
        [(tk, d, p, esp, isin, dias[tk], pri[tk]) for tk, (d, p, esp, isin) in ult.items()],
        columns=["ticker", "data", "preco", "especi", "isin", "dias", "primeiro"],
    )
    df["classe"] = df.especi.str[:3].str.strip()        # ON, PN, PNA, PNB, UNT, ...
    df["segmento"] = df.especi.str[7:10].str.strip()     # NM, N2, N1, MA; vazio = Básico
    return df, sorted(pregoes)


@lru_cache(maxsize=None)
def saltos_inicio(ano: int) -> dict:
    """Maior salto de preço de um pregão para o seguinte, por ticker, entre janeiro e abril de
    `ano` (fechamento seguinte ÷ anterior). Um salto perto de 1/10 é desdobramento de 10 para 1;
    perto de 25, grupamento de 25 para 1. Serve para achar eventos entre 31/12 e a entrega da DFP."""
    zip_path = baixar(f"{B3}/COTAHIST_A{ano}.ZIP")
    serie = {}
    with zipfile.ZipFile(zip_path) as z:
        for linha in io.TextIOWrapper(z.open(z.namelist()[0]), encoding="latin-1"):
            if not linha.startswith("01") or linha[24:27] != "010" or linha[2:10] > f"{ano}0430":
                continue
            tk = linha[12:24].strip()
            serie.setdefault(tk, []).append((linha[2:10], int(linha[108:121]) / 100 / int(linha[210:217])))
    saltos = {}
    for tk, v in serie.items():
        v.sort()
        razoes = [(b[1] / a[1], b[0]) for a, b in zip(v, v[1:]) if a[1] > 0]
        if razoes:
            saltos[tk] = max(razoes, key=lambda x: abs(math.log(x[0])))
    return saltos


# ---------------------------------------------------------------- regras

def conta(df: pd.DataFrame, codigo: str, ordem: str = "ÚLTIMO") -> float:
    """Valor da conta em R$ (aplica ESCALA_MOEDA)."""
    linha = df[(df.CD_CONTA == codigo) & (df.ORDEM_EXERC == ordem)]
    if linha.empty:
        return float("nan")
    linha = linha.iloc[0]
    return float(linha.VL_CONTA) * (1000.0 if linha.ESCALA_MOEDA == "MIL" else 1.0)


def _pct(valor) -> float:
    return float(valor) if pd.notna(valor) and str(valor).strip() else 0.0


def bloco_controlador(pa: pd.DataFrame, cnpj: str | None = None, ano: int | None = None) -> tuple[pd.DataFrame, str]:
    """
    Recebe a posição acionária (FRE) de UMA empresa e devolve os acionistas diretos com:
      - `no_bloco`: faz parte do bloco controlador;
      - `referencia`: em empresa SEM controlador, o maior bloco de voto (para VOT/CFR);
      - `fator_cadeia`: fração do fluxo de caixa desse acionista que chega aos
        controladores finais, multiplicando as participações ao longo da cadeia (pirâmide);
      - `grupo`: ente público que controla o acionista (União, Estado de X), se houver.

    Ordem das regras:
      1. marcados 'S' + controlados por eles em cadeia (>= 50% das ON)
         + outros veículos do mesmo ente público (ex.: BNDES e BNDESPar junto com a União)
         + signatários de acordo de controle VERIFICADO (tabela ACORDOS_CONTROLE);
      2. sem 'S': ente público agregado ou acionista com >= 50% das ON;
      3. senão: sem controlador. A referência é o maior bloco de voto: o maior ente
         agregado, o maior acionista ou a soma dos signatários de acordo, o que for maior.
    """
    filhos = {}
    for r in pa.itertuples():
        filhos.setdefault(r.ID_Acionista_Relacionado, []).append(r)

    def controlado_por(id_acionista, chaves, nivel=0):
        """Se o acionista é controlado (>= 50% das ON, em cadeia) por alguém cuja identidade está em
        `chaves`. O "S" das linhas de cadeia marca o controlador do VEÍCULO, não o da companhia:
        por isso a ligação tem de ser com um marcado S da própria companhia (ou um controlador
        final dele), e não com qualquer "S" da cadeia (erro achado na auditoria: Engie, SLC, Hypera,
        Multilaser, Alpargatas...)."""
        if nivel > 15:
            return False
        for f in filhos.get(id_acionista, []):
            if f.Acionista in IGNORAR or _pct(f.Percentual_Acao_Ordinaria_Circulacao) < 50:
                continue
            if _chave(f) in chaves or controlado_por(f.ID_Acionista, chaves, nivel + 1):
                return True
        return False

    def acima(r):
        return [f for f in filhos.get(r.ID_Acionista, [])
                if f.Acionista not in IGNORAR and _chave(f) != _chave(r)]

    def controladores(r):
        """Quem controla este elo: marcados 'S' (ou, sem 'S', quem tem >= 50% das ON).
        Só vale se somarem >= 50% dos votos do elo; abaixo disso (ex.: Iberdrola, Casino)
        o elo é tratado como controlador final. Ente público também é final."""
        if grupo_publico(r.Acionista):
            return []
        a = acima(r)
        ctrl = [f for f in a if f.Acionista_Controlador == "S"] or \
               [f for f in a if _pct(f.Percentual_Acao_Ordinaria_Circulacao) >= 50]
        return ctrl if sum(_pct(f.Percentual_Acao_Ordinaria_Circulacao) for f in ctrl) >= 50 else []

    def finais(r, visitados=frozenset(), nivel=0):
        """Controladores finais (pessoas, entes públicos, companhias sem controlador) no topo da cadeia."""
        ctrl = controladores(r)
        if not ctrl or r.ID_Acionista in visitados or nivel > 15:
            return {_chave(r)}, nivel
        chaves, prof = set(), nivel
        for f in ctrl:
            c, p = finais(f, visitados | {r.ID_Acionista}, nivel + 1)
            chaves |= c
            prof = max(prof, p)
        return chaves, prof

    def fracao(r, alvo, visitados=frozenset(), nivel=0):
        """Fração do capital deste acionista que pertence aos controladores finais `alvo`,
        somando TODOS os caminhos (inclusive por veículos marcados 'N' da mesma família,
        como a NGP na Alupar)."""
        if _chave(r) in alvo:
            return 1.0
        a = acima(r)
        if not a or r.ID_Acionista in visitados or nivel > 15:
            return 0.0
        return sum(_pct(f.Percentual_Total_Acoes_Circulacao) / 100 * fracao(f, alvo, visitados | {r.ID_Acionista}, nivel + 1)
                   for f in a)

    def fator_cadeia(r):
        alvo, prof = finais(r)
        return fracao(r, alvo), prof

    def ente_acima(id_acionista, nivel=0):
        """Ente público que controla este acionista pela cadeia, em qualquer nível
        (ex.: Taesa <- Cemig <- Estado de MG; Renova <- Cemig GT <- Cemig <- Estado de MG)."""
        if nivel > 15:
            return None
        for f in filhos.get(id_acionista, []):
            if f.Acionista in IGNORAR:
                continue
            if not (f.Acionista_Controlador == "S" or _pct(f.Percentual_Acao_Ordinaria_Circulacao) >= 50):
                continue
            if grupo_publico(f.Acionista):
                return grupo_publico(f.Acionista)
            acima = ente_acima(f.ID_Acionista, nivel + 1)
            if acima:
                return acima
        return None

    diretos = pa[pa.ID_Acionista_Relacionado.isna()]
    d = diretos[~diretos.Acionista.isin(IGNORAR)].copy()
    d["pct_on"] = d.Percentual_Acao_Ordinaria_Circulacao.map(_pct).astype(float)
    d["pct_total"] = d.Percentual_Total_Acoes_Circulacao.map(_pct).astype(float)
    d["pct_pn"] = d.Percentual_Acao_Preferencial_Circulacao.map(_pct).astype(float)
    # Percentuais declarados às vezes não batem com as quantidades (Coelba: % das ON calculado
    # sobre o total; Omega: linhas de versão antiga com 50 ações "= 50%"). Se a soma dos
    # percentuais diretos foge de 100% ou algum percentual difere do calculado pelas quantidades,
    # recalcula tudo pelas quantidades (denominador: todas as linhas diretas, inclusive Outros e Tesouraria).
    recalculado = False
    q = {c: diretos[f"Quantidade_{c}_Circulacao"].map(_pct) for c in ("Acao_Ordinaria", "Acao_Preferencial", "Total_Acoes")}
    tot = {c: v.sum() for c, v in q.items()}
    if tot["Acao_Ordinaria"] > 0 and len(d):
        on_q = q["Acao_Ordinaria"].loc[d.index] / tot["Acao_Ordinaria"] * 100
        soma_decl = diretos.Percentual_Acao_Ordinaria_Circulacao.map(_pct).sum()
        if abs(soma_decl - 100) > 1.5 or (on_q - d.pct_on).abs().max() > 2:
            recalculado = True
            d["pct_on"] = on_q
            if tot["Acao_Preferencial"] > 0:
                d["pct_pn"] = q["Acao_Preferencial"].loc[d.index] / tot["Acao_Preferencial"] * 100
            if tot["Total_Acoes"] > 0:
                d["pct_total"] = q["Total_Acoes"].loc[d.index] / tot["Total_Acoes"] * 100
    d["pct_recalculado"] = recalculado
    if d.empty:
        vazias = dict(pct_recalculado=False, marcado_s=False, gestora_s=False, cadeia_s=False, acordo=False, acordo_verificado=False, grupo=None,
                      ente_acima=None, fator_cadeia=1.0, profundidade=0, no_bloco=False, referencia=False)
        return d.assign(**vazias), "sem acionistas diretos no FRE"
    d["marcado_s"] = d.Acionista_Controlador == "S"
    gestora = d.marcado_s & d.Acionista.str.contains(GESTORAS, case=False, regex=True, na=False)
    d["gestora_s"] = gestora
    d["marcado_s"] = d.marcado_s & ~gestora
    d["excluido"] = False
    if cnpj in EXCLUIR_DO_BLOCO:
        padrao, t_min, t_max = EXCLUIR_DO_BLOCO[cnpj]
        if ano is None or t_min <= ano <= t_max:
            d["excluido"] = d.Acionista.str.contains(padrao, case=False, regex=True, na=False)
            d["marcado_s"] = d.marcado_s & ~d.excluido
    chaves_s = set()
    for r in d[d.marcado_s].itertuples():
        chaves_s |= {_chave(r)} | finais(r)[0]
    d["cadeia_s"] = [bool(chaves_s) and not s and controlado_por(i, chaves_s) for i, s in zip(d.ID_Acionista, d.marcado_s)]
    d["acordo"] = d.Participante_Acordo_Acionistas == "S"
    if cnpj in ACORDO_NAO_VALE:
        padrao, t_min, t_max = ACORDO_NAO_VALE[cnpj]
        if ano is None or t_min <= ano <= t_max:
            d["acordo"] = d.acordo & ~d.Acionista.str.contains(padrao, case=False, regex=True, na=False)
    d["grupo"] = d.Acionista.map(grupo_publico)
    d["ente_acima"] = d.ID_Acionista.map(ente_acima)
    fatores = [fator_cadeia(r) for r in d.itertuples()]
    d["fator_cadeia"] = [f for f, _ in fatores]
    d["profundidade"] = [p for _, p in fatores]
    # Agrega entes públicos e, nos demais, quem tem o mesmo controlador final (uma pessoa e a holding
    # que ela controla contam juntas: Silvio Tini e a Bonsucex na Terra Santa).
    chave = d.grupo.fillna(pd.Series(["|".join(sorted(finais(r)[0])) for r in d.itertuples()], index=d.index))
    acordo_ok = None
    if cnpj in ACORDOS_CONTROLE:
        padrao, t_min, t_max = ACORDOS_CONTROLE[cnpj]
        if ano is None or t_min <= ano <= t_max:
            acordo_ok = re.compile(padrao, re.I)
    d["acordo_verificado"] = d.acordo & d.Acionista.map(lambda n: bool(acordo_ok and acordo_ok.search(str(n))))
    d["referencia"] = False

    nucleo = d.marcado_s | d.cadeia_s
    regra = "flag S"
    # Quem tem a maioria das ON é controlador por definição (art. 116 da Lei 6.404), com ou sem flag
    # (ex.: Taurus no FRE 2022, em que a BYK, com 74% das ON, veio sem "S").
    maioria = d.pct_on >= 50
    if nucleo.any() and (maioria & ~nucleo).any():
        nucleo = nucleo | maioria
        regra += " + acionista >= 50% ON sem flag"
    # Marcação "S" isolada com menos de 5% das ON não é controle (ex.: Fleury 2021-2024, uma
    # médica com 1%; Iochpe-Maxion 2024, 0,2%): trata como se não houvesse flag.
    nota = ""
    if nucleo.any() and d[nucleo].pct_on.sum() < 5:
        nucleo = nucleo & False
        nota = f" (marcação 'S' com {d[d.marcado_s | d.cadeia_s].pct_on.sum():.1f}% das ON ignorada)"
    if not nucleo.any() and d.acordo_verificado.any():
        # Acordo de controle conferido na fonte primária forma o bloco mesmo sem marcação "S"
        # (ex.: Profarma, FRE 2019-2022: BPL e BMK votam em bloco, com 64% das ON).
        nucleo = d.acordo_verificado.copy()
        regra = "acordo de controle verificado (sem flag S no FRE)"
    if not nucleo.any():
        por_chave = d.groupby(chave).pct_on.sum()
        if por_chave.max() >= 50:
            nucleo = chave == por_chave.idxmax()
            regra = "ente público ou acionista >= 50% ON (sem flag S)"
    if nucleo.any():
        # Veículos do mesmo grupo: acionista direto controlado, pela cadeia do FRE, por um membro
        # do bloco ou pelo mesmo controlador final (ex.: ESC Energia, 100% da State Grid Brazil
        # Power, na CPFL; Energisa Participações Minoritárias na Rede Energia).
        chaves_bloco = set()
        for r in d[nucleo].itertuples():
            chaves_bloco |= {_chave(r)} | finais(r)[0]
        # E o controlador de um membro do bloco que também é acionista direto (Baumer: quem controla a
        # Condustil tem 33% das ON diretamente; Romi: a família que controla a Fênix tem 29%).
        def caminho(r, nivel=0, vis=frozenset()):
            nos = set()
            if nivel > 15 or r.ID_Acionista in vis:
                return nos
            for f in controladores(r):
                nos |= {_chave(f)} | caminho(f, nivel + 1, vis | {r.ID_Acionista})
            return nos
        nos_ctrl = set()
        for r in d[nucleo].itertuples():
            nos_ctrl |= caminho(r)
        mesmo = pd.Series([bool(not n and r.pct_on > 0 and controladores(r) and finais(r)[0] & chaves_bloco)
                           or bool(not n and (r.pct_on > 0 or r.pct_total > 0) and _chave(r) in nos_ctrl)
                           for r, n in zip(d.itertuples(), nucleo)], index=d.index)
        if cnpj in GRUPO_MANUAL:
            mesmo = mesmo | (~nucleo & d.Acionista.str.contains(GRUPO_MANUAL[cnpj], case=False, regex=True, na=False))
        if mesmo.any():
            nucleo = nucleo | mesmo
            regra += " + controlados pelo mesmo grupo"
        grupos_no_bloco = set(d[nucleo].grupo.dropna())
        nucleo = nucleo | d.grupo.isin(grupos_no_bloco)
        if (nucleo & d.acordo_verificado).any() or (d.acordo_verificado & ~nucleo).any():
            nucleo = nucleo | d.acordo_verificado
            regra += " + acordo verificado"
        d["no_bloco"] = nucleo & ~d.excluido  # exclusões conferidas na fonte valem por qualquer caminho
        return d, regra

    # Sem controlador: maior bloco de voto como referência.
    d["no_bloco"] = False
    por_chave = d.groupby(chave).pct_on.sum()
    soma_acordo = d[d.acordo].pct_on.sum()
    if soma_acordo > por_chave.max():
        d["referencia"] = d.acordo
        return d, "sem controlador; referência: signatários do acordo de voto" + nota
    d["referencia"] = chave == por_chave.idxmax()
    return d, "sem controlador; referência: maior acionista (entes públicos agregados)" + nota


def _chave(r) -> str:
    """Identidade de um nó da cadeia: CPF/CNPJ (só dígitos) ou, na falta, o nome normalizado."""
    doc = re.sub(r"\D", "", str(getattr(r, "CPF_CNPJ_Acionista", "") or ""))
    return doc if len(doc) >= 11 else re.sub(r"[^A-Z]", "", str(r.Acionista).upper())


def _identidade(r) -> set:
    """Chaves do acionista: CPF/CNPJ (só dígitos, se houver) e nome normalizado."""
    doc = re.sub(r"\D", "", str(getattr(r, "CPF_CNPJ_Acionista", "") or ""))
    nome = re.sub(r"[^A-Z]", "", str(r.Acionista).upper())[:20]
    return {doc, nome} if len(doc) >= 11 else {nome}


def resumo_controle(blk: pd.DataFrame, cnpj: str, t: int) -> dict:
    """
    Variáveis de propriedade a partir da saída de bloco_controlador:
      vot           votos do bloco (ou do maior bloco de voto, se sem controlador), após teto
      cfr_dir       capital direto do bloco
      cfr_ult       capital que chega aos controladores finais, pela cadeia (pirâmide)
      wedge_dir     vot - cfr_dir   (separação por classes de ação)   <- medida principal
      wedge_ult     vot - cfr_ult   (classes de ação + pirâmide)      <- robustez; revisar à mão
                                     as cadeias longas antes de usar
    Convenção: em empresa sem controlador, os dois wedges são 0 (ninguém controla, então
    não há separação entre controle e capital a medir), mesmo com VOT != CFR.
    """
    out = dict(semctrl=1, controlador=None, vot_nominal=0.0, vot=0.0, cfr_dir=0.0, cfr_ult=0.0,
               wedge_dir=0.0, wedge_ult=0.0, estatal=0, estatal_ind=0, piramide=0, profundidade=0,
               n_bloco=0, bloco="")
    if blk is None or blk.empty:
        # FRE sem acionista direto (só "Outros" e tesouraria): dado faltante, não "sem controlador".
        return {**out, **{k: float("nan") for k in ("semctrl", "vot_nominal", "vot", "cfr_dir", "cfr_ult",
                                                      "wedge_dir", "wedge_ult", "estatal", "estatal_ind", "piramide")}}
    maior = blk.sort_values("pct_on", ascending=False).iloc[0]
    out.update(c1_nome=maior.Acionista, c1_vot=maior.pct_on, c1_cfr=maior.pct_total)
    b = blk[blk.no_bloco]
    ref = b if len(b) else blk[blk.referencia]
    out.update(vot_nominal=ref.pct_on.sum(), cfr_dir=ref.pct_total.sum(),
               cfr_ult=(ref.pct_total * ref.fator_cadeia).sum(), n_bloco=len(ref),
               bloco=" | ".join(f"{r.Acionista} ({r.pct_on:.2f}/{r.pct_total:.2f} x{r.fator_cadeia:.3f})"
                                for r in ref.itertuples()))
    teto = TETO_VOTO.get(cnpj)
    com_teto = bool(teto and t >= teto[1])
    out["vot"] = min(out["vot_nominal"], teto[0]) if com_teto else out["vot_nominal"]
    if len(b) and not com_teto:
        principal = b.sort_values("pct_on", ascending=False).iloc[0]
        publico_on = b[b.grupo.notna()].pct_on.sum()
        out.update(
            semctrl=0,
            controlador=principal.grupo if pd.notna(principal.grupo) else principal.Acionista,
            _id_principal=_identidade(principal),
            _ids_bloco=set().union(*(_identidade(r) for r in b.itertuples())),
            wedge_dir=out["vot"] - out["cfr_dir"],
            wedge_ult=out["vot"] - out["cfr_ult"],
            # Definição da Lei 13.303 (art. 4º): a maioria das ações com voto pertence a entes públicos.
            estatal=int(publico_on > 50),
            # Pirâmide material: o capital que chega aos controladores finais é mais de 1 p.p. menor
            # que o capital direto do bloco (um veículo com 0,001% das ON não faz pirâmide).
            piramide=int(out["cfr_dir"] - out["cfr_ult"] > 1.0),
            profundidade=int(b.profundidade.max()),
        )
        # Controle por meio de uma companhia que é controlada por ente público (ex.: Taesa via Cemig).
        # O próprio veículo do ente (BNDESPar na Tupy) não conta: aí o controlador já é o ente.
        out["estatal_ind"] = int(not out["estatal"] and pd.isna(principal.grupo) and pd.notna(principal.ente_acima))
    return out


def ultima_versao(df: pd.DataFrame, col_cnpj: str, col_versao: str) -> pd.DataFrame:
    v = df[col_versao].astype(int)
    return df[v == v.groupby(df[col_cnpj]).transform("max")]


def composicao_unit(texto) -> tuple[float, float]:
    """'1 KLBN3 + 4 KLBN4' ou '1 ON / 2 PN' -> (1, 4) / (1, 2)."""
    nums = [float(x) for x in re.findall(r"(\d+)\s*(?:[A-Z]{4}\d|ON|PN)", str(texto))]
    return (nums[0], nums[1]) if len(nums) >= 2 else (float("nan"), float("nan"))


# ---------------------------------------------------------------- firma-ano

def extrair(cnpj: str, t: int, raizes: set | None = None) -> tuple[dict, pd.DataFrame]:
    """
    Variáveis de uma empresa-ano. `raizes` são os códigos de 4 letras da empresa na B3
    (vindos de src/universo.py); sem elas, usa os tickers do FCA de t, que às vezes estão
    errados (ex.: CSN cadastrada como "4030").
    """
    alertas = []
    out = {"cnpj": cnpj, "ano": t}

    # ---- FCA: cadastro (de t; se a empresa não entregou o FCA de t, o ano mais próximo)
    for ano_fca in (t, t - 1, t + 1, t - 2):
        try:
            geral = ler("FCA", ano_fca, "geral")
        except Exception:
            continue
        geral = geral[geral.CNPJ_Companhia == cnpj]
        if len(geral):
            break
    geral = ultima_versao(geral, "CNPJ_Companhia", "Versao").iloc[0]
    if ano_fca != t:
        alertas.append(f"sem FCA de {t}: cadastro do FCA de {ano_fca}")
    vm = ler("FCA", ano_fca, "valor_mobiliario")
    vm = vm[(vm.CNPJ_Companhia == cnpj) & vm.Codigo_Negociacao.notna()]
    # Setor agregado: "Emp. Adm. Part. - Energia Elétrica" vai para "Energia Elétrica" (holdings
    # e operacionais do mesmo ramo ficam no mesmo efeito fixo).
    setor_agr = re.sub(r"^Emp\. Adm\. Part\. ?- ?", "", str(geral.Setor_Atividade)).strip()
    setor_agr = SETOR_ABREVIADO.get(setor_agr, setor_agr)
    out.update(nome=geral.Nome_Empresarial, setor=geral.Setor_Atividade, setor_agr=setor_agr,
               controle_fca_t=geral.Especie_Controle_Acionario)
    if geral.Mes_Encerramento_Exercicio_Social != "12":
        alertas.append("exercício não termina em dezembro")
    if SETORES_FINANCEIROS.search(str(geral.Setor_Atividade)):
        alertas.append("setor financeiro (sai da amostra)")

    # Raiz do ticker (4 letras) -> todas as classes negociadas no COTAHIST.
    # A classe vem da B3 (ESPECI), não do FCA: o FCA tem erros (ex.: MGLU3 cadastrada como PN).
    raizes = set(raizes or ()) | {tk.strip().upper()[:4] for tk in vm.Codigo_Negociacao
                                  if re.match(r"^[A-Z]{4}\d", tk.strip().upper())}
    cot, pregoes = cotacoes(t)
    # Só ações e units (final 3-8 ou 11); 9/10 são recibos e direitos de subscrição.
    cls = cot[cot.ticker.str[:4].isin(raizes)
              & ((cot.ticker.str.match(r"^[A-Z]{4}[3-8]$") & cot.classe.str.match(r"^(ON|PN[A-H]?)$"))
                 | (cot.ticker.str.match(r"^[A-Z]{4}11$") & (cot.classe == "UNT")))].copy()
    cls["gap"] = [len(pregoes) - pregoes.index(dt) - 1 for dt in cls.data]  # pregões desde o último negócio
    out["tickers"] = " ".join(f"{r.ticker}({r.classe})" for r in cls.itertuples())
    out["liquidez"] = cls.dias.max() / len(pregoes) if len(cls) else 0.0
    # Segmento do ticker que negociou por último (a moda empatava com códigos antigos: GPA 2020).
    seg = cls.sort_values(["data", "dias"], ascending=False).segmento
    out["segmento_b3"] = (seg.iloc[0] or "Básico") if len(seg) else ""
    out["segmento_fca"] = vm.Segmento.dropna().iloc[0] if vm.Segmento.notna().any() else ""

    # ---- FRE t-1: bloco controlador
    # Empresa que estreou na bolsa em t, depois da última versão do FRE t-1, teria a estrutura
    # pré-IPO (VOT = 100: Boa Safra, Allied e Blau 2021). Nesse caso usa o FRE t, a primeira
    # estrutura pós-IPO.
    ano_fre = t - 1
    if len(cls) and not cotacoes(t - 1)[0].ticker.str[:4].isin(raizes).any():
        idx_ant = ler("FRE", t - 1)
        idx_ant = idx_ant[idx_ant.CNPJ_CIA == cnpj]
        estreia = cls.primeiro.min()
        if len(idx_ant) and str(idx_ant.DT_RECEB.max()).replace("-", "") < estreia:
            ano_fre = t
            alertas.append(f"IPO em t (primeiro pregão {estreia}), depois do FRE t-1: usada a estrutura do FRE t")
    idx = ler("FRE", ano_fre)
    pa = ler("FRE", ano_fre, "posicao_acionaria")
    pa = pa[pa.CNPJ_Companhia == cnpj]
    if len(pa):
        pa = ultima_versao(pa, "CNPJ_Companhia", "Versao")
    if pa.empty:
        alertas.append("sem posição acionária no FRE t-1")
        blk, regra = pd.DataFrame(), "sem FRE"
    else:
        doc = idx[(idx.CNPJ_CIA == cnpj) & (idx.VERSAO == pa.Versao.iloc[0])].iloc[0]
        out.update(fre_versao=int(doc.VERSAO), fre_recebido=doc.DT_RECEB, fre_layout=doc.CATEG_DOC,
                   fre_ultima_alteracao=pa.Data_Ultima_Alteracao.dropna().max())
        if pd.notna(out["fre_ultima_alteracao"]) and str(out["fre_ultima_alteracao"]) > f"{t}-12-31":
            alertas.append(f"FRE t-1 com alteração em {out['fre_ultima_alteracao']}, depois da data do Q: conferir")
        if str(doc.DT_RECEB) > f"{t}-12-31":
            alertas.append(f"versão do FRE t-1 entregue em {doc.DT_RECEB}, depois de 31/12/t "
                           "(posição acionária datada antes de 31/12/t; conferir)")
        blk, regra = bloco_controlador(pa, cnpj, t)
        if blk.empty:
            alertas.append("FRE t-1 sem acionistas diretos (só Outros e tesouraria): propriedade faltante")
        elif blk.gestora_s.any():
            alertas.append("gestora de recursos marcada como controladora no FRE, ignorada: "
                           + ", ".join(blk[blk.gestora_s].Acionista))
        ref_acordo = blk[blk.referencia & blk.acordo] if len(blk) else blk
        if len(ref_acordo) and not blk.acordo_verificado.any():
            alertas.append(f"referência de voto = signatários de acordo não verificado ({ref_acordo.pct_on.sum():.1f}% das ON)"
                           + ("; soma >= 50%: conferir se é acordo de controle" if ref_acordo.pct_on.sum() >= 50 else ""))
        if len(blk) and blk.pct_recalculado.any():
            alertas.append("percentuais do FRE não batiam com as quantidades de ações: recalculados pelas quantidades")
        # Signatários fora do bloco num acordo de que o próprio bloco participa: alerta pela SOMA
        # (famílias com vários membros de menos de 5% e titulares só de PN escapavam).
        fora = blk[blk.acordo & ~blk.no_bloco & ~blk.referencia] if len(blk) else blk
        if len(fora) and not (blk.no_bloco & blk.acordo).any():
            fora = fora[fora.pct_on > 5]
        if len(fora) and (fora.pct_on.sum() > 1 or fora.pct_total.sum() > 1):
            alertas.append("signatário de acordo fora do bloco (acordo não verificado como de controle): "
                           + ", ".join(f"{n} {p:.1f}% ON" for n, p in zip(fora.Acionista, fora.pct_on)))
    out["regra_bloco"] = regra
    controle = resumo_controle(blk, cnpj, t)
    out.update({k: v for k, v in controle.items() if not k.startswith("_")})
    if controle["vot_nominal"] > 100.5:
        alertas.append("VOT > 100%: bloco duplicado?")
    if cnpj in TETO_VOTO and t >= TETO_VOTO[cnpj][1]:
        alertas.append(f"teto de voto de {TETO_VOTO[cnpj][0]:.0f}%: VOT = min(VOT nominal, teto); sem controlador")
    if controle["piramide"]:
        alertas.append(f"pirâmide: CFR direto {controle['cfr_dir']:.1f} -> pela cadeia {controle['cfr_ult']:.1f}")

    # Mudança de controle no próprio ano t: compara com o FRE t (quando já publicado).
    try:
        pa_t = ler("FRE", ano_fre + 1, "posicao_acionaria")
        pa_t = pa_t[pa_t.CNPJ_Companhia == cnpj]
        if len(pa_t):
            pa_t = ultima_versao(pa_t, "CNPJ_Companhia", "Versao")
    except Exception:
        pa_t = pd.DataFrame()
    if ano_fre == t:  # IPO em t: a estrutura já é a do FRE t
        pa_t = pd.DataFrame()
    blk_t = bloco_controlador(pa_t, cnpj, t + 1)[0] if len(pa_t) else pd.DataFrame()
    if len(blk_t) and len(blk):
        depois = resumo_controle(blk_t, cnpj, t + 1)
        # Mudança = troca de natureza (estatal / sem controlador) ou o controlador principal
        # sai do bloco. Troca de nome ou de peso entre sócios do mesmo bloco não conta.
        mudou = (depois["estatal"] != controle["estatal"] or depois["semctrl"] != controle["semctrl"]
                 or (not controle["semctrl"] and not controle["_id_principal"] & depois.get("_ids_bloco", set())))
        out["mudanca_controle_t"] = int(mudou)
        if mudou:
            alertas.append(f"mudança de controle em t: {controle['controlador'] or 'sem controlador'}"
                           f" -> {depois['controlador'] or 'sem controlador'} (robustez: excluir)")

    # ---- DFP t: contas (consolidado, última versão)
    def dfp(demo, ano, tipo=None, cia=None):
        df = ler("DFP", ano, f"{demo}_{tipo or tipo_t}")
        df = df[df.CNPJ_CIA == (cia or cnpj)]
        # O arquivo do ano pode trazer outro documento da empresa (Tenda 2023: DFP de 31/03/2023).
        dez = df[df.DT_REFER == f"{ano}-12-31"]
        return ultima_versao(dez if len(dez) else df, "CNPJ_CIA", "VERSAO")
    # Consolidado; se a empresa não consolida (não tem controladas), o individual.
    tipo_t = "con"
    if not conta(dfp("BPA", t), "1") > 0:
        tipo_t = "ind"
        alertas.append("sem DFP consolidada em t: usada a individual")
    out["dfp_tipo"] = tipo_t
    # Escala declarada errada (ex.: Padtec 2024 diz UNIDADE, mas os valores estão em milhares):
    # o ativo de t-1 na DFP de t deve bater com o da DFP de t-1.
    try:
        at_pen = conta(dfp("BPA", t), "1", "PENÚLTIMO")
        at_ant = conta(dfp("BPA", t - 1), "1", "ÚLTIMO")
        razao_escala = at_pen / at_ant if at_ant else float("nan")
    except Exception:
        razao_escala = float("nan")
    corrigir_escala = 5e-4 < razao_escala < 2e-3
    if corrigir_escala:
        alertas.append("escala da DFP de t declarada em UNIDADE, mas em milhares (confere com t-1): multiplicado por 1.000")
    bpa, bpp, dre = dfp("BPA", t), dfp("BPP", t), dfp("DRE", t)
    if corrigir_escala:
        bpa, bpp, dre = (x.assign(ESCALA_MOEDA=x.ESCALA_MOEDA.where(x.CD_CONTA.str.startswith("3.99"), "MIL"))
                         for x in (bpa, bpp, dre))
    if not conta(bpa, "1") > 0:
        alertas.append("sem balanço na DFP de t")
    AT, AC, EST = conta(bpa, "1"), conta(bpa, "1.01"), conta(bpa, "1.01.04")
    PC, PNC, PL = conta(bpp, "2.01"), conta(bpp, "2.02"), conta(bpp, "2.03")
    EBIT = conta(dre, "3.05")

    # Valores de t-1: coluna PENÚLTIMO da DFP t. Se ela vier zerada (ex.: Sabesp, que só
    # passou a consolidar em 2023), usa a coluna ÚLTIMO da DFP t-1, consolidada ou,
    # se a empresa ainda não consolidava, individual.
    def fonte_anterior(demo, ano=t):
        """(DataFrame, ordem) com os valores do exercício ano-1: a coluna PENÚLTIMO da DFP de
        ano; se vier zerada (Sabesp, que só passou a consolidar em 2023), a coluna ÚLTIMO da DFP
        de ano-1, consolidada ou individual; se esta for de uma casca (valor < 1% do ativo de t) e
        houver predecessora na reorganização (AES Brasil), a DFP de ano-1 da predecessora."""
        base_conta = {"BPA": "1", "BPP": "2", "DRE": "3.01"}[demo]
        atual = {"BPA": bpa, "BPP": bpp, "DRE": dre}[demo] if ano == t else dfp(demo, ano)
        plausivel = lambda df, ordem: conta(df, base_conta, ordem) > (0.01 * AT if demo != "DRE" and AT > 0 else 0)
        if plausivel(atual, "PENÚLTIMO"):
            return atual, "PENÚLTIMO"
        candidatos = [(dfp(demo, ano - 1, tipo), f"DFP {ano - 1} ({tipo})") for tipo in ("con", "ind")]
        if cnpj in PREDECESSORA:
            candidatos += [(dfp(demo, ano - 1, tipo, PREDECESSORA[cnpj]), f"DFP {ano - 1} da predecessora ({tipo})")
                           for tipo in ("con", "ind")]
        for df, rotulo in candidatos:
            if plausivel(df, "ÚLTIMO"):
                aviso = f"coluna do ano anterior vazia ou implausível na DFP {ano}: usada a {rotulo}"
                if aviso not in alertas:
                    alertas.append(aviso)
                return df, "ÚLTIMO"
        aviso = f"sem valores plausíveis para {ano - 1} ({demo}): controles de t-1 faltantes"
        if aviso not in alertas:
            alertas.append(aviso)
        return None, None

    def ano_anterior(demo, codigo, ano=t):
        df, ordem = fonte_anterior(demo, ano)
        if df is None:
            return float("nan")
        if demo == "DRE":
            # Receita de 12 meses: holding constituída no meio do ano (Vivara 2019) não serve de base.
            linha = df[(df.CD_CONTA == codigo) & (df.ORDEM_EXERC == ordem)]
            if len(linha) and "DT_INI_EXERC" in linha:
                ini, fim = pd.to_datetime(linha.DT_INI_EXERC.iloc[0]), pd.to_datetime(linha.DT_FIM_EXERC.iloc[0])
                if (fim - ini).days < 350:
                    alertas.append(f"DRE de {ano - 1} com período parcial ({linha.DT_INI_EXERC.iloc[0]} a "
                                   f"{linha.DT_FIM_EXERC.iloc[0]}): crescimento faltante")
                    return float("nan")
        return conta(df, codigo, ordem)

    def divida_financeira():
        """Empréstimos, financiamentos e debêntures de t-1: contas 2.01.04 e 2.02.01 mais as folhas
        fora delas com descrição de dívida financeira (ALLOS, Livetech, Braskem, Heringer lançam
        parte da dívida em "Outras obrigações")."""
        df, ordem = fonte_anterior("BPP")
        if df is None:
            return float("nan")
        base = conta(df, "2.01.04", ordem) + conta(df, "2.02.01", ordem)
        x = df[df.ORDEM_EXERC == ordem]
        codigos = set(x.CD_CONTA)
        folhas = x[[not any(o != c and o.startswith(c + ".") for o in codigos) for c in x.CD_CONTA]]
        fora = folhas[folhas.CD_CONTA.str.match(r"^2\.0[12]\.") & ~folhas.CD_CONTA.str.match(r"^2\.0(1\.04|2\.01)")]
        divida = fora.DS_CONTA.str.contains(r"empr[eé]stimo|financiamento|deb[eê]nture|\bCCB\b|\bCRI\b|\bCCI\b", case=False, regex=True)
        excluir = fora.DS_CONTA.str.contains(r"arrendamento|partes relacionadas|participativ|a receber|dividendo|juros sobre",
                                             case=False, regex=True)
        extra = sum(conta(df, c, ordem) for c in fora[divida & ~excluir].CD_CONTA)
        if extra > 0.02 * (conta(df, "1", ordem) if "1" in codigos else base or 1):
            alertas.append(f"dívida financeira fora das contas 2.01.04/2.02.01 somada (R$ {extra / 1e6:,.0f} mi)")
        return base + extra

    AT0 = ano_anterior("BPA", "1")
    DIV0 = divida_financeira()
    REC0, REC00 = ano_anterior("DRE", "3.01"), ano_anterior("DRE", "3.01", t - 1)
    if PL <= 0:
        alertas.append("PL <= 0 (sai da especificação principal)")

    # ---- nº de ações (DFP t) com checagem de escala contra o FRE t-1
    cap = ler("DFP", t, "composicao_capital")
    cap = cap[cap.CNPJ_CIA == cnpj]
    if (cap.DT_REFER == f"{t}-12-31").any():
        cap = cap[cap.DT_REFER == f"{t}-12-31"]
    cap = ultima_versao(cap, "CNPJ_CIA", "VERSAO")
    n_on = n_pn = razao = float("nan")
    fator_acoes = 1.0  # quanto o nº de ações da DFP já foi multiplicado pelas checagens de escala
    if len(cap):
        c = cap.iloc[0]
        tes = {}
        for cl in ("ORDIN", "PREF"):
            integr, tesouro = float(c[f"QT_ACAO_{cl}_CAP_INTEGR"]), float(c[f"QT_ACAO_{cl}_TESOURO"])
            # A RCVM 77/2022 (art. 9º) limita a tesouraria a 10% de cada classe de ações em circulação.
            # Acima disso é erro de preenchimento (ex.: PRIO 2022, 44% das ON "em tesouraria").
            if integr > 0 and tesouro > 0.105 * integr:
                alertas.append(f"ações em tesouraria ({cl}) = {tesouro / integr:.0%} da classe, acima do "
                               "limite da RCVM 77: tesouraria ignorada")
                tesouro = 0.0
            tes[cl] = integr - tesouro
        n_on, n_pn = tes["ORDIN"], tes["PREF"]
        fre_cap = ler("FRE", t - 1, "capital_social")
        fre_cap = fre_cap[fre_cap.CNPJ_Companhia == cnpj]
        if len(fre_cap):
            # Maior versão e, dentro dela, o aumento de capital mais recente (a tabela traz o
            # histórico: Springs pegava a linha de 2012).
            fre_cap = ultima_versao(fre_cap, "CNPJ_Companhia", "Versao").sort_values("Data_Autorizacao_Aprovacao")
        # Algumas empresas só informam "Capital Emitido" (ex.: Vale no FRE 2023).
        for tipo in ("Capital Integralizado", "Capital Emitido", "Capital Subscrito"):
            if (fre_cap.Tipo_Capital == tipo).any():
                fre_cap = fre_cap[fre_cap.Tipo_Capital == tipo]
                break
        fre_cap = fre_cap[fre_cap.Quantidade_Total_Acoes.astype(float) > 0]  # linhas zeradas (ex.: Recrusul)
        if len(fre_cap):
            razao = float(c.QT_ACAO_TOTAL_CAP_INTEGR) / float(fre_cap.Quantidade_Total_Acoes.iloc[-1])
            out["razao_acoes_dfp_fre"] = razao
            if 2e-4 < razao < 2e-3:
                n_on, n_pn, fator_acoes = n_on * 1000, n_pn * 1000, 1000.0
                alertas.append("nº de ações da DFP em milhares: multiplicado por 1.000")
        if not (0.5 < razao < 2 or 2e-4 < razao < 2e-3):
            # Segunda checagem: ações implícitas no lucro por ação (lucro dos controladores / LPA básico).
            lpa = dre[dre.CD_CONTA.str.startswith("3.99.01.") & (dre.ORDEM_EXERC == "ÚLTIMO")].VL_CONTA.astype(float)
            lpa = lpa[lpa.abs() > 1e-6]
            lucro = conta(dre, "3.11.01") if not math.isnan(conta(dre, "3.11.01")) else conta(dre, "3.11")
            if len(lpa) and lucro and not math.isnan(lucro) and abs(lucro / lpa.iloc[0]) > 0:
                razao_lpa = float(c.QT_ACAO_TOTAL_CAP_INTEGR) / abs(lucro / lpa.iloc[0])
                out["razao_acoes_dfp_lpa"] = razao_lpa
                if 2e-4 < razao_lpa < 2e-3:
                    n_on, n_pn, fator_acoes = n_on * 1000, n_pn * 1000, 1000.0
                    alertas.append("nº de ações da DFP em milhares (pelo LPA): multiplicado por 1.000")
                elif not 0.3 < razao_lpa < 3:
                    alertas.append(f"escala do nº de ações não confirmada (DFP/FRE = {razao:.3g}, "
                                   f"DFP/LPA = {razao_lpa:.3g}): conferir")
                # Entre 0,3 e 3 o LPA confirma a escala; a diferença com o FRE vem de emissão,
                # grupamento ou desdobramento entre as duas datas.
            else:
                alertas.append("escala do nº de ações não confirmada: FRE sem capital ou com razão estranha, e sem LPA")
    else:
        alertas.append("sem composição do capital na DFP t")
    out.update(n_on=n_on, n_pn=n_pn)

    # ---- classes com direitos econômicos diferentes (Azul, GOL, Track & Field)
    if cnpj in RAZAO_ECONOMICA_PN and len(blk) and n_on > 0:
        k = RAZAO_ECONOMICA_PN[cnpj]
        ref = blk[blk.no_bloco] if blk.no_bloco.any() else blk[blk.referencia]
        cfr_econ = (ref.pct_on.sum() * n_on + k * ref.pct_pn.sum() * n_pn) / (n_on + k * n_pn)
        vot = ((ref.pct_on.sum() * n_on + ref.pct_pn.sum() * n_pn) / (n_on + n_pn)
               if cnpj in PN_COM_VOTO else out["vot"])
        fator = out["cfr_ult"] / out["cfr_dir"] if out["cfr_dir"] else 1.0
        out.update(vot=vot, vot_nominal=vot, cfr_dir=cfr_econ, cfr_ult=cfr_econ * fator)
        if not out["semctrl"]:
            out.update(wedge_dir=vot - cfr_econ, wedge_ult=vot - cfr_econ * fator)
        alertas.append(f"PN com {k:.0f}x os direitos econômicos da ON: CFR ponderado pelos direitos"
                       + ("; VOT inclui a PN, que vota" if cnpj in PN_COM_VOTO else ""))

    # ---- preços por classe e valor de mercado
    def preco(classe):
        # Ticker que negociou por último (depois de troca de código, o antigo pode ter mais
        # pregões no ano: VIIA3 -> BHIA3 em 2023, JBDU -> BLUT em 2021); empate: o mais líquido.
        # Classe com preço velho (último negócio a mais de 60 pregões de 31/12) ou quase sem
        # negócio (< 5% dos pregões) é tratada como sem preço (Schulz: SHUL3 com 2 pregões em 2021).
        x = cls[cls.classe == classe].sort_values(["data", "dias"], ascending=False)
        if x.empty:
            return float("nan"), None
        r = x.iloc[0]
        if r.gap > 60 or r.dias < 0.05 * len(pregoes):
            alertas.append(f"{r.ticker}: último negócio {r.gap} pregões antes do fim do ano, {r.dias} pregões "
                           "com negócio no ano: preço tratado como indisponível")
            return float("nan"), r.ticker
        return r.preco, r.ticker

    def pn_mais_liquida():
        """Preço da classe PN com mais pregões entre as que têm preço válido."""
        for c in cls[cls.classe.str.startswith("PN")].sort_values("dias", ascending=False).classe:
            p, tk = preco(c)
            if not math.isnan(p):
                return p, tk
        return float("nan"), None

    unit = cls[cls.classe == "UNT"]
    comp_unit = (composicao_unit(vm[vm.Codigo_Negociacao == unit.ticker.iloc[0]].Composicao_BDR_Unit.iloc[0])
                 if len(unit) and (vm.Codigo_Negociacao == unit.ticker.iloc[0]).any() else (float("nan"), float("nan")))
    p_unit, _ = preco("UNT")
    razao_pn = RAZAO_ECONOMICA_PN.get(cnpj, 1.0)
    imputado = 0

    p_on, tk_on = preco("ON")
    if math.isnan(p_on) and n_on > 0 and not math.isnan(p_unit) and not math.isnan(comp_unit[0]):
        p_pn_ref, _ = pn_mais_liquida()
        if not math.isnan(p_pn_ref) or comp_unit[1] == 0:
            p_on = (p_unit - comp_unit[1] * (0 if math.isnan(p_pn_ref) else p_pn_ref)) / comp_unit[0]
            tk_on = unit.ticker.iloc[0]
            alertas.append(f"preço da ON implícito na unit {tk_on}")
    if math.isnan(p_on) and n_on > 0:
        p_ref, tk_ref = pn_mais_liquida()
        if not math.isnan(p_ref):
            # ON sem preço válido no ano: preço da PN mais líquida, ajustado pela razão de direitos
            # econômicos quando o estatuto dá à PN um múltiplo dos direitos da ON (Azul, GOL).
            p_on, tk_on = p_ref / razao_pn, tk_ref
            alertas.append(f"ON sem preço válido no ano: preço de {tk_on}"
                           + (f" / {razao_pn:.0f}" if razao_pn != 1 else "") + " (imputado)")
            if n_on > 0.05 * (n_on + n_pn):
                imputado = 1
        else:
            alertas.append("ON sem preço no ano: valor de mercado incompleto")

    vm_pn, pn_detalhe = 0.0, []
    if n_pn > 0.001 * (n_on + n_pn):  # ignora golden share (ex.: 1 PN do Estado de SP na Sabesp)
        classes_pn = sorted(c for c in cls.classe.unique() if c.startswith("PN"))
        pesos = {c: 1.0 for c in classes_pn} if classes_pn else {"PN": 1.0}
        if len(classes_pn) > 1 or (classes_pn and classes_pn[0] != "PN"):
            # Divide o total de PN da DFP pelas classes, na proporção do FRE t-1 (ou t). Se o FRE
            # não trouxer a divisão, divide igualmente: nunca peso 1 para cada classe, que contava
            # as PN duas vezes (CEB 2020-2023, Cosern, Copel 2020, Eletrobras 2020).
            q = {}
            for ano_fre in (t - 1, t):
                cl_all = ler("FRE", ano_fre, "capital_social_classe_acao")
                cap_c = ler("FRE", ano_fre, "capital_social")
                cap_c = cap_c[cap_c.CNPJ_Companhia == cnpj]
                if len(cap_c):
                    cap_c = ultima_versao(cap_c, "CNPJ_Companhia", "Versao")
                for tipo in ("Capital Integralizado", "Capital Emitido", "Capital Subscrito"):
                    ids = cap_c[cap_c.Tipo_Capital == tipo].ID_Capital_Social
                    cl = cl_all[(cl_all.CNPJ_Companhia == cnpj) & cl_all.ID_Capital_Social.isin(ids)]
                    cl = cl[cl.Quantidade_Acoes.astype(float) > 0].drop_duplicates("Tipo_Classe_Acao_Preferencial", keep="last")
                    if len(cl):
                        q = {"PN" + str(c).strip()[-1]: float(n) for c, n in zip(cl.Tipo_Classe_Acao_Preferencial, cl.Quantidade_Acoes)}
                        break
                if q:
                    break
            if q:
                tot = sum(q.values())
                pesos = {c: n / tot for c, n in q.items()}
            else:
                pesos = {c: 1 / len(classes_pn) for c in classes_pn}
                alertas.append("divisão das PN entre classes não encontrada no FRE: dividida igualmente")
        for c, w in pesos.items():
            p, tk = preco(c)
            origem = None
            if math.isnan(p):
                p, tk = pn_mais_liquida()
                origem = tk
            if math.isnan(p) and not math.isnan(p_unit) and comp_unit[1] > 0 and not math.isnan(p_on):
                # PN que só negocia dentro da unit (Iguatemi 2021: IGTI11 = 1 ON + 2 PN).
                p, origem = (p_unit - comp_unit[0] * p_on) / comp_unit[1], f"unit {unit.ticker.iloc[0]}"
            if math.isnan(p) and not math.isnan(p_on):
                # Nenhuma PN negocia (Multiplan, DTCOM): preço da ON, ajustado pela razão de direitos.
                p, origem = p_on * razao_pn, "ON"
            if origem:
                if w * n_pn > 0.05 * (n_on + n_pn):
                    imputado = 1
                alertas.append(f"classe {c} ({w:.0%} das PN) sem preço válido no ano: preço de {origem} (imputado)")
            if not math.isnan(p):
                vm_pn += w * n_pn * p
                pn_detalhe.append(f"{c}:{w:.3f}x{p:.2f}")
            else:
                alertas.append(f"classe {c} sem preço: fora do valor de mercado")
    # Desdobramento ou grupamento entre 31/12/t e a entrega da DFP: a DFP já traz o nº de ações
    # novo (e o LPA reapresentado, pelo CPC 41), mas o preço de 31/12 é o antigo (Copel 2020,
    # desdobramento de 10 para 1 em 2021). Corrige quando o nº da DFP difere do FRE t-1 e o preço
    # do ticker dá, entre janeiro e abril de t+1, um salto do tamanho inverso.
    k_eff = razao * fator_acoes if razao > 0 else float("nan")
    if not math.isnan(k_eff) and not 0.67 < k_eff < 1.5 and tk_on:
        try:
            salto = saltos_inicio(t + 1).get(tk_on)
        except Exception:
            salto = None
        if salto and abs(math.log(salto[0] * k_eff)) < math.log(1.2):
            fator = round(salto[0]) if salto[0] > 1 else 1 / round(1 / salto[0])
            n_on, n_pn, vm_pn = n_on * fator, n_pn * fator, vm_pn * fator
            out.update(n_on=n_on, n_pn=n_pn)
            alertas.append(f"{tk_on}: salto de preço de {salto[0]:.3g}x em {salto[1]} (desdobramento ou grupamento "
                           f"depois de 31/12); nº de ações da DFP ajustado para a data do preço (x{fator:.3g})")
    vm_on = n_on * p_on if n_on > 0 else 0.0
    VM = vm_on + vm_pn
    # Plausibilidade: valor de mercado abaixo de 0,5% do ativo quase sempre é o nº de ações na
    # escala errada (ex.: Altona 2021-2024 e TC 2024, em milhares sem aviso). Tenta 1.000x e, se não bastar, o nº do FRE t-1; aplica só se o valor de
    # mercado corrigido ficar entre 1% e 20x o ativo.
    if VM > 0 and AT > 10e6 and VM / AT < 0.005:
        candidatos = [(1000.0, "nº de ações multiplicado por 1.000")]
        if razao > 0 and not math.isnan(razao):
            candidatos.append((1 / (razao * fator_acoes), "usado o nº de ações do FRE t-1"))
        for k, texto in candidatos:
            if 0.01 <= k * VM / AT <= 20:
                n_on, n_pn, VM, vm_pn = n_on * k, n_pn * k, VM * k, vm_pn * k
                alertas.append(f"valor de mercado < 0,5% do ativo com o nº de ações da DFP: {texto}")
                out.update(n_on=n_on, n_pn=n_pn)
                break
    out.update(preco_on=p_on, ticker_on=tk_on, pn_classes=" ".join(pn_detalhe), valor_mercado=VM,
               preco_imputado=imputado)

    # ---- CGVN (arquivo t = exercício t-1)
    ix = ler("CGVN", t)
    ix = ultima_versao(ix[ix.CNPJ_Companhia == cnpj], "CNPJ_Companhia", "Versao")
    if ix.empty:
        alertas.append("sem Informe do Código")
        out.update(igov=float("nan"))
    else:
        doc = ix.iloc[0]
        pr = ler("CGVN", t, "praticas")
        pr = pr[(pr.CNPJ_Companhia == cnpj) & (pr.ID_Documento == doc.ID_Documento)]
        out["cgvn_exercicio"] = doc.Data_Fim_Exercicio_Social
        if not str(doc.Data_Fim_Exercicio_Social).startswith(str(t - 1)):
            alertas.append(f"CGVN do exercício {doc.Data_Fim_Exercicio_Social}, esperado {t-1}")

        def nota(df):
            ap = df[df.Pratica_Adotada.isin(PONTOS)]
            return ap.Pratica_Adotada.map(PONTOS).sum() / len(ap) if len(ap) else float("nan"), len(ap)
        out["igov"], out["igov_n"] = nota(pr[~pr.ID_Item.isin(ITENS_FORA_IGOV)])
        out["igov_54"], _ = nota(pr)

    # ---- variáveis finais
    div = lambda a, b: a / b if b and not math.isnan(b) else float("nan")
    out.update(
        ativo_total=AT, ativo_circulante=AC, estoques=EST, passivo_circulante=PC, passivo_nao_circulante=PNC,
        ebit=EBIT, receita=conta(dre, "3.01"), lucro_liquido=conta(dre, "3.11"),
        q_tobin=div(VM + PC + PNC - (AC - EST), AT) if VM > 0 else float("nan"),
        roa=div(EBIT, (AT + AT0) / 2),
        tamanho=math.log(AT0) if AT0 > 0 else float("nan"),
        alavancagem=div(DIV0, AT0),
        crescimento=math.log(REC0 / REC00) if REC0 > 0 and REC00 > 0 else float("nan"),
        pl=PL,
    )
    if AT < 10e6:
        alertas.append("ativo total < R$ 10 milhões (empresa sem operação?): sai da especificação principal")
    if not 0.15 < out["q_tobin"] < 10:
        alertas.append(f"Q = {out['q_tobin']:.2f} fora da faixa usual: conferir valor de mercado")
    out.update(
        alertas="; ".join(alertas),
    )
    # Só as colunas de decisão: nunca exportar CPF/CNPJ de pessoas físicas (LGPD).
    colunas = ["cnpj", "ano", "Acionista", "Tipo_Pessoa_Acionista", "pct_on", "pct_pn", "pct_total",
               "marcado_s", "cadeia_s", "grupo", "ente_acima", "acordo", "acordo_verificado", "no_bloco",
               "referencia", "fator_cadeia", "profundidade"]
    blk = blk.assign(cnpj=cnpj, ano=t).reindex(columns=colunas) if len(blk.columns) else pd.DataFrame(columns=colunas)
    return out, blk
