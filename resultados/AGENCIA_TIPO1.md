# Conflito entre gestores e acionistas (H8)

Plano: `plano/PLANO_PRE_ANALISE.md`, seção 9 (registrado em 03/10/2026). Amostra de regressão de `src/analise.py` (N = 1105, 271 empresas); o Modelo 6 usa as empresas-ano com as três medidas preenchidas: N = 1063, 265 empresas, 219 empresas-ano sem controlador (64 empresas). Medidas por empresa-ano em `dados/processed/agencia_tipo1.csv`.

Primeira execução: versão de 03/10/2026. Depois dela, a verificação independente achou e corrigiu erros de construção (pessoas sem CPF contadas como uma só; nº de ações de 2020 com linhas de capital de 2020; ×1.000 indevido na Via Varejo 2020; DFP de casca na AES Brasil 2021). Nenhuma decisão mudou.

## Decisão sobre H8
| Hipótese | Enunciado | Estimativa | Decisão pelo plano |
|---|---|---|---|
| H8a | Participação dos administradores × Q mais positiva sem controlador | c = +0.844 (p = 0.076; IC -0.087 a 1.775) | Não confirmada |
| H8b | Independentes × Q mais positiva sem controlador | c = -0.289 (p = 0.208; IC -0.739 a 0.161) | Não confirmada (sinal oposto) |
| H8c | Despesas G&A ÷ receita × Q mais negativa sem controlador | c = -0.502 (p = 0.094; IC -1.091 a 0.086) | Não confirmada |

A decisão usa só o p do erro agrupado a 5%, como no plano.

## Modelo 6 (Q; MQO, EF de setor e ano, erro agrupado por empresa)
PART_ADM, INDEP e GA_REC centradas na média da amostra do modelo; o coeficiente da medida é a inclinação nas empresas com controlador (b) e o da interação é a diferença nas sem controlador (c). *** p < 0,01; ** p < 0,05; * p < 0,10, pelo erro agrupado com referência normal (as estrelas usam o p sem arredondar). SEMCTRL compara com o controle privado empresas com as três medidas na média da amostra inteira.

|  | Modelo 6 (H8) |
|---|---|
| PART_ADMc | -0.411 |
| PART_ADMc (ep) | (0.268) |
| PART_ADMc × SEMCTRL | 0.844* |
| PART_ADMc × SEMCTRL (ep) | (0.475) |
| INDEPc | -0.049 |
| INDEPc (ep) | (0.165) |
| INDEPc × SEMCTRL | -0.289 |
| INDEPc × SEMCTRL (ep) | (0.229) |
| GA_RECc | -0.087 |
| GA_RECc (ep) | (0.172) |
| GA_RECc × SEMCTRL | -0.502* |
| GA_RECc × SEMCTRL (ep) | (0.300) |
| SEMCTRL | 0.039 |
| SEMCTRL (ep) | (0.076) |
| ESTATAL | -0.456*** |
| ESTATAL (ep) | (0.140) |
| ESTATAL_IND | -0.053 |
| ESTATAL_IND (ep) | (0.216) |
| TAM | 0.009 |
| TAM (ep) | (0.028) |
| ALAV | -0.536** |
| ALAV (ep) | (0.261) |
| CRESC | 0.171*** |
| CRESC (ep) | (0.060) |
| NM | -0.187* |
| NM (ep) | (0.107) |
| N2 | 0.018 |
| N2 (ep) | (0.216) |
| N1 | -0.212* |
| N1 (ep) | (0.123) |
| N | 1063 |
| Empresas | 265 |
| Empresas-ano sem controlador | 219 |
| R² ajustado | 0.220 |

Intervalos de 95%:
- PART_ADMc: -0.411 (IC 95% -0.936 a 0.114; p = 0.125)
- PART_ADMc × SEMCTRL: 0.844 (IC 95% -0.087 a 1.775; p = 0.076)
- INDEPc: -0.049 (IC 95% -0.373 a 0.274; p = 0.765)
- INDEPc × SEMCTRL: -0.289 (IC 95% -0.739 a 0.161; p = 0.208)
- GA_RECc: -0.087 (IC 95% -0.424 a 0.249; p = 0.610)
- GA_RECc × SEMCTRL: -0.502 (IC 95% -1.091 a 0.086; p = 0.094)
- SEMCTRL: 0.039 (IC 95% -0.110 a 0.189; p = 0.607)

