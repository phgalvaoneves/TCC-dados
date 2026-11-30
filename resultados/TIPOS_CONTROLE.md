# Valor e governança por tipo de controlador (H5 a H7)

Plano: `plano/PLANO_PRE_ANALISE.md`, seção 8 (registrado em 01/10/2026). Mesma amostra de regressão de `src/analise.py`: N = 1105, 271 empresas. Referência: controle privado.

## Decisão sobre as hipóteses
| Hipótese | Enunciado | Estimativa | Decisão pelo plano |
|---|---|---|---|
| H5a | Sem controlador → menor Q | g1 = -0.044 (p = 0.568; IC -0.195 a 0.107) | Não confirmada |
| H5b | Estatal → menor Q | g2 = -0.481 (p = 0.001; IC -0.755 a -0.207) | Confirmada |
| H6a | Sem controlador → maior IGOV | EMM = +0.040 (p = 0.012; IC 0.009 a 0.071) | Confirmada |
| H6b | Estatal → maior IGOV | EMM = +0.029 (p = 0.362; IC -0.033 a 0.092) | Não confirmada |
| H7a | IGOV × Q mais forte sem controlador | d2 = -0.757 (p = 0.150; IC -1.786 a 0.272) | Não confirmada (sinal oposto) |
| H7b | IGOV × Q mais forte nas estatais | d3 = +0.889 (p = 0.283; IC -0.733 a 2.511) | Não confirmada |

## Descritivas por grupo
| grupo | empresas-ano | empresas | Q média | Q mediana | ROA média | IGOV média | IGOV mediana | ln(ativo) média | % Novo Mercado | % N1 ou N2 | VOT média |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Todas | 1105 | 271 | 0.984 | 0.840 | 0.079 | 0.767 | 0.804 | 22.359 | 69.412 | 12.398 | 0.541 |
| Controle privado | 824 | 212 | 1.015 | 0.860 | 0.084 | 0.749 | 0.789 | 22.264 | 66.626 | 11.772 | 0.620 |
| Sem controlador | 222 | 64 | 0.903 | 0.765 | 0.052 | 0.825 | 0.846 | 22.369 | 93.694 | 2.703 | 0.213 |
| Estatal | 52 | 11 | 0.831 | 0.816 | 0.099 | 0.827 | 0.835 | 23.744 | 19.231 | 51.923 | 0.680 |
| Estatal indireta | 7 | 2 | 1.055 | 1.137 | 0.193 | 0.609 | 0.598 | 22.939 | 0.000 | 100.000 | 0.634 |

## Modelos 4a e 4b (Q; MQO, EF de setor e ano, erro agrupado por empresa)
|  | Modelo 4a (H5) | Modelo 4b (H7) |
|---|---|---|
| SEMCTRL | -0.044 | -0.022 |
| SEMCTRL (ep) | (0.077) | (0.082) |
| ESTATAL | -0.481*** | -0.547*** |
| ESTATAL (ep) | (0.140) | (0.116) |
| ESTATAL_IND | -0.080 | 0.094 |
| ESTATAL_IND (ep) | (0.216) | (0.211) |
| IGOVc |  | 0.707** |
| IGOVc (ep) |  | (0.310) |
| SxI |  | -0.757 |
| SxI (ep) |  | (0.525) |
| ExI |  | 0.889 |
| ExI (ep) |  | (0.827) |
| TAM | -0.001 | -0.018 |
| TAM (ep) | (0.027) | (0.026) |
| ALAV | -0.539** | -0.531** |
| ALAV (ep) | (0.247) | (0.241) |
| CRESC | 0.180*** | 0.189*** |
| CRESC (ep) | (0.054) | (0.056) |
| NM | -0.148 | -0.271*** |
| NM (ep) | (0.095) | (0.090) |
| N2 | 0.064 | -0.069 |
| N2 (ep) | (0.207) | (0.197) |
| N1 | -0.151 | -0.241** |
| N1 (ep) | (0.116) | (0.121) |
| N | 1105 | 1105 |
| Empresas | 271 | 271 |
| R² ajustado | 0.208 | 0.224 |

