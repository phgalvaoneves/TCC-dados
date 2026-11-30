# Resultados
Gerado por `src/analise.py` a partir da base congelada. Especificação fixada em `plano/PLANO_PRE_ANALISE.md` antes de qualquer regressão.
## Tabela 1. Da base à amostra de regressão
(O funil completo, do pregão ao FRE, está em `dados/processed/universo_funil.csv`.)
|  | 2020 | 2021 | 2022 | 2023 | 2024 | Total |
|---|---|---|---|---|---|---|
| (−) PL ≤ 0 ou ativo < R$ 10 mi | 36 | 35 | 31 | 25 | 31 | 158 |
| Especificação principal | 185 | 226 | 242 | 237 | 228 | 1118 |
| (−) variável do modelo faltante | 6 | 5 | 1 | 0 | 1 | 13 |
| Amostra de regressão | 179 | 221 | 241 | 237 | 227 | 1105 |

## Tabela 2. Estatísticas descritivas (amostra de regressão; Q, ROA, dívida e crescimento winsorizados a 1%/99%)
| variavel | grupo | n | media | dp | p5 | mediana | p95 |
|---|---|---|---|---|---|---|---|
| Q de Tobin | Todas | 1105 | 0.984 | 0.619 | 0.338 | 0.840 | 2.186 |
| ROA | Todas | 1105 | 0.079 | 0.096 | -0.087 | 0.079 | 0.236 |
| VOT | Todas | 1105 | 0.541 | 0.246 | 0.104 | 0.536 | 0.981 |
| CFR direto | Todas | 1105 | 0.486 | 0.223 | 0.115 | 0.501 | 0.878 |
| Wedge direto | Todas | 1105 | 0.056 | 0.132 | 0.000 | 0.000 | 0.373 |
| Wedge pela cadeia | Todas | 1105 | 0.103 | 0.184 | 0.000 | 0.000 | 0.501 |
| IGOV | Todas | 1105 | 0.767 | 0.166 | 0.408 | 0.804 | 0.969 |
| ln(ativo) t−1 | Todas | 1105 | 22.359 | 1.710 | 19.577 | 22.262 | 25.086 |
| Dívida/ativo t−1 | Todas | 1105 | 0.278 | 0.177 | 0.005 | 0.266 | 0.578 |
| Cresc. receita t−1 | Todas | 1105 | 0.158 | 0.297 | -0.253 | 0.128 | 0.659 |
| Q de Tobin | Controle privado | 824 | 1.015 | 0.650 | 0.344 | 0.860 | 2.401 |
| ROA | Controle privado | 824 | 0.084 | 0.095 | -0.079 | 0.085 | 0.237 |
| VOT | Controle privado | 824 | 0.620 | 0.196 | 0.323 | 0.600 | 0.988 |
| CFR direto | Controle privado | 824 | 0.562 | 0.185 | 0.269 | 0.548 | 0.962 |
| Wedge direto | Controle privado | 824 | 0.059 | 0.135 | 0.000 | 0.000 | 0.374 |
| Wedge pela cadeia | Controle privado | 824 | 0.120 | 0.194 | 0.000 | 0.000 | 0.509 |
| IGOV | Controle privado | 824 | 0.749 | 0.173 | 0.388 | 0.789 | 0.965 |
| ln(ativo) t−1 | Controle privado | 824 | 22.264 | 1.661 | 19.526 | 22.217 | 25.025 |
| Dívida/ativo t−1 | Controle privado | 824 | 0.284 | 0.179 | 0.006 | 0.271 | 0.595 |
| Cresc. receita t−1 | Controle privado | 824 | 0.164 | 0.291 | -0.222 | 0.131 | 0.645 |
| Q de Tobin | Estatal | 59 | 0.858 | 0.315 | 0.417 | 0.842 | 1.274 |
| ROA | Estatal | 59 | 0.110 | 0.085 | -0.016 | 0.100 | 0.257 |
| VOT | Estatal | 59 | 0.675 | 0.185 | 0.500 | 0.601 | 1.000 |
| CFR direto | Estatal | 59 | 0.450 | 0.232 | 0.170 | 0.367 | 0.954 |
| Wedge direto | Estatal | 59 | 0.224 | 0.183 | 0.000 | 0.231 | 0.601 |
| Wedge pela cadeia | Estatal | 59 | 0.256 | 0.203 | 0.000 | 0.339 | 0.601 |
| IGOV | Estatal | 59 | 0.801 | 0.126 | 0.567 | 0.818 | 0.968 |
| ln(ativo) t−1 | Estatal | 59 | 23.649 | 1.777 | 21.137 | 23.370 | 27.604 |
| Dívida/ativo t−1 | Estatal | 59 | 0.236 | 0.142 | 0.000 | 0.277 | 0.471 |
| Cresc. receita t−1 | Estatal | 59 | 0.097 | 0.223 | -0.182 | 0.091 | 0.364 |
| Q de Tobin | Sem controlador | 222 | 0.903 | 0.546 | 0.289 | 0.765 | 1.967 |
| ROA | Sem controlador | 222 | 0.052 | 0.098 | -0.119 | 0.057 | 0.210 |
| VOT | Sem controlador | 222 | 0.213 | 0.113 | 0.069 | 0.202 | 0.421 |
| CFR direto | Sem controlador | 222 | 0.216 | 0.110 | 0.078 | 0.203 | 0.421 |
| Wedge direto | Sem controlador | 222 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| Wedge pela cadeia | Sem controlador | 222 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| IGOV | Sem controlador | 222 | 0.825 | 0.133 | 0.620 | 0.846 | 0.979 |
| ln(ativo) t−1 | Sem controlador | 222 | 22.369 | 1.742 | 19.743 | 22.275 | 24.843 |
| Dívida/ativo t−1 | Sem controlador | 222 | 0.266 | 0.174 | 0.000 | 0.251 | 0.556 |
| Cresc. receita t−1 | Sem controlador | 222 | 0.156 | 0.333 | -0.270 | 0.130 | 0.744 |

