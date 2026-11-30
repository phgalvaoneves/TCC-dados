# Plano de pré-análise

**Data:** 30/09/2026, registrado no git **antes** de qualquer regressão. Nenhum modelo foi estimado até este commit.
**Base:** `dados/processed/painel_2020_2024.csv`, gerada por `src/rodar_painel.py` a partir dos arquivos listados em `dados/manifesto_raw.csv` (SHA-256), depois da revisão manual da fila.
**Regras de extração:** `plano/DECISOES_REGRAS.md`.
**Numeração:** em 01/10/2026, H3 e H4 trocaram de número em todo o projeto, para deixar juntas as duas hipóteses sobre excesso de votos. O conteúdo e os critérios são os do registro original, de 30/09/2026, em que a atual H3 era a H4 e vice-versa.

Este documento fixa **o que vamos testar, como, e o que conta como confirmar ou refutar cada hipótese**. Qualquer desvio depois de ver resultados tem de ser declarado no TCC como análise exploratória.

---

## 1. Amostra

- **Unidade:** empresa-ano, t = 2020 a 2024.
- **Base:** companhias abertas brasileiras não financeiras, com ações negociadas em ≥ 50% dos pregões do ano, exercício em dezembro, DFP de t e FRE de t−1 (funil em `plano/BASE_COMPLETA.md`).
- **Especificação principal:** exclui PL ≤ 0 e ativo < R$ 10 milhões.
- **Winsorização:** Q, ROA, alavancagem e crescimento no 1º e no 99º percentil da amostra empilhada. VOT, CFR, WEDGE e IGOV não são winsorizados, porque têm limites naturais.

## 2. Variáveis

| Variável | Definição | Escala nos modelos |
|---|---|---|
| Q | (valor de mercado + passivo circulante + passivo não circulante − (ativo circulante − estoques)) ÷ ativo total, em 31/12/t | nível |
| VOT | % das ON do bloco controlador (maior bloco de voto se sem controlador; limitado pelo teto de voto), FRE de t−1 | fração (0 a 1) |
| WEDGE | VOT − CFR direto; 0 se sem controlador | fração |
| IGOV | Aderência ao Código (Sim = 1, Parcialmente = 0,5, Não = 0), sem os itens 1.1.1, 1.2.1, 1.8.1, 1.8.2 e 5.5.3; Informe do exercício t−1 | fração |
| Controles | ln(ativo) t−1; dívida financeira ÷ ativo t−1; crescimento da receita t−1 (ln); SEMCTRL; ESTATAL; ESTATAL_IND; PIRAMIDE; dummies de segmento (NM, N2, N1; base: Básico e Bovespa Mais) | — |
| Efeitos fixos | setor agregado (FCA) e ano | — |

## 3. Modelos e testes

**Estimação:** MQO empilhado, efeitos fixos de setor e de ano, erro-padrão agrupado por empresa. Nível de significância de 5% (bicaudal, salvo onde indicado).

**Modelo 1 (H1 e H2):**
Q = a + b1·VOT + b2·VOT² + b3·WEDGE + controles + setor + ano

**Modelo 2 (H4):**
Q = a + b1·VOT + b2·VOT² + b3·WEDGE + b4·IGOVc + b5·(WEDGE × IGOVc) + controles + setor + ano
(IGOVc = IGOV centralizado na média, para b3 ser o efeito do wedge numa empresa de governança média.)

**Modelo 3 (H3):** logit fracionário (GLM binomial, link logit), com erro-padrão agrupado por empresa:
IGOV = f(WEDGE, VOT, controles, setor, ano). Reporta-se o **efeito marginal médio** do WEDGE.

## 4. Critérios de decisão (fixados agora)