Inclinação de cada medida em cada grupo (b e b + c):

| medida | grupo | inclinacao | ep | p | ic_inf | ic_sup |
|---|---|---|---|---|---|---|
| PART_ADM | Com controlador | -0.411 | 0.268 | 0.125 | -0.936 | 0.114 |
| PART_ADM | Sem controlador | 0.433 | 0.404 | 0.283 | -0.358 | 1.225 |
| INDEP | Com controlador | -0.049 | 0.165 | 0.765 | -0.373 | 0.274 |
| INDEP | Sem controlador | -0.338 | 0.167 | 0.043 | -0.665 | -0.011 |
| GA_REC | Com controlador | -0.087 | 0.172 | 0.610 | -0.424 | 0.249 |
| GA_REC | Sem controlador | -0.590 | 0.269 | 0.028 | -1.117 | -0.063 |

SEMCTRL avaliado nas médias de cada grupo (sem controlador × controle privado): -0.049 (ep 0.076; p = 0.516).

Tamanho: c por desvio-padrão da medida nas empresas sem controlador, com o intervalo de 95% e o efeito mínimo detectável (80% de poder a 5%, 2,8 erros-padrão):

| medida | dp nas sem controlador | c por dp | IC inf por dp | IC sup por dp | efeito mínimo detectável por dp |
|---|---|---|---|---|---|
| PART_ADM | 0.151 | 0.127 | -0.013 | 0.268 | 0.201 |
| INDEP | 0.257 | -0.074 | -0.190 | 0.041 | 0.165 |
| GA_REC | 0.219 | -0.110 | -0.239 | 0.019 | 0.184 |

## Robustez R10 a R21
b: inclinação com controlador; c: diferença nas sem controlador (interação); decisão pela regra de H8 aplicada à interação, com o sinal previsto de cada medida (REM_ACOES e GIRO: c > 0; CEO_CA: c < 0). Cada variação usa as empresas-ano da amostra de regressão com as suas próprias medidas preenchidas (por isso R12, R13, R14 e R20 têm N diferente do Modelo 6). Em R11, o VM/ativo é winsorizado, como em (i) e R2. Controles constantes na subamostra saem do modelo (R17: NM, N2, N1 e ESTATAL_IND; R18: ESTATAL e ESTATAL_IND).