Composição da amostra por tipo de controlador:
| tipo | empresas_ano | empresas |
|---|---|---|
| Controle privado | 824 | 212 |
| Estatal | 59 | 13 |
| Sem controlador | 222 | 64 |

## Tabela 3. Correlações de Spearman
|  | Q | ROA | VOT | CFR | WEDGE | IGOV | TAM | ALAV | CRESC |
|---|---|---|---|---|---|---|---|---|---|
| Q | 1.00 | 0.40 | 0.12 | 0.13 | 0.00 | -0.01 | 0.07 | 0.07 | 0.10 |
| ROA | 0.40 | 1.00 | 0.27 | 0.17 | 0.21 | -0.04 | 0.09 | 0.10 | 0.12 |
| VOT | 0.12 | 0.27 | 1.00 | 0.83 | 0.48 | -0.27 | -0.08 | -0.08 | -0.07 |
| CFR | 0.13 | 0.17 | 0.83 | 1.00 | -0.00 | -0.21 | -0.10 | -0.04 | -0.03 |
| WEDGE | 0.00 | 0.21 | 0.48 | -0.00 | 1.00 | -0.20 | -0.02 | -0.06 | -0.09 |
| IGOV | -0.01 | -0.04 | -0.27 | -0.21 | -0.20 | 1.00 | 0.46 | 0.17 | 0.02 |
| TAM | 0.07 | 0.09 | -0.08 | -0.10 | -0.02 | 0.46 | 1.00 | 0.38 | -0.03 |
| ALAV | 0.07 | 0.10 | -0.08 | -0.04 | -0.06 | 0.17 | 0.38 | 1.00 | 0.02 |
| CRESC | 0.10 | 0.12 | -0.07 | -0.03 | -0.09 | 0.02 | -0.03 | 0.02 | 1.00 |

## Tabela 4. Variação entre empresas (between) e dentro da empresa (within)
| variavel | dp_total | dp_between | dp_within | share_within |
|---|---|---|---|---|
| Q | 0.619 | 0.536 | 0.309 | 0.249 |
| VOT | 0.246 | 0.238 | 0.060 | 0.060 |
| WEDGE | 0.132 | 0.131 | 0.019 | 0.021 |
| IGOV | 0.166 | 0.155 | 0.059 | 0.125 |
| CFR | 0.223 | 0.216 | 0.056 | 0.062 |