| Hipótese | Confirma se… | Não confirma se… |
|---|---|---|
| **H1** U invertido em VOT | b2 < 0 a 5%; o ponto de máximo −b1/(2·b2) está entre o P5 e o P95 de VOT; e o teste de Lind e Mehlum (inclinação > 0 no P5 **e** < 0 no P95, ambos a 5% unicaudal) rejeita a monotonicidade | Qualquer uma das três condições falha. Se b2 < 0 mas o máximo fica fora da faixa, a relação é **monotônica côncava**, não U invertido |
| **H2** wedge → menor Q | b3 < 0 a 5% no Modelo 1 | b3 ≥ 0 ou não significativo |
| **H3** wedge → pior governança | Efeito marginal médio do WEDGE < 0 a 5% no Modelo 3 | ≥ 0 ou não significativo |
| **H4** governança → maior Q e reduz o dano do wedge | b4 > 0 **e** b5 > 0, cada um a 5%, no Modelo 2 | Qualquer um não significativo ou com sinal oposto. Reportar separadamente: b4 > 0 sozinho confirma só a parte "governança → valor" |

**Regras de leitura:**
- Coeficiente com sinal oposto ao previsto **nunca** corrobora a hipótese. Esse foi o erro da versão 2025.
- "Associação", nunca "efeito causal": a propriedade é endógena (Demsetz; Lehn, 1985).
- Resultado não significativo é reportado como não confirmação, com o intervalo de confiança, e não como "prova de ausência".

## 5. Robustez (todas reportadas, qualquer que seja o resultado)

| # | Variação | Motivo |
|---|---|---|
| a | ROA no lugar do Q | Desempenho contábil em vez de valor de mercado |
| b | Sem estatais (ESTATAL = 1 ou ESTATAL_IND = 1) | Objetivos não econômicos do controlador público |
| c | Só empresas com controlador | O wedge só tem sentido com controlador |
| d | Efeitos fixos de firma | Mostrar que a variação *within* é pequena (não é o modelo principal) |
| e | Sem empresas-ano com mudança de controle em t | Propriedade de t−1 não representa o ano |
| f | Sem empresas com teto de voto (Eletrobras, Copel, Embraer) | VOT construído por regra |
| g | Sem preço imputado | Valor de mercado parcialmente imputado |
| h | Wedge pela cadeia de controle | Pirâmides |
| i | Valor de mercado ÷ ativo no lugar do Q | Q de Chung e Pruitt pode ficar negativo em empresas com muito caixa |
| j | Sem winsorização | Sensibilidade a extremos |

## 6. Descritivas e tabelas previstas

1. Funil da amostra (Tabela 1).
2. Estatísticas descritivas: média, desvio, P5, mediana, P95, por variável e por tipo de controlador (Tabela 2).
3. Correlações de Spearman (Tabela 3).
4. Decomposição da variância de VOT, WEDGE e IGOV em *between* e *within* (Tabela 4). Justifica não usar efeitos fixos de firma.
5. Modelos 1, 2 e 3 (Tabelas 5 a 7).
6. Robustez (Tabela 8).
7. Figuras: dispersão de VOT × Q com a curva ajustada; distribuição do wedge; IGOV por segmento de listagem.

## 7. O que não será feito

- Não se escolhe especificação pelo resultado: os controles e as amostras são os desta página.
- Não se trocam variáveis dependentes nem se incluem interações não previstas no texto principal. Se forem feitas, vão para uma seção "análises exploratórias", identificadas como tal.

---

## 8. Adendo de 01/10/2026: valor e governança por tipo de controlador (H5 a H7)

**Registrado no git antes de estimar os Modelos 4 e 5, as tabelas por capítulo do Código e o pareamento.** Até este commit, o que se conhecia sobre os grupos eram as descritivas da Tabela 2 e os coeficientes de SEMCTRL e ESTATAL como controles nos Modelos 1 a 3. A base é a mesma (congelada em 30/09/2026) e a amostra é a mesma amostra de regressão (1.105 empresas-ano).

**Grupos** (mutuamente exclusivos): controle privado (referência); sem controlador (SEMCTRL = 1); estatal (ESTATAL = 1); estatal indireta (ESTATAL_IND = 1, controle no modelo, sem hipótese própria).

### 8.1 Hipóteses e critérios