| variacao | N | empresas | sem_controlador | alinhamento: medida | alinhamento: b | alinhamento: p_b | alinhamento: c | alinhamento: p_c | alinhamento: decisão | monitoramento: medida | monitoramento: b | monitoramento: p_b | monitoramento: c | monitoramento: p_c | monitoramento: decisão | custo: medida | custo: b | custo: p_b | custo: c | custo: p_c | custo: decisão |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Principal (Modelo 6) | 1063 | 265 | 219 | PART_ADM | -0.411 | 0.125 | 0.844 | 0.076 | Não confirmada | INDEP | -0.049 | 0.765 | -0.289 | 0.208 | Não confirmada (sinal oposto) | GA_REC | -0.087 | 0.610 | -0.502 | 0.094 | Não confirmada |
| R10 ROA | 1063 | 265 | 219 | PART_ADM | -0.044 | 0.192 | 0.037 | 0.469 | Não confirmada | INDEP | -0.010 | 0.661 | -0.000 | 0.998 | Não confirmada (sinal oposto) | GA_REC | -0.137 | 0.004 | -0.059 | 0.337 | Não confirmada |
| R11 VM/ativo | 1063 | 265 | 219 | PART_ADM | -0.493 | 0.055 | 0.852 | 0.064 | Não confirmada | INDEP | -0.118 | 0.510 | -0.068 | 0.764 | Não confirmada (sinal oposto) | GA_REC | -0.135 | 0.442 | -0.246 | 0.362 | Não confirmada |
| R12 Só PART_ADM | 1063 | 265 | 219 | PART_ADM | -0.430 | 0.104 | 0.771 | 0.120 | Não confirmada |  |  |  |  |  |  |  |  |  |  |  |  |
| R12 Só INDEP | 1105 | 271 | 222 |  |  |  |  |  |  | INDEP | -0.033 | 0.838 | -0.357 | 0.139 | Não confirmada (sinal oposto) |  |  |  |  |  |  |
| R12 Só GA_REC | 1105 | 271 | 222 |  |  |  |  |  |  |  |  |  |  |  |  | GA_REC | -0.071 | 0.695 | -0.468 | 0.134 | Não confirmada |
| R13 REM_ACOES no lugar de PART_ADM | 1058 | 265 | 219 | REM_ACOES | 0.140 | 0.424 | 0.035 | 0.898 | Não confirmada | INDEP | -0.044 | 0.782 | -0.360 | 0.099 | Não confirmada (sinal oposto) | GA_REC | -0.082 | 0.636 | -0.421 | 0.147 | Não confirmada |
| R14 CEO_CA no lugar de INDEP | 971 | 257 | 203 | PART_ADM | -0.363 | 0.158 | 0.689 | 0.127 | Não confirmada | CEO_CA | -0.157 | 0.024 | 0.081 | 0.573 | Não confirmada (sinal oposto) | GA_REC | -0.231 | 0.142 | -0.291 | 0.380 | Não confirmada |
| R15 GIRO no lugar de GA_REC | 1063 | 265 | 219 | PART_ADM | -0.368 | 0.173 | 0.735 | 0.130 | Não confirmada | INDEP | -0.066 | 0.693 | -0.299 | 0.201 | Não confirmada (sinal oposto) | GIRO | 0.202 | 0.070 | -0.148 | 0.226 | Não confirmada (sinal oposto) |
| R16 Sem controlador estrito | 941 | 244 | 97 | PART_ADM | -0.398 | 0.150 | -0.127 | 0.892 | Não confirmada (sinal oposto) | INDEP | -0.098 | 0.577 | 0.313 | 0.424 | Não confirmada | GA_REC | -0.050 | 0.772 | -0.627 | 0.088 | Não confirmada |
| R17 Só Novo Mercado | 760 | 190 | 206 | PART_ADM | -0.552 | 0.083 | 1.032 | 0.050 | Confirmada | INDEP | 0.067 | 0.736 | -0.296 | 0.310 | Não confirmada (sinal oposto) | GA_REC | -0.412 | 0.041 | -0.164 | 0.662 | Não confirmada |
| R18 Sem estatais diretas e indiretas | 1004 | 255 | 219 | PART_ADM | -0.427 | 0.111 | 0.857 | 0.070 | Não confirmada | INDEP | -0.069 | 0.697 | -0.264 | 0.266 | Não confirmada (sinal oposto) | GA_REC | -0.088 | 0.647 | -0.518 | 0.096 | Não confirmada |
| R19 Com IGOVc, VOT, VOT², WEDGE e PIRAMIDE | 1063 | 265 | 219 | PART_ADM | -0.310 | 0.252 | 0.944 | 0.057 | Não confirmada | INDEP | -0.078 | 0.632 | -0.364 | 0.122 | Não confirmada (sinal oposto) | GA_REC | -0.105 | 0.553 | -0.530 | 0.092 | Não confirmada |
| R20 INDEP pelo FRE de t−2 | 1006 | 264 | 209 | PART_ADM | -0.373 | 0.155 | 0.568 | 0.189 | Não confirmada | INDEP | -0.004 | 0.981 | -0.149 | 0.506 | Não confirmada (sinal oposto) | GA_REC | -0.097 | 0.574 | -0.323 | 0.291 | Não confirmada |
| R21 Sem winsorização | 1063 | 265 | 219 | PART_ADM | -0.506 | 0.064 | 0.883 | 0.083 | Não confirmada | INDEP | -0.090 | 0.684 | -0.247 | 0.378 | Não confirmada (sinal oposto) | GA_REC | 0.014 | 0.208 | -0.233 | 0.188 | Não confirmada |

Coeficientes de IGOVc, VOT, VOT², WEDGE e PIRAMIDE em R19: IGOVc = 0.742 (p = 0.009); VOT = -0.989 (p = 0.169); VOT2 = 0.964 (p = 0.100); WEDGE = -0.156 (p = 0.560); PIRAMIDE = -0.062 (p = 0.358).

## Precisão (fora do plano; não muda a decisão)
Wild cluster bootstrap por empresa (pesos de Webb, B = 9.999): restrito (p_wcr) e não restrito (p_wcu), como na Tabela 14 de H5 a H7. p_holm: p das seis inclinações ajustado por Holm.