Intervalos de 95%, Modelo 4a:
- SEMCTRL: -0.044 (IC 95% -0.195 a 0.107; p = 0.568)
- ESTATAL: -0.481 (IC 95% -0.755 a -0.207; p = 0.001)
- ESTATAL_IND: -0.080 (IC 95% -0.504 a 0.343; p = 0.710)

Modelo 4b:
- SEMCTRL: -0.022 (IC 95% -0.182 a 0.138; p = 0.783)
- ESTATAL: -0.547 (IC 95% -0.775 a -0.318; p = 0.000)
- ESTATAL_IND: 0.094 (IC 95% -0.320 a 0.507; p = 0.657)
- IGOVc: 0.707 (IC 95% 0.099 a 1.315; p = 0.023)
- SxI: -0.757 (IC 95% -1.786 a 0.272; p = 0.150)
- ExI: 0.889 (IC 95% -0.733 a 2.511; p = 0.283)

Inclinação do IGOVc em cada grupo (Modelo 4b):

| grupo | inclinacao | ep | p | ic_inf | ic_sup |
|---|---|---|---|---|---|
| Controle privado | 0.707 | 0.310 | 0.023 | 0.099 | 1.315 |
| Sem controlador | -0.050 | 0.473 | 0.917 | -0.977 | 0.877 |
| Estatal | 1.596 | 0.751 | 0.034 | 0.125 | 3.068 |

## Modelo 5 (IGOV; logit fracionário; efeitos marginais médios, dummies em mudança discreta)
N = 1105, 271 empresas.

|  | dy/dx | Std. Err. | Pr(>|z|) | Conf. Int. Low | Cont. Int. Hi. |
|---|---|---|---|---|---|
| SEMCTRL | 0.040 | 0.016 | 0.012 | 0.009 | 0.071 |
| ESTATAL | 0.029 | 0.032 | 0.362 | -0.033 | 0.092 |
| ESTATAL_IND | -0.229 | 0.055 | 0.000 | -0.337 | -0.121 |
| TAM | 0.030 | 0.005 | 0.000 | 0.020 | 0.039 |
| ALAV | -0.006 | 0.039 | 0.879 | -0.083 | 0.071 |
| CRESC | -0.009 | 0.010 | 0.378 | -0.028 | 0.011 |
| NM | 0.153 | 0.026 | 0.000 | 0.103 | 0.203 |
| N2 | 0.093 | 0.029 | 0.001 | 0.037 | 0.149 |
| N1 | 0.067 | 0.022 | 0.002 | 0.024 | 0.111 |

## IGOV por capítulo do Código, por grupo (descritiva)
Diferença em relação ao controle privado por MQO com EF de ano e erro agrupado por empresa. Conferência: maior diferença entre o IGOV recalculado e o da base = 1.11e-16.

| capítulo | média: Controle privado | média: Sem controlador | média: Estatal | média: Estatal indireta | dif. sem controlador | p sem controlador | dif. estatal | p estatal | dif. estatal indireta | p estatal indireta | empresas-ano |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Acionistas | 0.757 | 0.819 | 0.774 | 0.471 | 0.062 | 0.004 | 0.020 | 0.728 | -0.288 | 0.000 | 1105 |
| 2 Conselho de administração | 0.701 | 0.815 | 0.795 | 0.470 | 0.113 | 0.000 | 0.101 | 0.007 | -0.235 | 0.000 | 1105 |
| 3 Diretoria | 0.786 | 0.885 | 0.859 | 0.545 | 0.099 | 0.000 | 0.080 | 0.052 | -0.246 | 0.000 | 1105 |
| 4 Fiscalização e controle | 0.749 | 0.827 | 0.913 | 0.749 | 0.078 | 0.001 | 0.173 | 0.000 | -0.006 | 0.830 | 1105 |
| 5 Ética e conflito de interesses | 0.768 | 0.798 | 0.792 | 0.747 | 0.030 | 0.235 | 0.030 | 0.510 | -0.025 | 0.326 | 1105 |
| IGOV total | 0.749 | 0.825 | 0.827 | 0.609 | 0.076 | 0.000 | 0.085 | 0.011 | -0.144 | 0.000 | 1105 |