## Tabelas 5 e 6. Q de Tobin: Modelos 1 (H1, H2) e 2 (H4)
MQO empilhado, efeitos fixos de setor e ano, erro-padrão agrupado por empresa entre parênteses. *** p<0,01; ** p<0,05; * p<0,10. VOT, WEDGE e IGOV em fração (0 a 1).
|  | Modelo 1 | Modelo 2 |
|---|---|---|
| VOT | -0.920 | -0.827 |
| VOT (ep) | (0.768) | (0.753) |
| VOT2 | 0.928 | 0.862 |
| VOT2 (ep) | (0.641) | (0.622) |
| WEDGE | -0.109 | -0.218 |
| WEDGE (ep) | (0.309) | (0.284) |
| IGOVc |  | 0.713** |
| IGOVc (ep) |  | (0.309) |
| WxI |  | -1.219 |
| WxI (ep) |  | (1.476) |
| TAM | -0.005 | -0.023 |
| TAM (ep) | (0.029) | (0.026) |
| ALAV | -0.512** | -0.508** |
| ALAV (ep) | (0.254) | (0.250) |
| CRESC | 0.181*** | 0.194*** |
| CRESC (ep) | (0.057) | (0.058) |
| SEMCTRL | -0.105 | -0.116 |
| SEMCTRL (ep) | (0.126) | (0.127) |
| ESTATAL | -0.449*** | -0.452*** |
| ESTATAL (ep) | (0.135) | (0.131) |
| ESTATAL_IND | -0.026 | 0.067 |
| ESTATAL_IND (ep) | (0.203) | (0.198) |
| PIRAMIDE | -0.019 | -0.032 |
| PIRAMIDE (ep) | (0.068) | (0.068) |
| NM | -0.067 | -0.184* |
| NM (ep) | (0.104) | (0.098) |
| N2 | 0.167 | 0.112 |
| N2 (ep) | (0.239) | (0.212) |
| N1 | -0.097 | -0.139 |
| N1 (ep) | (0.137) | (0.133) |
| Intercept | 1.925** | 2.432*** |
| Intercept (ep) | (0.788) | (0.726) |
| N | 1105 | 1105 |
| Empresas | 271 | 271 |
| R² ajustado | 0.212 | 0.223 |
| EF setor e ano | sim | sim |

P5 e P95 de VOT: 0.104 e 0.981.

Teste de Lind e Mehlum e vértice (intervalo de Fieller, 95%):
|  | inclinacao_p5 | t_p5 | inclinacao_p95 | t_p95 | p_lm | vertice | fieller_lo | fieller_hi |
|---|---|---|---|---|---|---|---|---|
| Modelo 1 | -0.728 | -1.135 | 0.901 | 1.597 | 0.944 | 0.496 |  |  |
| Modelo 2 | -0.648 | -1.028 | 0.864 | 1.594 | 0.944 | 0.480 |  |  |

## Tabela 7. IGOV: Modelo 3 (H3), logit fracionário
N = 1105, 271 empresas. Efeitos marginais médios (dy/dx), erro-padrão agrupado por empresa:
|  | dy/dx | Std. Err. | z | Pr(>|z|) |
|---|---|---|---|---|
| WEDGE | 0.092 | 0.069 | 1.326 | 0.185 |
| VOT | -0.034 | 0.040 | -0.846 | 0.397 |
| TAM | 0.030 | 0.005 | 6.150 | 0.000 |
| ALAV | -0.008 | 0.038 | -0.212 | 0.832 |
| CRESC | -0.010 | 0.010 | -1.013 | 0.311 |
| SEMCTRL | 0.035 | 0.020 | 1.740 | 0.082 |
| ESTATAL | 0.026 | 0.031 | 0.838 | 0.402 |
| ESTATAL_IND | -0.245 | 0.059 | -4.135 | 0.000 |
| PIRAMIDE | 0.018 | 0.016 | 1.081 | 0.280 |
| NM | 0.158 | 0.026 | 6.025 | 0.000 |
| N2 | 0.083 | 0.031 | 2.657 | 0.008 |
| N1 | 0.055 | 0.023 | 2.392 | 0.017 |

Coeficientes (escala logit):
|  | coef | ep | p |
|---|---|---|---|
| Intercept | -3.681 | 0.719 | 0.000 |
| WEDGE | 0.567 | 0.427 | 0.184 |
| VOT | -0.211 | 0.249 | 0.397 |
| TAM | 0.183 | 0.030 | 0.000 |
| ALAV | -0.050 | 0.235 | 0.832 |
| CRESC | -0.064 | 0.063 | 0.311 |
| SEMCTRL | 0.219 | 0.131 | 0.093 |
| ESTATAL | 0.165 | 0.204 | 0.419 |
| ESTATAL_IND | -1.222 | 0.265 | 0.000 |
| PIRAMIDE | 0.111 | 0.104 | 0.287 |
| NM | 0.883 | 0.137 | 0.000 |
| N2 | 0.583 | 0.255 | 0.022 |
| N1 | 0.368 | 0.167 | 0.027 |

