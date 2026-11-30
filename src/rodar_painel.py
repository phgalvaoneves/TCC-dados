"""
Rodada completa: universo 2020-2024 -> variáveis de cada empresa-ano -> painel.

    python src/rodar_painel.py

Saídas em dados/processed/:
    universo_funil.csv      quantas empresas saem em cada filtro, por ano (Tabela 1 do TCC)
    painel_2020_2024.csv    uma linha por empresa-ano, com a coluna `alertas`
    painel_bloco.csv        acionistas diretos e decisões do bloco, por empresa-ano
    alertas_por_tipo.csv    contagem de cada tipo de alerta (fila de revisão manual)
e dados/manifesto_raw.csv: arquivos brutos usados, com tamanho, data e SHA-256.
"""

import hashlib
import re
import time
from collections import Counter
from datetime import datetime, timezone

import pandas as pd

from extracao import RAIZ, RAW, extrair
from universo import cadastro, ponte_raiz_cnpj, universo

ANOS = range(2020, 2025)
SAIDA = RAIZ / "dados" / "processed"
CSV = dict(index=False, sep=";", decimal=",", encoding="utf-8-sig")


def manifesto():
    """Registra os brutos da base. Os baixados depois do congelamento ficam no manifesto complementar, e o
    arquivo que não mudou mantém a data do registro anterior (num clone, a data do disco é a do checkout)."""
    destino = RAIZ / "dados" / "manifesto_raw.csv"
    complementar = RAIZ / "dados" / "manifesto_raw_complementar.csv"
    antes = pd.read_csv(destino).set_index("arquivo") if destino.exists() else None
    fora = set(pd.read_csv(complementar).arquivo) if complementar.exists() else set()
    linhas = []
    for f in sorted(RAW.iterdir()):
        if f.name in fora:
            continue
        h = hashlib.sha256(f.read_bytes()).hexdigest()
        if antes is not None and f.name in antes.index and antes.at[f.name, "sha256"] == h:
            data = antes.at[f.name, "baixado_em"]
        else:
            data = datetime.fromtimestamp(f.stat().st_mtime, timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        linhas.append((f.name, f.stat().st_size, data, h))
    pd.DataFrame(linhas, columns=["arquivo", "bytes", "baixado_em", "sha256"]).to_csv(destino, index=False)


def main():
    inicio = time.time()
    SAIDA.mkdir(parents=True, exist_ok=True)
    ponte, cad = ponte_raiz_cnpj(), cadastro()

    funis, linhas, blocos = [], [], []
    for t in ANOS:
        uni, funil, sem_cnpj = universo(t, ponte, cad)
        funis += [(t, etapa, n) for etapa, n in funil]
        if sem_cnpj:
            print(f"{t}: raízes líquidas sem CNPJ (completar PONTE_MANUAL): {sem_cnpj}")
        for i, r in enumerate(uni.itertuples(), 1):
            try:
                out, blk = extrair(r.cnpj, t, set(r.raizes))
            except Exception as e:  # registra e segue; o erro vira alerta
                out, blk = {"cnpj": r.cnpj, "ano": t, "nome": r.nome,
                            "alertas": f"ERRO: {type(e).__name__}: {e}"}, pd.DataFrame()
            out["raizes"] = " ".join(r.raizes)
            linhas.append(out)
            blocos.append(blk)
            if i % 50 == 0:
                print(f"  {t}: {i}/{len(uni)}  ({time.time() - inicio:.0f} s)", flush=True)
        print(f"{t}: {len(uni)} empresas", flush=True)

    painel = pd.DataFrame(linhas)
    pd.DataFrame(funis, columns=["ano", "etapa", "empresas"]).to_csv(SAIDA / "universo_funil.csv", **CSV)
    painel.to_csv(SAIDA / "painel_2020_2024.csv", **CSV)
    pd.concat(blocos).to_csv(SAIDA / "painel_bloco.csv", **CSV)

    # Fila de revisão: tipos de alerta (números trocados por #) e quantas empresas-ano cada um tem.
    tipos = Counter()
    for a in painel.alertas.fillna(""):
        for x in filter(None, a.split("; ")):
            tipos[re.sub(r"\d+(?:[.,]\d+)*", "#", x.split(":")[0] if x.startswith(("pirâmide", "mudança")) else x)[:120]] += 1
    pd.DataFrame(tipos.most_common(), columns=["alerta", "empresas_ano"]).to_csv(SAIDA / "alertas_por_tipo.csv", **CSV)
    manifesto()
    print(f"\n{len(painel)} empresas-ano em {time.time() - inicio:.0f} s; "
          f"{painel.alertas.fillna('').str.startswith('ERRO').sum()} com erro. Saídas em dados/processed/.")


if __name__ == "__main__":
    main()