## Robustez R1 a R8
| variacao | N | empresas | sem_controlador | estatais | g1_SEMCTRL | p_g1 | g2_ESTATAL | p_g2 | d2_SxI | p_d2 | d3_ExI | p_d3 | EMM_SEMCTRL | p_EMM_S | EMM_ESTATAL | p_EMM_E |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Principal | 1105 | 271 | 222 | 52 | -0.044 | 0.568 | -0.481 | 0.001 | -0.757 | 0.150 | 0.889 | 0.283 | 0.040 | 0.012 | 0.029 | 0.362 |
| R1 ROA | 1105 | 271 | 222 | 52 | -0.024 | 0.040 | -0.036 | 0.090 | 0.069 | 0.260 | -0.200 | 0.212 |  |  |  |  |
| R2 VM/ativo | 1105 | 271 | 222 | 52 | -0.061 | 0.424 | -0.463 | 0.000 | -0.364 | 0.486 | -0.018 | 0.981 |  |  |  |  |
| R3 Sem controlador estrito | 981 | 250 | 98 | 52 | -0.115 | 0.329 | -0.490 | 0.001 | 0.912 | 0.215 | 0.908 | 0.289 | 0.040 | 0.063 | 0.027 | 0.422 |
| R4 Sem teto de voto | 1090 | 268 | 214 | 45 | -0.028 | 0.713 | -0.494 | 0.002 | -0.681 | 0.196 | 0.999 | 0.291 | 0.037 | 0.024 | 0.024 | 0.489 |
| R5 Sem mudança de controle | 1039 | 266 | 212 | 48 | -0.062 | 0.446 | -0.522 | 0.000 | -0.756 | 0.164 | 0.744 | 0.402 | 0.041 | 0.013 | 0.025 | 0.441 |
| R6 Estatais diretas e indiretas | 1105 | 271 | 222 | 59 | -0.043 | 0.578 | -0.432 | 0.002 | -0.752 | 0.153 | -0.247 | 0.797 | 0.039 | 0.013 | -0.002 | 0.960 |
| R7 Sem winsorização | 1105 | 271 | 222 | 52 | -0.085 | 0.350 | -0.499 | 0.001 | -0.883 | 0.140 | 0.859 | 0.327 |  |  |  |  |
| R8 Sem dummies de segmento | 1105 | 271 | 222 | 52 | -0.072 | 0.329 | -0.422 | 0.001 | -0.614 | 0.263 | 1.246 | 0.081 | 0.061 | 0.000 | 0.019 | 0.537 |

Notas: em R2, o valor de mercado ÷ ativo é winsorizado no 1º e no 99º percentil, como na robustez (i) dos Modelos 1 e 2 (a lista de winsorização da seção 1 do plano não o menciona). Em R5, as 5 empresas-ano sem o indicador de mudança de controle (quatro estreias na bolsa em t, com propriedade do FRE de t, e a PRIO 2023) contam como sem mudança. Em R3, ficam só as empresas-ano sem controlador cujo maior bloco tem menos de 20% das ON, sem teto de voto.

## R9: pareamento por ano, setor e ln(ativo) t−1
| grupo | tratadas | pareadas | sem_par | empresas | dQ | ep_dQ | p_dQ | dIGOV | ep_dIGOV | p_dIGOV |
|---|---|---|---|---|---|---|---|---|---|---|
| Sem controlador | 222 | 193 | 29 | 60 | -0.070 | 0.105 | 0.503 | 0.048 | 0.019 | 0.012 |
| Estatal | 52 | 38 | 14 | 9 | -0.446 | 0.202 | 0.028 | 0.033 | 0.029 | 0.264 |