| estimativa | coef | ep | p_normal | p_wcr | p_wcu | empresas_do_grupo | empresas | p_holm |
|---|---|---|---|---|---|---|---|---|
| c1: PART_ADMc × SEMCTRL | 0.844 | 0.475 | 0.076 | 0.134 | 0.117 | 64 | 265 |  |
| c2: INDEPc × SEMCTRL | -0.289 | 0.229 | 0.208 | 0.240 | 0.234 | 64 | 265 |  |
| c3: GA_RECc × SEMCTRL | -0.502 | 0.300 | 0.094 | 0.144 | 0.126 | 64 | 265 |  |
| SEMCTRL | 0.039 | 0.076 | 0.607 | 0.636 | 0.635 | 64 | 265 |  |
| Inclinação de PART_ADM sem controlador | 0.433 | 0.404 | 0.283 | 0.390 | 0.370 | 64 | 265 | 0.850 |
| Inclinação de INDEP sem controlador | -0.338 | 0.167 | 0.043 | 0.062 | 0.061 | 64 | 265 | 0.213 |
| Inclinação de GA_REC sem controlador | -0.590 | 0.269 | 0.028 | 0.086 | 0.054 | 64 | 265 | 0.170 |
| Inclinação de PART_ADM com controlador | -0.411 | 0.268 | 0.125 | 0.207 | 0.174 | 64 | 265 | 0.500 |
| Inclinação de INDEP com controlador | -0.049 | 0.165 | 0.765 | 0.780 | 0.781 | 64 | 265 | 1.000 |
| Inclinação de GA_REC com controlador | -0.087 | 0.172 | 0.610 | 0.655 | 0.663 | 64 | 265 | 1.000 |

Retirada de uma empresa por vez (todas as empresas da amostra do Modelo 6):

| interação | estimativa | mínimo | sem (mínimo) | máximo | sem (máximo) | trocas de sinal | p < 0,05 no sinal previsto | p < 0,05 no sinal oposto | p ≥ 0,10 | retiradas |
|---|---|---|---|---|---|---|---|---|---|---|
| c1 | 0.844 | 0.483 | Terra Santa Propriedades Agrícolas S.A. | 1.021 | MONTEIRO ARANHA S.A. | 0 | 5 | 0 | 9 | 265 |
| c2 | -0.289 | -0.392 | WEG S.A. | -0.204 | TREVISA INVESTIMENTOS S.A. | 0 | 0 | 0 | 263 | 265 |
| c3 | -0.502 | -0.634 | BRASIL BROKERS PARTICIPACOES S.A. | -0.372 | BIOMM S.A. | 0 | 3 | 0 | 37 | 265 |

## Análises exploratórias (feitas depois da primeira execução; não decidem hipótese)
E1 e E2: triagem de dupla contagem no VLMO consolidado (saldo de janeiro igual a 2, 3 ou 4 vezes o saldo de um mês vizinho, sem movimentação que explique o salto; ver saldo_suspeito). E3: as empresas sem controlador em que conselho e diretoria têm mais da metade das ações. E4: conta 3.04.02 zerada porque a empresa lança as despesas gerais e administrativas em outra linha. E5: o código 39 (conselheiro que também é diretor) entra no conselho como não independente. E6: R12 na amostra comum.

| analise | N | sem_controlador | c1 | p_c1 | c2 | p_c2 | c3 | p_c3 |
|---|---|---|---|---|---|---|---|---|
| E1 Sem as empresas-ano com saldo do VLMO suspeito de dupla contagem | 1034 | 210 | 0.809 | 0.185 | -0.278 | 0.230 | -0.398 | 0.219 |
| E2 Saldos suspeitos divididos pelo múltiplo | 1063 | 219 | 0.864 | 0.124 | -0.283 | 0.217 | -0.495 | 0.100 |
| E3 Sem as empresas-ano sem controlador com PART_ADM > 0,5 | 1057 | 213 | 0.496 | 0.391 | -0.256 | 0.260 | -0.411 | 0.180 |
| E4 GA_REC faltante quando a conta 3.04.02 vem zerada | 1055 | 219 | 0.847 | 0.075 | -0.276 | 0.227 | -0.490 | 0.105 |
| E5 Código 39 sem suplente no conselho | 1063 | 219 | 0.841 | 0.079 | -0.295 | 0.198 | -0.523 | 0.086 |
| E6 R12 na amostra do Modelo 6: só PART_ADM | 1063 | 219 | 0.771 | 0.120 |  |  |  |  |
| E6 R12 na amostra do Modelo 6: só INDEP | 1063 | 219 |  |  | -0.320 | 0.174 |  |  |
| E6 R12 na amostra do Modelo 6: só GA_REC | 1063 | 219 |  |  |  |  | -0.382 | 0.218 |