| Hipótese | Previsão | Confirma se… (5%, bicaudal) |
|---|---|---|
| **H5a** | Empresas sem controlador têm Q menor que as de controle privado | g1 < 0 no Modelo 4a |
| **H5b** | Estatais têm Q menor que as de controle privado | g2 < 0 no Modelo 4a |
| **H6a** | Empresas sem controlador têm IGOV maior que as de controle privado | Efeito marginal médio de SEMCTRL > 0 no Modelo 5 |
| **H6b** | Estatais têm IGOV maior que as de controle privado | Efeito marginal médio de ESTATAL > 0 no Modelo 5 |
| **H7a** | A associação entre IGOV e Q é mais forte nas empresas sem controlador | SEMCTRL × IGOVc > 0 no Modelo 4b |
| **H7b** | A associação entre IGOV e Q é mais forte nas estatais | ESTATAL × IGOVc > 0 no Modelo 4b |

Valem as regras de leitura da seção 4: sinal oposto nunca confirma; resultado não significativo é reportado com o intervalo de confiança.

### 8.2 Modelos

Mesma estimação da seção 3 (MQO empilhado, efeitos fixos de setor e ano, erro-padrão agrupado por empresa). As variáveis de estrutura de propriedade (VOT, VOT², WEDGE e PIRAMIDE) ficam fora, para que os coeficientes de grupo meçam a diferença total entre os tipos de controlador.

**Modelo 4a (H5):** Q = a + g1·SEMCTRL + g2·ESTATAL + g3·ESTATAL_IND + TAM + ALAV + CRESC + NM + N2 + N1 + setor + ano

**Modelo 4b (H7):** Modelo 4a + d1·IGOVc + d2·(SEMCTRL × IGOVc) + d3·(ESTATAL × IGOVc). Reporta-se também a inclinação do IGOV em cada grupo (d1, d1 + d2, d1 + d3).

**Modelo 5 (H6):** logit fracionário do IGOV com as mesmas variáveis do Modelo 4a. Efeito marginal médio de cada dummy de grupo calculado como mudança discreta de 0 para 1 (`dummy=True`).

### 8.3 Robustez de H5 a H7 (todas reportadas)

| # | Variação | Modelos |
|---|---|---|
| R1 | ROA no lugar do Q | 4a e 4b |
| R2 | Valor de mercado ÷ ativo no lugar do Q | 4a e 4b |
| R3 | Definição estrita de sem controlador: maior bloco de voto < 20% das ON e sem teto de voto; saem as demais empresas-ano sem controlador | 4a, 4b e 5 |
| R4 | Sem as empresas com teto de voto (Eletrobras, Copel, Embraer), em todos os anos | 4a, 4b e 5 |
| R5 | Sem empresas-ano com mudança de controle em t | 4a, 4b e 5 |
| R6 | Estatais diretas e indiretas numa só dummy | 4a, 4b e 5 |
| R7 | Sem winsorização | 4a e 4b |
| R8 | Sem as dummies de segmento de listagem (o segmento também é uma escolha de governança) | 4a, 4b e 5 |
| R9 | Pareamento: cada empresa-ano sem controlador (ou estatal) com a empresa-ano de controle privado do mesmo ano e setor mais próxima em ln(ativo) t−1, com reposição, distância máxima de 1,0; reporta-se a diferença média de Q e de IGOV, com erro-padrão agrupado pela empresa tratada, e quantas ficaram sem par | Q e IGOV |

### 8.4 Descritivas e tabelas

1. Q, ROA, IGOV, tamanho e segmento por grupo (amplia a Tabela 2).
2. IGOV por capítulo do Código (1 Acionistas; 2 Conselho de administração; 3 Diretoria; 4 Órgãos de fiscalização e controle; 5 Ética e conflito de interesses), por grupo, com a mesma regra de pontuação e os mesmos itens excluídos do IGOV. Diferença de cada grupo em relação ao controle privado por MQO com efeito fixo de ano e erro agrupado por empresa, sem outros controles. É descritiva e não decide hipótese.
3. Modelos 4a e 4b; Modelo 5; robustez R1 a R9.
4. Figura: distribuição de Q e de IGOV por grupo.