## Inferência com poucas empresas tratadas (wild cluster bootstrap por empresa, pesos de Webb, B = 9.999)
As estimativas das estatais dependem de 11 empresas (9 no pareamento). O erro agrupado com referência normal tende a rejeitar demais com poucos grupos tratados (Cameron, Gelbach & Miller, 2008); o bootstrap restrito (WCR) tende a ser conservador e o não restrito (WCU) a rejeitar demais (MacKinnon & Webb, 2018). A regra de decisão do plano continua sendo o erro agrupado; esta tabela informa a precisão.

| estimativa | coef | ep | p_normal | p_wcr | p_wcu | empresas_do_grupo | empresas |
|---|---|---|---|---|---|---|---|
| H5a: SEMCTRL (4a) | -0.044 | 0.077 | 0.568 | 0.583 | 0.581 | 64 | 271 |
| H5b: ESTATAL (4a) | -0.481 | 0.140 | 0.001 | 0.002 | 0.003 | 11 | 271 |
| H7a: SEMCTRL × IGOVc (4b) | -0.757 | 0.525 | 0.150 | 0.282 | 0.224 | 64 | 271 |
| H7b: ESTATAL × IGOVc (4b) | 0.889 | 0.827 | 0.283 | 0.449 | 0.343 | 11 | 271 |
| Inclinação do IGOVc nas estatais (4b) | 1.596 | 0.751 | 0.034 | 0.225 | 0.056 | 11 | 271 |

Pareamento (R9):

|  | media | ep | p_wcr | grupos | metodo |
|---|---|---|---|---|---|
| ('SEMCTRL', 'dQ') | -0.070 | 0.105 | 0.522 | 60 | Webb, B = 9999 |
| ('SEMCTRL', 'dIGOV') | 0.048 | 0.019 | 0.013 | 60 | Webb, B = 9999 |
| ('ESTATAL', 'dQ') | -0.446 | 0.202 | 0.078 | 9 | enumeração Rademacher |
| ('ESTATAL', 'dIGOV') | 0.033 | 0.029 | 0.309 | 9 | enumeração Rademacher |

H5b tirando uma estatal por vez (Modelo 4a):

| sem | g2_ESTATAL | p |
|---|---|---|
| EMAE - EMPRESA METROP.AGUAS ENERGIA S.A. | -0.561 | 0.000 |
| CIA ENERGETICA DE MINAS GERAIS - CEMIG | -0.524 | 0.001 |
| PETROLEO BRASILEIRO S.A. PETROBRAS | -0.508 | 0.000 |
| CENTRAIS ELET BRAS S.A. - ELETROBRAS | -0.490 | 0.001 |
| CIA SANEAMENTO BASICO EST SAO PAULO | -0.490 | 0.001 |
| CIA PARANAENSE DE ENERGIA - COPEL | -0.485 | 0.001 |
| TELEC BRASILEIRAS S.A. TELEBRAS | -0.483 | 0.002 |
| CENTRAIS ELET DE SANTA CATARINA S.A. | -0.466 | 0.001 |
| CIA SANEAMENTO DE MINAS GERAIS-COPASA MG | -0.459 | 0.001 |
| CIA SANEAMENTO DO PARANA - SANEPAR | -0.458 | 0.001 |
| CIA ENERGETICA DE BRASILIA | -0.419 | 0.002 |

Pares das estatais no pareamento (R9): `tab14c_pares_estatais.csv`. Pareamento das estatais sem os 10 pares com a Comgás: 28 empresas-ano de 7 empresas, diferença média de Q = -0.155 (ep 0.126; p = 0.220).

ESTATAL_IND = 1 em só duas empresas (Taesa e Renova): o erro agrupado não é confiável e o p dessa variável não deve ser interpretado.

![Q e IGOV por grupo](fig4_tipos.png)