## Medidas de Tipo I por grupo (descritiva, seção 9.5)
Médias por grupo e diferença de cada grupo em relação ao controle privado por MQO com EF de ano e erro agrupado por empresa, sem outros controles. GA_REC e GIRO winsorizadas. ESTATAL_IND = 1 em só duas empresas: o p dessa coluna não deve ser interpretado; o grupo estatal tem 11 empresas, e o erro agrupado com referência normal tende a subestimar a incerteza nessa coluna.

| medida | média: Controle privado | média: Sem controlador | média: Estatal | média: Estatal indireta | dif. sem controlador | p sem controlador | dif. estatal | p estatal | dif. estatal indireta | p estatal indireta | empresas-ano |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PART_ADM | 0.041 | 0.086 | 0.011 | 0.001 | 0.045 | 0.013 | -0.029 | 0.011 | -0.041 | 0.000 | 1063 |
| REM_ACOES | 0.141 | 0.282 | 0.030 | 0.000 | 0.141 | 0.000 | -0.108 | 0.000 | -0.145 | 0.000 | 1058 |
| REM_VAR | 0.308 | 0.272 | 0.137 | 0.360 | -0.036 | 0.074 | -0.168 | 0.000 | 0.052 | 0.000 | 1058 |
| INDEP | 0.328 | 0.600 | 0.424 | 0.289 | 0.272 | 0.000 | 0.100 | 0.146 | -0.038 | 0.074 | 1105 |
| CEO_CA | 0.406 | 0.282 | 0.708 | 0.000 | -0.124 | 0.058 | 0.300 | 0.012 | -0.408 | 0.000 | 1008 |
| DUAL | 0.070 | 0.010 | 0.067 | 0.000 | -0.059 | 0.002 | -0.004 | 0.936 | -0.072 | 0.000 | 933 |
| COMITE_AUD | 0.703 | 0.887 | 0.981 | 1.000 | 0.185 | 0.000 | 0.293 | 0.000 | 0.287 | 0.000 | 1105 |
| GA_REC | 0.118 | 0.180 | 0.124 | 0.261 | 0.063 | 0.025 | 0.006 | 0.866 | 0.143 | 0.488 | 1105 |
| GIRO | 0.657 | 0.615 | 0.406 | 0.153 | -0.043 | 0.618 | -0.249 | 0.000 | -0.507 | 0.000 | 1105 |
| CAIXA_AT | 0.104 | 0.121 | 0.100 | 0.058 | 0.017 | 0.358 | -0.004 | 0.884 | -0.047 | 0.001 | 1104 |

Medianas:

| medida | mediana: Controle privado | mediana: Sem controlador | mediana: Estatal | mediana: Estatal indireta |
|---|---|---|---|---|
| PART_ADM | 0.002 | 0.021 | 0.000 | 0.000 |
| REM_ACOES | 0.005 | 0.254 | 0.000 | 0.000 |
| REM_VAR | 0.305 | 0.275 | 0.157 | 0.351 |
| INDEP | 0.333 | 0.600 | 0.464 | 0.308 |
| CEO_CA | 0.000 | 0.000 | 1.000 | 0.000 |
| DUAL | 0.000 | 0.000 | 0.000 | 0.000 |
| COMITE_AUD | 1.000 | 1.000 | 1.000 | 1.000 |
| GA_REC | 0.069 | 0.109 | 0.091 | 0.067 |
| GIRO | 0.572 | 0.500 | 0.386 | 0.160 |
| CAIXA_AT | 0.076 | 0.081 | 0.067 | 0.063 |

Empresas-ano com cada medida preenchida, por grupo:

|  | Controle privado | Sem controlador | Estatal | Estatal indireta | Todas |
|---|---|---|---|---|---|
| PART_ADM | 785 | 219 | 52 | 7 | 1063 |
| REM_ACOES | 780 | 219 | 52 | 7 | 1058 |
| REM_VAR | 778 | 221 | 52 | 7 | 1058 |
| INDEP | 824 | 222 | 52 | 7 | 1105 |
| CEO_CA | 748 | 206 | 48 | 6 | 1008 |
| DUAL | 687 | 195 | 45 | 6 | 933 |
| COMITE_AUD | 824 | 222 | 52 | 7 | 1105 |
| GA_REC | 824 | 222 | 52 | 7 | 1105 |
| GIRO | 824 | 222 | 52 | 7 | 1105 |
| CAIXA_AT | 823 | 222 | 52 | 7 | 1104 |

Correlações de Spearman (amostra de regressão, par a par):

|  | PART_ADM | REM_ACOES | INDEP | CEO_CA | GA_REC | GIRO | IGOV | VOT | TAM | Q |
|---|---|---|---|---|---|---|---|---|---|---|
| PART_ADM | 1.00 | 0.23 | 0.11 | -0.01 | 0.27 | -0.02 | -0.06 | -0.30 | -0.25 | -0.15 |
| REM_ACOES | 0.23 | 1.00 | 0.25 | -0.12 | 0.07 | -0.08 | 0.32 | -0.36 | 0.25 | 0.08 |
| INDEP | 0.11 | 0.25 | 1.00 | -0.08 | 0.03 | -0.06 | 0.36 | -0.50 | 0.19 | -0.18 |
| CEO_CA | -0.01 | -0.12 | -0.08 | 1.00 | 0.13 | -0.08 | -0.20 | 0.12 | -0.10 | -0.09 |
| GA_REC | 0.27 | 0.07 | 0.03 | 0.13 | 1.00 | -0.43 | -0.11 | -0.18 | -0.41 | -0.10 |
| GIRO | -0.02 | -0.08 | -0.06 | -0.08 | -0.43 | 1.00 | 0.03 | 0.16 | -0.12 | 0.07 |
| IGOV | -0.06 | 0.32 | 0.36 | -0.20 | -0.11 | 0.03 | 1.00 | -0.27 | 0.46 | -0.01 |
| VOT | -0.30 | -0.36 | -0.50 | 0.12 | -0.18 | 0.16 | -0.27 | 1.00 | -0.08 | 0.12 |
| TAM | -0.25 | 0.25 | 0.19 | -0.10 | -0.41 | -0.12 | 0.46 | -0.08 | 1.00 | 0.07 |
| Q | -0.15 | 0.08 | -0.18 | -0.09 | -0.10 | 0.07 | -0.01 | 0.12 | 0.07 | 1.00 |

## Conferências da construção
|  | empresas-ano |
|---|---|
| Formulário VLMO de janeiro de t | 1054 |
| VLMO: mês mais recente de t−1 (sem o de janeiro de t) | 12 |
| Sem VLMO em janeiro de t nem em t−1 | 39 |
| PART_ADM acima de 1 (faltante) | 3 |
| Units convertidas em ações | 26 |
| Units sem composição (faltante) | 0 |
| Nº de ações em 31/12/t−1 pela DFP t−1 | 919 |
| Nº de ações pelo FRE t−1 (linhas aprovadas até 31/12/t−1; t = 2020 e DFP zerada) | 177 |
| Nº de ações do painel em t−1 (escala não confirmada) | 1 |
| Nº de ações do painel em t (escala não confirmada ou sem número, sem painel em t−1) | 8 |
| Escala confirmada pelo nº do painel em t−1 | 548 |
| Nº de ações em milhares, multiplicado por 1.000 | 320 |
| Escala confirmada por outra referência (FRE t−2, LPA ou painel em t) | 228 |
| Saldo do VLMO suspeito de dupla contagem (triagem exploratória) | 31 |
|   dos quais sem controlador | 10 |
| REM_ACOES fora de 0 a 1 (faltante) | 2 |
| Parcela variável da remuneração fora de 0 a 1 (faltante) | 2 |
| DFP t−1 do outro tipo (o do painel não existia em t−1) | 10 |
| DFP t−1 da predecessora (casca na reorganização) | 1 |
| GA_REC = 0 (conta 3.04.02 zerada) | 8 |
| Conselho pelo FRE de t (estreia na bolsa em t) | 4 |
| CEO não identificado pelo código do cargo (CEO_CA faltante) | 97 |