---

## 9. Adendo de 03/10/2026: conflito entre gestores e acionistas (H8)

**Registrado no git antes de construir as variáveis de Tipo I na amostra e de estimar o Modelo 6.** Até este commit, o que se conhecia era o levantamento de `plano/AGENCIA_TIPO1.md`: a cobertura e as estatísticas descritivas por grupo das medidas candidatas, sem nenhuma associação com o Q. A base, a amostra e as regras das seções 1 a 8 não mudam.

### 9.1 Hipótese e critérios

**H8.** O conflito entre gestores e acionistas (Tipo I) pesa mais nas empresas sem controlador, onde não há um acionista grande para monitorar a gestão. Em relação às empresas com controlador:

| Parte | Previsão | Confirma se… (5%, bicaudal) |
|---|---|---|
| **H8a** (alinhamento) | A associação entre a participação acionária dos administradores e o Q é mais positiva nas empresas sem controlador | c1 > 0 no Modelo 6 |
| **H8b** (monitoramento) | A associação entre a proporção de conselheiros independentes e o Q é mais positiva nas empresas sem controlador | c2 > 0 no Modelo 6 |
| **H8c** (custo) | A associação entre as despesas gerais e administrativas ÷ receita e o Q é mais negativa nas empresas sem controlador | c3 < 0 no Modelo 6 |

Valem as regras de leitura da seção 4. Reporta-se também a inclinação de cada medida nos dois grupos (b e b + c) e o intervalo de confiança.

### 9.2 Variáveis

| Variável | Definição | Fonte e data |
|---|---|---|
| PART_ADM | Ações da companhia detidas por "Conselho de Administração ou Vinculado" e "Diretor ou Vinculado", em "Saldo Inicial" de janeiro de t (posição em 31/12/t−1), ÷ total de ações integralizadas (ON + PN) em 31/12/t−1. Units convertidas em ações pela composição da unit; saldos negativos contam como zero; valores acima de 1 ficam faltantes. Na falta do formulário de janeiro de t, o mês mais recente de t−1 com saldo informado | VLMO (art. 11 da RCVM 44), última versão de cada formulário mensal; denominador: composição do capital da DFP t−1, com a mesma checagem de escala (×1.000) do nº de ações do painel |
| INDEP | Conselheiros efetivos independentes (cargos 24, 25 e 27) ÷ conselheiros efetivos (cargos 20, 21, 22, 24, 25, 27, 29 e 30 a 35), pessoas distintas | FRE do mesmo ano e versão usados para a propriedade (em geral, t−1) |
| GA_REC | Despesas gerais e administrativas (DRE 3.04.02, em valor absoluto) ÷ receita líquida (DRE 3.01) | DFP t−1, mesmo tipo de demonstração (consolidada ou individual) do painel |
| Medidas alternativas | REM_ACOES: remuneração baseada em ações ÷ remuneração total da diretoria estatutária no exercício t−1. CEO_CA: 1 se o diretor-presidente (cargos 10, 13, 30, 31, 33) também é conselheiro efetivo. GIRO: receita líquida ÷ ativo total, t−1 | FRE t (remuneração realizada em t−1); FRE da propriedade; DFP t−1 |

GA_REC e GIRO são winsorizadas no 1º e no 99º percentil da especificação principal, como os demais índices contábeis. PART_ADM, INDEP e REM_ACOES têm limites naturais e não são winsorizadas. Nos modelos, PART_ADM, INDEP e GA_REC entram centradas na média da amostra do modelo (sufixo c), para que o coeficiente de SEMCTRL se refira a uma empresa com medidas médias. Nenhum arquivo exportado traz nome ou CPF: a identificação de pessoas (CPF válido ou, na falta, nome) é feita em memória.

### 9.3 Modelo

