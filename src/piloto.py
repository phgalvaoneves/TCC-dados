"""
Piloto: 20 empresas de perfis diferentes x 2 anos (t = 2023 e 2024).

    python src/piloto.py

Saídas:
    dados/processed/piloto_firma_ano.csv   uma linha por firma-ano, com a coluna `alertas`
    dados/processed/piloto_bloco.csv       acionistas diretos de cada firma-ano e quem entrou no bloco
"""

import time

import pandas as pd

from extracao import RAIZ, extrair

EMPRESAS = {
    # perfil                                          CNPJ
    "Petrobras (estatal federal, ON+PN, N2)":        "33.000.167/0001-01",
    "Cemig (estatal estadual, ON+PN, N1)":           "17.155.730/0001-64",
    "Sabesp (estatal -> privatizada em 2024, NM)":   "43.776.517/0001-80",
    "Copel (estatal -> corporation em 2023, PNA/PNB)": "76.483.817/0001-20",
    "Eletrobras (corporation 2022, teto de voto)":   "00.001.180/0001-26",
    "Vale (sem controlador, NM)":                    "33.592.510/0001-54",
    "Embraer (sem controlador, NM)":                 "07.689.002/0001-89",
    "Lojas Renner (sem controlador, NM)":            "92.754.738/0001-62",
    "Localiza (fundadores, NM)":                     "16.670.085/0001-55",
    "WEG (família, holding, NM)":                    "84.429.695/0001-11",
    "Magazine Luiza (família, NM)":                  "47.960.950/0001-21",
    "Suzano (família, NM)":                          "16.404.287/0001-55",
    "JBS (família J&F, NM)":                         "02.916.265/0001-60",
    "Gerdau (família via holding listada, PN, N1)":  "33.611.500/0001-19",
    "Klabin (família, unit, N2)":                    "89.637.490/0001-45",
    "Taesa (controle compartilhado, unit, N2)":      "07.859.971/0001-30",
    "Usiminas (controle compartilhado, PNA/PNB)":    "60.894.730/0001-05",
    "Braskem (Novonor + Petrobras, PNA/PNB)":        "42.150.391/0001-70",
    "Ambev (estrangeiro, cadeia + fundação, Básico)": "07.526.557/0001-00",
    "Ultrapar (holding de acionistas, NM)":          "33.256.439/0001-39",
}
ANOS = [2023, 2024]


def main():
    linhas, blocos = [], []
    inicio = time.time()
    for perfil, cnpj in EMPRESAS.items():
        for t in ANOS:
            try:
                out, blk = extrair(cnpj, t)
            except Exception as e:  # o piloto serve justamente para achar esses casos
                out, blk = {"cnpj": cnpj, "ano": t, "alertas": f"ERRO: {type(e).__name__}: {e}"}, pd.DataFrame()
            out["perfil"] = perfil
            linhas.append(out)
            blocos.append(blk)
            print(f"{t} {perfil[:40]:40s} Q={out.get('q_tobin', float('nan')):6.3f} "
                  f"VOT={out.get('vot') or 0:6.2f} CFRd={out.get('cfr_dir') or 0:6.2f} "
                  f"CFRu={out.get('cfr_ult') or 0:6.2f} Wd={out.get('wedge_dir') or 0:6.2f} "
                  f"Wu={out.get('wedge_ult') or 0:6.2f} E={out.get('estatal', 0)}/{out.get('estatal_ind', 0)} "
                  f"S={out.get('semctrl', 0)} IGOV={out.get('igov', float('nan')):.3f}")
    df = pd.DataFrame(linhas)
    saida = RAIZ / "dados" / "processed"
    saida.mkdir(parents=True, exist_ok=True)
    df.to_csv(saida / "piloto_firma_ano.csv", index=False, sep=";", decimal=",", encoding="utf-8-sig")
    pd.concat(blocos).to_csv(saida / "piloto_bloco.csv", index=False, sep=";", decimal=",", encoding="utf-8-sig")
    print(f"\n{len(df)} firmas-ano em {time.time() - inicio:.0f} s; "
          f"{(df.alertas.fillna('') != '').sum()} com alertas. Arquivos em dados/processed/.")


if __name__ == "__main__":
    main()
