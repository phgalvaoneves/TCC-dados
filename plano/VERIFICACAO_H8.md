# Verificação independente de H8 (03/10/2026)

A primeira execução de `src/agencia_tipo1.py` (versão de 03/10/2026) foi conferida por cinco agentes de IA independentes, cada um seguido de um verificador cético que tentou refutar o que o primeiro achou (10 agentes). Os cinco fizeram, em paralelo:

1. **PART_ADM.** Reimplementação do zero, sem ler o código do projeto antes, e conferência de plausibilidade contra a posição acionária do FRE.
2. **Medidas do FRE e da DFP.** Reimplementação de INDEP, CEO_CA, DUAL, COMITE_AUD, INDEP_T2, REM_ACOES, REM_VAR, GA_REC, GIRO e CAIXA_AT.
3. **Código × plano.** Auditoria linha a linha contra a seção 9 do plano.
4. **Reestimação.** Modelo 6, R10 a R21 e tabelas, com código próprio.
5. **Método.** Avaliação de influência, *bootstrap*, colinearidade e interpretação.

Os scripts ficaram fora do repositório (pasta de trabalho da sessão). Nenhum arquivo gravado traz nome ou CPF de pessoa.

## 1. O que conferiu

- **CEO_CA, DUAL, COMITE_AUD, REM_ACOES, REM_VAR, GA_REC, GIRO e CAIXA_AT** bateram em 100% das 1.105 empresas-ano da amostra de regressão.
- **PART_ADM e o denominador** bateram em 1.103 de 1.105.
- **Modelo 6, inclinações, R10 a R21 e tabelas descritivas:** reestimados com código independente, bateram até 2e−14.
- **Fórmula, efeitos fixos, erro agrupado, centragem, winsorização, amostras das robustezes e regra de decisão** seguem o plano.

## 2. Erros de construção corrigidos (afetam números; nenhuma decisão de H8 mudou)

| Achado | Problema | Correção | Alcance |
|---|---|---|---|
| Pessoas sem CPF | Com o pandas 3, o CPF inválido virava NaN, e NaN é verdadeiro no `or`: todas as pessoas sem CPF válido de um formulário viravam uma só | Chaves montadas como lista de texto, com teste de que toda chave é texto | INDEP em 76 empresas-ano (TIM 2021: 0,833 → 0,500) |
| Data do nº de ações em 2020 | A DFP 2019 não traz a composição do capital, e o FRE 2019, reapresentado em 2020, já trazia desdobramentos e aumentos de 2020 | Linha de capital mais recente aprovada até 31/12/2019, no mesmo tipo de capital (nunca o autorizado); sem ela, a mais recente | 7 empresas-ano (TOTVS 2020: PART_ADM 0,050 → 0,150) |
| Via Varejo 2020 | O LPA da DFP 2019 está declarado em milhares e disparou a multiplicação por 1.000 de um número do FRE, que vem em unidades | O número do FRE nunca é multiplicado por 1.000 | PART_ADM 0,0001 → 0,118 |
| AES Brasil 2021 | GA_REC, GIRO e CAIXA_AT vinham da DFP 2020 de uma casca (ativo de R$ 500) | DFP t−1 da predecessora (AES Tietê), como no painel | Só a tabela descritiva |
| part_ca e part_dir | Ficavam preenchidas quando PART_ADM > 1 (faltante) | Ficam faltantes | 3 linhas do CSV |
| Relatório | Faltavam a legenda das estrelas, notas das robustezes e o p de 4 casas perto de 0,10 | Acrescentados | — |

Efeito no Modelo 6 (N = 1.063):

| Interação | Antes | Depois |
|---|---|---|
| c1 | 0,800 (p = 0,088) | 0,844 (p = 0,076) |
| c2 | −0,296 (p = 0,186) | −0,289 (p = 0,208) |
| c3 | −0,495 (p = 0,0995) | −0,502 (p = 0,094) |

As três decisões continuam "não confirmada". Em R17 (só Novo Mercado), c1 passa a 1,032 com p = 0,0496, e a parte H8a fica "confirmada" nessa variação, no limite de 5%.

## 3. Problemas dos dados mantidos pela regra do plano (com análise exploratória)