**Modelo 6 (H8):** Q = a + b1·PART_ADMc + c1·(PART_ADMc × SEMCTRL) + b2·INDEPc + c2·(INDEPc × SEMCTRL) + b3·GA_RECc + c3·(GA_RECc × SEMCTRL) + SEMCTRL + ESTATAL + ESTATAL_IND + TAM + ALAV + CRESC + NM + N2 + N1 + setor + ano

Mesma estimação dos Modelos 1, 2 e 4 (MQO empilhado, efeitos fixos de setor e ano, erro-padrão agrupado por empresa). Amostra: a amostra de regressão com as três medidas preenchidas.

### 9.4 Robustez de H8 (todas reportadas)

| # | Variação |
|---|---|
| R10 | ROA no lugar do Q |
| R11 | Valor de mercado ÷ ativo no lugar do Q |
| R12 | Cada medida (com sua interação) num modelo separado |
| R13 | REM_ACOES no lugar de PART_ADM (previsão: interação > 0) |
| R14 | CEO_CA no lugar de INDEP (previsão: interação < 0) |
| R15 | GIRO no lugar de GA_REC (previsão: interação > 0) |
| R16 | Definição estrita de empresa sem controlador (maior bloco < 20% das ON e sem teto de voto), como em R3 |
| R17 | Só empresas do Novo Mercado |
| R18 | Sem estatais diretas e indiretas |
| R19 | Com IGOVc, VOT, VOT², WEDGE e PIRAMIDE no modelo |
| R20 | Conselho (INDEP) medido pelo FRE de t−2, o conselho em exercício no início de t |
| R21 | Sem winsorização (Q, alavancagem, crescimento e GA_REC brutos) |

### 9.5 Descritivas

Tabela com as medidas de Tipo I por grupo (controle privado, sem controlador, estatal, estatal indireta): PART_ADM, REM_ACOES, parcela variável da remuneração da diretoria, INDEP, CEO_CA, dualidade CEO/presidente do conselho, comitê de auditoria, GA_REC, GIRO e caixa ÷ ativo. Diferença de cada grupo em relação ao controle privado por MQO com efeito fixo de ano e erro agrupado por empresa, sem outros controles. É descritiva e não decide hipótese.

### 9.6 Nota de implementação (registrada depois da primeira execução)

Esta nota não muda nada do que foi registrado acima; ela descreve como as definições foram implementadas e o que mudou depois da verificação independente da primeira execução (versão de 03/10/2026). Detalhes em `plano/VERIFICACAO_H8.md`.

- **Denominador de PART_ADM.** A DFP de 2019 não traz a composição do capital. Para t = 2020 (e quando a composição vem zerada), usa-se o capital do FRE de t−1, na linha mais recente aprovada até 31/12/t−1. A "mesma checagem de escala" foi feita contra o número de ações do próprio painel em t−1, na mesma data (sem ele, contra o FRE de t−2, o LPA e o painel em t). O número do FRE nunca é multiplicado por 1.000. Quando nenhuma referência confirma a escala, vale o número do painel.
- **VLMO.** O formulário de janeiro conta como entregue pelo índice da CVM. Sem ele, usa-se o saldo inicial do mês mais recente de t−1. As units são convertidas pela composição cadastrada no FCA ou, sem ela, pela do próprio VLMO (Copel).
- **Remuneração.** REM_ACOES e a parcela variável fora do intervalo de 0 a 1 ficam faltantes (2 casos cada).
- **Pessoas.** CPF válido; sem ele, o CPF que o mesmo nome tem no formulário; sem isso, o nome. A primeira execução contava como uma só todas as pessoas sem CPF de um formulário, e isso foi corrigido.
- **Contas.** GA_REC, GIRO e o caixa vêm da DFP t−1 original; na AES Brasil 2021, da predecessora, como no painel.
- **Precisão e análises exploratórias.** O *bootstrap* por empresa, a retirada de uma empresa por vez e as análises E1 a E6 de `resultados/AGENCIA_TIPO1.md` foram feitos depois da primeira execução e não decidem hipótese.
