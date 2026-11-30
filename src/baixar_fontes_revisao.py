"""
Guarda uma cópia local de cada documento citado como fonte nas decisões manuais
(dados/log_revisao_manual.csv) e na validação externa (dados/verificacao_valor_mercado.csv).

    python src/baixar_fontes_revisao.py

Grava os arquivos em dados/fontes_revisao/ e o índice em dados/fontes_revisao/indice.csv, com a URL,
o arquivo local, o tamanho, o SHA-256, a data do download e as linhas dos registros que citam a fonte.
Os arquivos zip da CVM citados (dados abertos) vão para dados/raw/. Um documento que não pôde ser baixado
fica no índice com status "falhou"; a decisão continua apoiada na URL.

Três tipos de link do RAD da CVM pedem tratamento próprio:
- frmDownloadDocumento (IPE): o servidor às vezes devolve a página em vez do arquivo; repete até vir PDF ou zip;
- frmExibirArquivoFRE (um item do FRE): o PDF vem em base64 dentro da página e é extraído;
- frmGerenciaPaginaFRE (o FRE inteiro): baixa o pacote completo do documento (zip), em fre_completos/.
"""

import csv
import hashlib
import re
import time
from datetime import datetime, timezone
from pathlib import Path

import base64

import requests

from extracao import RAIZ

DADOS = RAIZ / "dados"
DESTINO = DADOS / "fontes_revisao"
REGISTROS = ["log_revisao_manual.csv", "verificacao_valor_mercado.csv"]
URL_RE = re.compile(r"https?://[^\s;,\"]+")
CABECALHO = {"User-Agent": "Mozilla/5.0 (pesquisa academica TCC FEA-USP)"}


def citacoes():
    """URL -> lista de 'registro: empresa (anos)'."""
    out = {}
    for nome in REGISTROS:
        with open(DADOS / nome, encoding="utf-8-sig") as f:
            for lin in csv.DictReader(f, delimiter=";"):
                ref = f"{nome}: {lin.get('empresa', '')} ({lin.get('anos') or lin.get('ano', '')})"
                for url in URL_RE.findall(";".join(v or "" for v in lin.values())):
                    out.setdefault(url.rstrip(".)"), []).append(ref)
    return out


def extensao(conteudo: bytes, tipo: str) -> str:
    if conteudo[:4] == b"%PDF":
        return ".pdf"
    if conteudo[:2] == b"PK":
        return ".zip"
    if "json" in tipo:
        return ".json"
    return ".html"


def completo(conteudo: bytes) -> bool:
    if conteudo[:4] == b"%PDF":
        return b"%%EOF" in conteudo[-2048:]
    return len(conteudo) > 0


def endereco(url: str) -> str:
    """O FRE inteiro (frmGerenciaPaginaFRE) é baixado pelo pacote do documento."""
    if "frmGerenciaPaginaFRE" in url:
        seq = re.search(r"NumeroSequencialDocumento=(\d+)", url).group(1)
        return ("https://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?"
                f"CodigoInstituicao=1&NumeroSequencialDocumento={seq}")
    return url


def util(conteudo: bytes, url: str) -> bytes | None:
    """Devolve o documento de fato, ou None se veio só a página do RAD."""
    if "frmExibirArquivoFRE" in url:
        m = re.search(rb'id="hdnConteudoArquivo"[^>]*value="([^"]+)"', conteudo)
        pdf = base64.b64decode(m.group(1)) if m else b""
        return pdf if pdf[:4] == b"%PDF" else None
    if "rad.cvm.gov.br" in url and conteudo[:4] != b"%PDF" and conteudo[:2] != b"PK":
        return None
    return conteudo


def baixar(url: str):
    """Baixa com até 8 tentativas; o RAD da CVM às vezes fecha a conexão ou devolve só a página."""
    ultimo, alvo = None, endereco(url)
    for tentativa in range(8):
        partes = []
        try:
            with requests.get(alvo, headers=CABECALHO, timeout=300, stream=True) as r:
                tipo = r.headers.get("content-type", "")
                status = r.status_code
                try:
                    for bloco in r.iter_content(1 << 16):
                        partes.append(bloco)
                except requests.exceptions.RequestException:
                    pass
            conteudo = util(b"".join(partes), url)
            if status == 200 and conteudo and completo(conteudo):
                return conteudo, tipo, "ok"
            ultimo = f"HTTP {status}, {len(conteudo or b'')} bytes"
        except requests.exceptions.RequestException as e:
            ultimo = type(e).__name__
        time.sleep(min(60, 2 ** (tentativa + 2)))
    return None, "", f"falhou ({ultimo})"


def main():
    DESTINO.mkdir(parents=True, exist_ok=True)
    linhas = []
    for i, (url, refs) in enumerate(sorted(citacoes().items()), 1):
        nome_zip = url.rsplit("/", 1)[-1]
        if "dados.cvm.gov.br" in url and nome_zip.endswith(".zip"):
            destino = DADOS / "raw" / nome_zip
            if destino.exists():
                linhas.append(dict(n=i, url=url, arquivo=f"raw/{nome_zip}", bytes=destino.stat().st_size,
                                   sha256=hashlib.sha256(destino.read_bytes()).hexdigest(),
                                   baixado_em="ver manifesto_raw.csv", status="ok (já em dados/raw)",
                                   citado_em=" | ".join(refs)))
                continue
        conteudo, tipo, status = baixar(url)
        quando = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        if conteudo is None:
            linhas.append(dict(n=i, url=url, arquivo="", bytes=0, sha256="", baixado_em=quando, status=status,
                               citado_em=" | ".join(refs)))
            print(f"{i:3d} FALHOU {url}")
            continue
        if "dados.cvm.gov.br" in url and nome_zip.endswith(".zip"):
            destino, rel = DADOS / "raw" / nome_zip, f"raw/{nome_zip}"
        elif "frmGerenciaPaginaFRE" in url:
            seq = re.search(r"NumeroSequencialDocumento=(\d+)", url).group(1)
            (DESTINO / "fre_completos").mkdir(exist_ok=True)
            destino = DESTINO / "fre_completos" / f"FRE_{seq}.zip"
            rel = f"fontes_revisao/fre_completos/{destino.name}"
        else:
            host = re.sub(r"https?://(www\.)?([^/]+).*", r"\2", url).replace(".", "_")
            destino = DESTINO / f"{i:03d}_{host}{extensao(conteudo, tipo)}"
            rel = f"fontes_revisao/{destino.name}"
        destino.write_bytes(conteudo)
        linhas.append(dict(n=i, url=url, arquivo=rel, bytes=len(conteudo),
                           sha256=hashlib.sha256(conteudo).hexdigest(), baixado_em=quando, status=status,
                           citado_em=" | ".join(refs)))
        print(f"{i:3d} {status} {rel} ({len(conteudo):,} bytes)")
        time.sleep(0.5)
    with open(DESTINO / "indice.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]), delimiter=";")
        w.writeheader()
        w.writerows(linhas)
    ok = sum(l["status"].startswith("ok") for l in linhas)
    print(f"{ok} de {len(linhas)} fontes guardadas; índice em {DESTINO / 'indice.csv'}")


if __name__ == "__main__":
    main()