- **Dupla contagem no VLMO consolidado.** Em alguns meses, o saldo do conselho ou da diretoria aparece multiplicado por 2 ou 3 e depois volta, sem negócio que explique a mudança. A Restoque mantém 68,85 milhões de ações de 2019 a 2021, mas o saldo do conselho passa de 30,1 milhões em ago/2020 para 60,1 milhões em set/2020 e, depois de chegar a 62,0 milhões, cai exatamente à metade (31,0 milhões) em jul/2022. A Oceanpact dobra em abr/2023 e volta em jul/2024. A triagem marca 31 empresas-ano (10 sem controlador); as duas maiores PART_ADM sem controlador (Restoque 2022, 0,918, e Oceanpact 2024, 0,773) estão entre elas. O plano só descarta PART_ADM acima de 1, e os valores ficaram. Sem as 31 (exploratória E1): c1 = 0,809 (p = 0,185).
- **Enquadramento declarado no VLMO.** Controladores que estão no conselho às vezes declaram as ações como "Controlador" (Grendene, Méliuz), e outras famílias as declaram como "Conselho" (Döhler, Monteiro Aranha, Guararapes até 2022). PART_ADM mistura, assim, o alinhamento dos administradores com blocos de acionistas.
- **Conta 3.04.02 zerada (GA_REC = 0).** Em 8 empresas-ano (ARMAC, Ecorodovias, Méliuz, AES Tietê), a empresa lança as despesas gerais e administrativas em outra linha. Na HBR (2021 a 2024), a 3.04.02 inclui ganho de valor justo de propriedades. Com os zeros como faltantes (E4): c3 = −0,490 (p = 0,105).
- **Código 39 ("Outros Conselheiros / Diretores").** Fica fora do conselho pelo plano: 165 linhas em 112 empresas-ano, quase sempre conselheiros que também são diretores. Com ele no conselho, exceto suplentes (E5): c2 = −0,295 (p = 0,198).
- **Independência pelo código do cargo.** A Eletrobras 2023 lança os 9 conselheiros sem código de independente (INDEP = 0), embora o próprio FRE descreva 7 como independentes no texto.
- **Diretor-presidente pelo código.** CEO_CA fica faltante em 97 empresas-ano em que o diretor-presidente está lançado como "19 – Outros Diretores" (Ambev, por exemplo).
- **TPI 2024.** A DFP 2023 não registra o grupamento de 4 para 1 de abril de 2023 (176 milhões de ações contra 44 milhões). Fora de H8, o painel congelado usa o mesmo número desatualizado, e o Q da TPI em 2023 e 2024 fica superestimado. A decisão sobre corrigir a base congelada está em aberto (`tcc/LEIA_ANTES.md`).

## 4. Precisão (fora do plano; acrescentada para H8 como a Tabela 14 para H5 a H7)

- **Bootstrap restrito por empresa (pesos de Webb, B = 9.999):** p de c1 = 0,134, c2 = 0,240 e c3 = 0,144. Os p do erro agrupado são otimistas com 64 empresas sem controlador e influência concentrada.
- **Retirada de uma empresa por vez (265 empresas):** nenhuma troca de sinal.

| Interação | Faixa | Retiradas com p < 0,05 |
|---|---|---|
| c1 | 0,48 a 1,02 | 5 |
| c3 | −0,63 a −0,37 | 3 |
| c2 | −0,39 a −0,20 | nenhuma |

As retiradas com p < 0,05 são os extremos de 265 tentativas, não evidência a favor das hipóteses.

- **Inclinações nas sem controlador.**

| Medida | Inclinação | p (erro agrupado) | p (bootstrap) | p (Holm, 6 inclinações) |
|---|---|---|---|---|
| INDEP | −0,338 | 0,043 | 0,062 | 0,21 |
| GA_REC | −0,590 | 0,028 | 0,086 | 0,17 |

O plano manda reportá-las, mas não as testa como hipóteses.

- **Sem as 6 empresas-ano sem controlador com PART_ADM > 0,5 (E3):** c1 = 0,496 (p = 0,391).

## 5. O que o texto deve respeitar

- Decidir só pelo c (5%, erro agrupado); as estrelas de 10% não entram na decisão.
- Não ler p = 0,076 ou 0,094 como evidência fraca a favor; o resultado é inconclusivo, não prova de ausência.
- H8b tem o sinal oposto, mas c2 não é significante e não é evidência do efeito contrário. O intervalo exclui uma diferença positiva acima de 0,16 por unidade de INDEP.
- Não comparar inclinações sem o teste da diferença.
- O coeficiente de SEMCTRL no Modelo 6 (0,039) usa as médias da amostra inteira. Nas médias de cada grupo, a diferença é −0,049 (p = 0,52), como em H5.
- Em R10 (ROA), a associação negativa de GA_REC é em boa parte contábil: a despesa persiste e é deduzida do EBIT.
- A colinearidade não explica a imprecisão (VIF das medidas e interações entre 1,9 e 2,7).
- Tudo é associação, não causa.

## 6. Achados refutados

- A regra de escala não é ambígua quando o painel em t−1 existe: vale o próprio painel (Copel 2021).
- O saldo da Monteiro Aranha em 2022 é coerente com as movimentações (família controladora declarada como "Conselho"), e não erro de dado.
