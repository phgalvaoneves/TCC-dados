# Base completa 2020–2024

**Data:** 30/09/2026. **Status:** base **congelada** (seção 6), depois da revisão manual, das checagens de consistência, da validação externa e da auditoria independente. Nenhuma regressão foi rodada antes do congelamento.

---

## 1. Como rodar

```
python src/rodar_painel.py        # ≈5 min; baixa o que faltar em dados/raw/
python src/checagens.py           # checagens de consistência
python src/validacao_externa.py   # valor de mercado × fonte externa
```

| Arquivo | Conteúdo |
|---|---|
| `dados/processed/painel_2020_2024.csv` | **A base**: uma linha por empresa-ano (1.276 linhas), todas as variáveis e a coluna `alertas` |
| `dados/processed/universo_funil.csv` | Quantas empresas saem em cada filtro, por ano (Tabela 1 do TCC) |
| `dados/processed/painel_bloco.csv` | Acionistas diretos de cada empresa-ano e as decisões do bloco (sem CPF) |
| `dados/processed/checagens.csv` | Achados das checagens de consistência |
| `dados/processed/validacao_externa.csv` | Valor de mercado do painel × fonte externa (72 empresas-ano) |
| `dados/log_revisao_manual.csv` | Cada decisão manual (acordos, marcações, casos de escala), com a fonte |
| `dados/manifesto_raw.csv` | Os arquivos brutos usados, com tamanho, data e SHA-256 |

**Código:** `src/universo.py` (quem entra), `src/extracao.py` (as variáveis), `src/rodar_painel.py` (roda tudo). As 68 regras estão em `plano/DECISOES_REGRAS.md`.

---

## 2. Funil da amostra (Tabela 1 do TCC)

| Etapa | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|
| Códigos de ação negociados na B3 no ano (raízes) | 330 | 380 | 365 | 353 | 344 |
| Empresas com negócio em ≥ 50% dos pregões | 268 | 318 | 319 | 306 | 302 |
| Com CNPJ identificado | 268 | 318 | 319 | 306 | 302 |
| Listada em 31/12 (negócio nos últimos 20 pregões) | 266 | 315 | 316 | 300 | 295 |
| Sem emissores estrangeiros | 265 | 314 | 315 | 299 | 294 |
| Sem financeiras | 233 | 280 | 285 | 272 | 269 |
| Sem holdings duplicadas | 229 | 276 | 281 | 268 | 266 |
| Exercício terminando em dezembro | 224 | 271 | 275 | 262 | 260 |
| Com DFP do ano t | 222 | 267 | 273 | 262 | 259 |
| **Com FRE do ano t−1 = base** | **221** | **261** | **273** | **262** | **259** |
| (−) PL ≤ 0 | 36 | 35 | 31 | 25 | 31 |
| **Especificação principal** | **185** | **226** | **242** | **237** | **228** |

**Total:** 1.276 empresas-ano na base (302 empresas) e **1.118 na especificação principal** (273 empresas).

---

## 3. Retrato da especificação principal (1.118 empresas-ano)

| Item | Número |
|---|---|
| Com controlador / sem controlador / propriedade faltante | 894 / 222 / 2 |
| Com wedge direto > 1 p.p. (identificam H2 e H4) | 224 empresas-ano (41 a 48 por ano), de 58 empresas |
| Com wedge pela cadeia > 1 p.p. (robustez h) | 392 |
| Estatais / estatais indiretas | 52 / 7 |
| Pirâmide material (CFR final > 1 p.p. abaixo do direto) | 258 |
| Bloco com acordo de controle verificado / com veículos do mesmo grupo | 67 / 48 |
| Preço imputado | 46 |
| Mudança de controle no próprio ano | 67 |
| Q de Tobin: mediana (P1–P99) | 0,84 (0,03–3,84); mínimo −0,40; máximo 7,93 |
| Segmento: NM / N2 / N1 / Básico / Bovespa Mais | 774 / 66 / 71 / 195 / 12 |

Preenchimento: Q, ROA, IGOV, tamanho e alavancagem em 100%; VOT, CFR e wedge em 99,8% (PBG 2020 e PRIO 2024 têm FRE sem acionista direto); crescimento em 99,0%.

**Q muito baixo ou negativo** (GetNinjas, Enjoei, Melnick, Monark, Westwing): empresas com muito caixa. A fórmula de Chung e Pruitt subtrai o ativo circulante, e o Q pode ficar negativo. É da fórmula, não erro de dado; a winsorização trata, e a robustez (i) usa valor de mercado ÷ ativo.

---

## 4. Como a base foi revisada

