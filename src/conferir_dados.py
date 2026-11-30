"""
Confere se a pasta dados/ está completa e íntegra, comparando o SHA-256 de cada arquivo com os registros.

    python src/conferir_dados.py

- dados/raw/: os 34 arquivos brutos que montaram a base, contra dados/manifesto_raw.csv, e os baixados
  depois do congelamento (VLMO, FRE 2018, ITR 2024), contra dados/manifesto_raw_complementar.csv;
- dados/fontes_revisao/: as fontes das decisões manuais e da validação externa, contra o índice da pasta;
- dados/processed/: a base congelada, contra o resumo registrado em plano/BASE_COMPLETA.md.

Termina com "Tudo confere" ou com a lista do que falta ou difere.
"""

import csv
import hashlib
import re

from extracao import RAIZ

DADOS = RAIZ / "dados"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def ler(p):
    with open(p, encoding="utf-8-sig") as f:
        primeira = f.readline()
        f.seek(0)
        return list(csv.DictReader(f, delimiter=";" if ";" in primeira else ","))


def main():
    problemas, n = [], 0
    for r in ler(DADOS / "manifesto_raw.csv"):
        p = DADOS / "raw" / r["arquivo"]
        n += 1
        if not p.exists():
            problemas.append(f"falta dados/raw/{r['arquivo']}")
        elif sha(p) != r["sha256"]:
            problemas.append(f"difere do manifesto: dados/raw/{r['arquivo']}")
    for r in ler(DADOS / "manifesto_raw_complementar.csv"):
        p = DADOS / "raw" / r["arquivo"]
        n += 1
        if not p.exists():
            problemas.append(f"falta dados/raw/{r['arquivo']}")
        elif sha(p) != r["sha256"]:
            problemas.append(f"difere do manifesto complementar: dados/raw/{r['arquivo']}")
    for r in ler(DADOS / "fontes_revisao" / "indice.csv"):
        if not r["arquivo"]:
            continue
        p = DADOS / r["arquivo"]
        n += 1
        if not p.exists():
            problemas.append(f"falta dados/{r['arquivo']}")
        elif sha(p) != r["sha256"]:
            problemas.append(f"difere do índice: dados/{r['arquivo']}")
    congelados = re.findall(r"\| `(dados/[^`]+)` \| `([0-9a-f]{64})` \|",
                            (RAIZ / "plano" / "BASE_COMPLETA.md").read_text(encoding="utf-8"))
    for caminho, h in congelados:
        n += 1
        if not (RAIZ / caminho).exists():
            problemas.append(f"falta {caminho}")
        elif sha(RAIZ / caminho) != h:
            problemas.append(f"difere do congelamento: {caminho}")
    print(f"{n} arquivos conferidos.")
    if problemas:
        print("Problemas:")
        for p in problemas:
            print("  -", p)
    else:
        print("Tudo confere.")


if __name__ == "__main__":
    main()