## Decisão sobre as hipóteses (critérios do plano de pré-análise)
| Hipótese | Enunciado | Estimativa | Decisão pelo plano |
|---|---|---|---|
| H1 | U invertido em VOT (Modelo 1) | b1 = -0.920 (p = 0.231); b2 = 0.928 (p = 0.148); vértice = 0.496; Lind–Mehlum p = 0.944 | não confirmada |
| H2 | wedge → menor Q (Modelo 1) | b3 = -0.109 (p = 0.726; IC 95% -0.715 a 0.498) | não confirmada |
| H3 | wedge → pior governança (Modelo 3) | EMM do wedge = 0.092 (p = 0.185; IC 95% -0.044 a 0.228) | não confirmada |
| H4 | governança → maior Q e menor dano do wedge (Modelo 2) | b4 = 0.713 (p = 0.021); b5 = -1.219 (p = 0.409) | confirmada só a parte governança → valor |

## Tabela 8. Robustez
Coeficientes dos Modelos 1 (b1, b2, b3) e 2 (b4, b5) e efeito marginal médio do wedge no Modelo 3, em cada variação prevista no plano. Mesmos controles e efeitos fixos; em (d), efeitos fixos de firma e de ano no lugar de setor e ano.
| variacao | N | empresas | b1_VOT | b2_VOT2 | p_b2 | vertice | p_lind_mehlum | b3_WEDGE | p_b3 | b4_IGOV | p_b4 | b5_WxI | p_b5 | ame_WEDGE_igov | p_ame |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| principal | 1105 | 271 | -0.920 | 0.928 | 0.148 | 0.496 | 0.944 | -0.109 | 0.726 | 0.713 | 0.021 | -1.219 | 0.409 | 0.092 | 0.185 |
| a) ROA | 1105 | 271 | 0.159 | -0.056 | 0.467 | 1.422 | 0.736 | -0.046 | 0.363 | 0.041 | 0.261 | -0.198 | 0.300 |  |  |
| b) sem estatais | 1046 | 261 | -0.947 | 0.980 | 0.139 | 0.483 | 0.950 | -0.269 | 0.408 | 0.709 | 0.022 | -1.509 | 0.332 | 0.063 | 0.413 |
| c) só com controlador | 883 | 224 | -2.500 | 2.095 | 0.026 | 0.597 | 0.986 | -0.197 | 0.564 | 0.956 | 0.008 | -1.850 | 0.213 | 0.123 | 0.093 |
| d) EF de firma | 1105 | 271 | 0.239 | 0.411 | 0.581 | -0.290 |  | 0.317 | 0.597 |  |  |  |  |  |  |
| e) sem mudança de controle | 1039 | 266 | -0.710 | 0.792 | 0.263 | 0.448 | 0.920 | -0.126 | 0.698 | 0.799 | 0.011 | -1.491 | 0.317 | 0.092 | 0.197 |
| f) sem teto de voto | 1090 | 268 | -1.078 | 1.042 | 0.099 | 0.517 | 0.957 | -0.119 | 0.712 | 0.742 | 0.018 | -1.389 | 0.359 | 0.095 | 0.186 |
| g) sem preço imputado | 1060 | 261 | -0.440 | 0.380 | 0.504 | 0.578 | 0.741 | -0.364 | 0.246 | 0.590 | 0.047 | -1.259 | 0.377 | 0.048 | 0.562 |
| h) wedge pela cadeia | 1105 | 271 | -0.865 | 0.844 | 0.198 | 0.512 | 0.907 | 0.152 | 0.599 | 0.554 | 0.090 | 0.421 | 0.690 | 0.136 | 0.013 |
| i) VM/ativo | 1105 | 271 | -0.690 | 0.878 | 0.182 | 0.393 | 0.964 | -0.312 | 0.312 | 0.606 | 0.057 | -0.929 | 0.497 |  |  |
| j) sem winsorização | 1105 | 271 | -0.775 | 0.839 | 0.288 | 0.462 | 0.908 | -0.134 | 0.684 | 0.888 | 0.042 | -1.450 | 0.376 | 0.092 | 0.180 |

## Figuras
![VOT × Q](fig1_vot_q.png)

![Wedge](fig2_wedge.png)

![IGOV por segmento](fig3_igov_segmento.png)
