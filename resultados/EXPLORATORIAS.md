# Análises exploratórias

**Atenção:** feitas depois de ver os resultados do plano de pré-análise. Não decidem hipótese nenhuma; servem para descrever o padrão que apareceu e sugerir pesquisa futura.

## 1. Teste de U convexo em VOT (Lind e Mehlum, invertendo o sentido)

O coeficiente de VOT² saiu positivo no Modelo 1, ao contrário do U invertido de H1. O teste abaixo pergunta se a curva é um U **convexo**: inclinação negativa no P5 e positiva no P95 de VOT, ambas a 5% (unicaudal).

|  | b1 | b2 | p_b2 | vertice | inclinacao_p5 | t_p5 | inclinacao_p95 | t_p95 | p_u_convexo | P5 | P95 | N |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| amostra toda | -0.920 | 0.928 | 0.148 | 0.496 | -0.728 | -1.135 | 0.901 | 1.597 | 0.129 | 0.104 | 0.981 | 1105.000 |
| só com controlador | -2.500 | 2.095 | 0.026 | 0.597 | -1.135 | -1.878 | 1.640 | 2.228 | 0.031 | 0.326 | 0.988 | 883.000 |

## 2. Magnitude econômica (Modelo 2)

Desvio-padrão do IGOV: 0.166. Mediana do Q: 0.840.

|  | efeito no Q | IC 95% inferior | IC 95% superior | em % da mediana do Q |
|---|---|---|---|---|
| IGOV: +1 desvio-padrão | 0.118 | 0.018 | 0.219 | 14.070 |
| ESTATAL = 1 | -0.452 | -0.709 | -0.196 | -53.830 |

## 3. Outros números citados no texto do TCC

Reexpressam coeficientes dos Modelos 1 e 2 do plano; não são testes novos.

| número | coeficiente | p | IC 95% inferior | IC 95% superior |
|---|---|---|---|---|
| VOT² (Modelo 1) | 0.928 | 0.148 | -0.328 | 2.184 |
| WEDGE × IGOVc (Modelo 2) | -1.219 | 0.409 | -4.111 | 1.673 |
| ESTATAL (Modelo 1) | -0.449 | 0.001 | -0.714 | -0.184 |
| ESTATAL (Modelo 1), em % da mediana do Q | -53.468 |  | -85.001 | -21.934 |
| WEDGE no wedge médio das 219 empresas-ano com wedge > 1 p.p. (0.281; 56 empresas), Modelo 1 | -0.031 | 0.726 | -0.201 | 0.140 |
| Novo Mercado (Modelo 1) | -0.067 | 0.522 | -0.271 | 0.138 |
| Novo Mercado (Modelo 2) | -0.184 | 0.060 | -0.376 | 0.008 |
| ESTATAL no ROA, robustez (a), Modelo 1 | -0.029 | 0.183 | -0.072 | 0.014 |
| ESTATAL no ROA, robustez (a), Modelo 2 | -0.027 | 0.222 | -0.070 | 0.016 |
| IGOVc no ROA, robustez (a), Modelo 2 | 0.041 | 0.261 | -0.030 | 0.112 |

ESTATAL nas variações de robustez (Modelos 1 e 2; em (d), efeitos fixos de firma e de ano):

| variacao | M1 | p_M1 | M2 | p_M2 |
|---|---|---|---|---|
| principal | -0.449 | 0.001 | -0.452 | 0.001 |
| a) ROA | -0.029 | 0.183 | -0.027 | 0.222 |
| c) só com controlador | -0.412 | 0.004 | -0.402 | 0.004 |
| d) EF de firma | -0.599 | 0.004 |  |  |
| e) sem mudança de controle | -0.480 | 0.001 | -0.481 | 0.000 |
| f) sem teto de voto | -0.466 | 0.002 | -0.465 | 0.002 |
| g) sem preço imputado | -0.475 | 0.000 | -0.473 | 0.000 |
| h) wedge pela cadeia | -0.467 | 0.000 | -0.493 | 0.000 |
| i) VM/ativo | -0.407 | 0.001 | -0.411 | 0.001 |
| j) sem winsorização | -0.463 | 0.001 | -0.468 | 0.001 |

ROA médio por grupo (amostra de regressão):

|  | mean | size |
|---|---|---|
| Estatal (ESTATAL ou ESTATAL_IND) | 0.110 | 59.000 |
| privado | 0.084 | 824.000 |
| sem controlador | 0.052 | 222.000 |
| só ESTATAL = 1 | 0.099 | 52.000 |

Composição do trecho inferior da curva de VOT:

|  | empresas-ano | % sem controlador |
|---|---|---|
| VOT < 0,50 | 418 | 52.871 |
| VOT < 0,30 | 201 | 85.075 |