| Camada | O que fez | Resultado |
|---|---|---|
| Exemplo manual | Petrobras 2024 calculada à mão (`plano/EXEMPLO_PETROBRAS.md`) | Confere com o código |
| Piloto auditado | 20 empresas × 2 anos, auditoria independente (`plano/PILOTO.md`) | 16 correções, 15 aceitas (regras 1–16) |
| Rodada completa | Base inteira, alertas por tipo | Regras 17–25 |
| Checagens de consistência | Identidade contábil, limites, saltos entre anos, classificações (`src/checagens.py`) | Regras 26–38 |
| Validação externa | 72 empresas-ano da fila de escala × Stock Analysis (41), Yahoo Finance (14), FRE e ITR (15), InfoMoney e Sabbius (1 cada) | 71 conferem (±10%); a restante é defasagem da fonte |
| Revisão dos acordos | 55 companhias: acordos no IPE e FRE (lotes A a D) | 21 com acordo de controle; regras 39–41, 61 e 68 |
| Auditoria independente | Recálculo de 39 empresas-ano do zero; 4 lentes de revisão de código com verificação cética; crítico de completude | Regras 42–67. O erro mais grave da revisão toda, achado antes dela: o COTAHIST fora de ordem de data (regra 33) |

**O que as checagens ainda apontam e não é erro** (fica como está):
- **Nº de ações que muda mais de 3 vezes:** grupamentos e desdobramentos reais (Magalu, Méliuz, Dotz, Kora, Cosan) e conversões de dívida em ações (Americanas, Restoque). O preço da B3 não é ajustado, e o valor de mercado continua certo quando nº de ações e preço são da mesma data.
- **Saltos de VOT > 20 p.p.:** IPO (Boa Safra, Allied), fusão (Hapvida), saída de sócio do acordo (SBF, HBR, Multilaser), fim de acordo ou mudança de divulgação (Eucatex 2023: a IFF Holding, da família Maluf, passa a aparecer como controladora).
- **Segmento B3 ≠ FCA:** o painel usa o sufixo do código na B3 em dezembro de t; o FCA às vezes está desatualizado.
- **Dívida > ativo:** 41 dos 43 casos têm PL ≤ 0 e já estão fora da especificação principal.

**Limitações conhecidas** (vão para o texto do TCC): o wedge pela cadeia (robustez h) não teve as cadeias de 3 ou mais níveis revisadas uma a uma; parte das marcações de mudança de controle é troca de nome ou reorganização, o que torna a robustez (e) conservadora; o IGOV é autodeclarado.

---

## 5. Decisões dos autores que continuam em aberto

Os casos abaixo seguem a regra documentada, mas pedem o olhar da dupla e do orientador:
- **CSN (CFL Ana) e Eletromidia 2024 (Globo):** o acordo vincula o voto na eleição do conselho, mas trata a Vicunha e a Vesuvius como únicas controladoras. Entraram no bloco pelo art. 116.
- **Classe com preço velho (regra 46)** e **tolerância de 1 p.p. para PIRAMIDE (regra 53)**: escolhas metodológicas tomadas antes das regressões; os verificadores da auditoria as consideraram defensáveis, mas diferentes das regras anteriores.
- **Robustez (f):** exclui Eletrobras, Copel e Embraer em todos os anos, como diz o texto do plano (a leitura alternativa é excluir só os anos com teto).
- **TPI 2023 e 2024 (achado em 03/10/2026, depois do congelamento, na verificação de H8):** a composição do capital das DFP de 2022 a 2024 não registra o grupamento de 4 para 1 de abril de 2023 (176 milhões de ações, contra 44 milhões na posição acionária dos FRE de 2022 a 2024 e no VLMO, que registra o grupamento). O painel usa 173,5 milhões de ações em circulação com o preço de depois do grupamento, e o Q da TPI fica superestimado em 2023 (0,878 contra cerca de 0,685) e em 2024 (0,910 contra cerca de 0,668). Corrigir muda a base congelada e, portanto, todos os modelos; se a dupla corrigir, a mudança é posterior ao congelamento e tem de ser declarada.

---

## 6. Congelamento

A base foi congelada em 30/09/2026, antes de qualquer regressão, com os arquivos abaixo (SHA-256):

| Arquivo | SHA-256 |
|---|---|
| `dados/processed/painel_2020_2024.csv` | `f9241a25aeb3ef1f2d037e17a42b49b8b940540eaecf485be3cc00d5865a3989` |
| `dados/processed/painel_bloco.csv` | `9c8d733dfa63393491a7c3fa069db8b106853e6ca91b08c7eff722946f58ebd2` |
| `dados/manifesto_raw.csv` | `02aca041a1c091d9fa2a9d40873d62f4d46a7ec09fc0c088c88975e0741c7d79` |

O commit que registra este congelamento vem **antes** do commit dos resultados (`resultados/`) no histórico do git. Qualquer mudança posterior na base tem de ser declarada no TCC.
