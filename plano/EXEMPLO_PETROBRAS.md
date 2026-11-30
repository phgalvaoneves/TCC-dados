# Como puxar os dados: exemplo completo com uma empresa (Petrobras, t = 2024)

Este documento mostra, **número por número**, de onde vem cada variável do TCC, usando a Petrobras no ano de 2024. A ideia é vocês conferirem à mão cada fonte antes de rodar para as ≈250 empresas.

- **Script que reproduz tudo:** `src/exemplo_uma_empresa.py`. Rodar com `python src/exemplo_uma_empresa.py`; demora ≈6 s depois dos downloads. Para outra empresa: `--cnpj XX.XXX.XXX/XXXX-XX --ano 2023`.
- **Arquivos brutos:** ficam em `dados/raw/`, que está fora do git. Foram baixados em 29/09/2026.
- **Bibliotecas:** só `pandas` e `requests` (mais `zipfile`, `io` e `math`, que já vêm com o Python).

---

## 1. Visão geral: como vamos puxar os dados

Não tem API nem login. São **arquivos zip públicos**, um por ano, com CSVs dentro.

| # | Arquivo | De onde | Ano usado para t = 2024 | Para quê |
|---|---|---|---|---|
| 1 | `fca_cia_aberta_2024.zip` | CVM – Formulário Cadastral | t | Nome, setor, tipo de controle, tickers, segmento |
| 2 | `fre_cia_aberta_2023.zip` | CVM – Formulário de Referência | **t−1** | Acionistas: VOT, CFR, WEDGE |
| 3 | `dfp_cia_aberta_2024.zip` | CVM – Demonstrações financeiras | t (e t−1 na coluna PENÚLTIMO) | Balanço, resultado, nº de ações |
| 4 | `dfp_cia_aberta_2023.zip` | CVM – Demonstrações financeiras | t−1 | Receita de t−2 (para o crescimento em t−1) |
| 5 | `cgvn_cia_aberta_2024.zip` | CVM – Informe do Código de Governança | arquivo t = **exercício t−1** | IGOV |
| 6 | `COTAHIST_A2024.ZIP` | B3 – Séries históricas | t | Preço de fechamento no fim do ano, liquidez |

**Endereços:**
- CVM: `https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/{FCA|FRE|DFP|CGVN}/DADOS/<arquivo>`
- B3: `https://bvmf.bmfbovespa.com.br/InstDados/SerHist/COTAHIST_A2024.ZIP`
- Cada pasta da CVM tem também um `META/` com o **dicionário de colunas**.

**Regras de leitura (valem para todos os CSVs da CVM):**
- separador `;`;
- codificação `latin-1`;
- ponto como decimal;
- ler tudo como texto e converter depois.

**Chave entre as bases:** o **CNPJ**. A Petrobras é `33.000.167/0001-01` (código CVM 9512).

**Para abrir no Excel:** Dados → Obter dados → De Texto/CSV → "Origem do arquivo: 1252 Europeu Ocidental" → Delimitador: ponto e vírgula. Depois é só filtrar a coluna do CNPJ.

---

## 2. Resultado final da Petrobras (t = 2024)

| Variável | Valor | Fonte |
|---|---|---|
| **Q de Tobin** | **1,026** | DFP 2024 + COTAHIST 2024 |
| ROA | 0,126 | DFP 2024 |
| **VOT** (t−1) | **50,259%** | FRE 2023 |
| **CFR** (t−1) | **36,613%** | FRE 2023 |
| **WEDGE** (t−1) | **13,646 p.p.** | calculado |
| **IGOV** (t−1) | **0,978** | CGVN 2024 (exercício 2023) |
| ESTATAL | 1 | FCA 2024 + FRE 2023 |
| SEMCTRL | 0 | FRE 2023 |
| Segmento | Nível 2 | FCA 2024 e COTAHIST 2024 |
| Tamanho (t−1) | ln(R$ 1.050,9 bi) = 27,681 | DFP 2024 (PENÚLTIMO) |
| Alavancagem (t−1) | 0,288 | DFP 2024 (PENÚLTIMO) |
| Crescimento (t−1) | ln(512,0 ÷ 641,3) = −0,225 | DFP 2024 e DFP 2023 |
| Liquidez | 251 de 251 pregões (100%) | COTAHIST 2024 |

---

## 3. Passo a passo, com o que conferir à mão

### Passo 1 – Cadastro (FCA 2024)

**No CSV:**
- `fca_cia_aberta_geral_2024.csv`, filtro `CNPJ_Companhia = 33.000.167/0001-01`:
  - `Setor_Atividade` = Petróleo e Gás
  - `Especie_Controle_Acionario` = **Estatal Holding**
  - `Mes_Encerramento_Exercicio_Social` = 12, ou seja, exercício termina em 31/12 e a empresa pode ficar na amostra
- `fca_cia_aberta_valor_mobiliario_2024.csv`, mesmo filtro:
  - `Codigo_Negociacao` PETR3 (Ações Ordinárias) e PETR4 (Ações Preferenciais)
  - `Segmento` = Nível 2 de Governança Corporativa
  - As outras linhas são debêntures e nota comercial, sem ticker: ignorar.

**Conferir na web:** página da Petrobras na B3 (busca por "Petrobras" em b3.com.br → Empresas listadas). Deve aparecer o segmento Nível 2 e os códigos PETR3/PETR4.

### Passo 2 – Controlador e concentração (FRE 2023, porque é t−1)

**Qual documento:**
- `fre_cia_aberta_2023.csv` lista **26 versões** do FRE 2023 da Petrobras. A empresa reapresenta o formulário a cada mudança relevante.
- Os CSVs de dados trazem **só a última**: versão 26, `ID_DOC` 137831, recebida em 23/05/2024.
- As posições têm `Data_Ultima_Alteracao` = 27/04/2023.

**No CSV** `fre_cia_aberta_posicao_acionaria_2023.csv`:
- filtro no CNPJ e `ID_Acionista_Relacionado` **vazio**, ou seja, acionistas **diretos** da Petrobras;
- tirar as linhas "Outros" e "Ações Tesouraria".

| Acionista direto | % das ON (voto) | % do total (capital) | Controlador? (`Acionista_Controlador`) |
|---|---|---|---|
| União Federal | 50,259 | 28,675 | **S** |
| BNDESPar | 0,000 | 6,901 | N |
| BNDES | 0,000 | 1,037 | N |
| GQG Partners | 5,640 | 5,451 | N |
| BlackRock | 0,000 | 2,151 | N |

**O ponto que este exemplo ensina (e que vale para todas as empresas):** BNDES e BNDESPar estão marcados "N", mas são **da União**. As linhas com `ID_Acionista_Relacionado` preenchido mostram a "cadeia", isto é, quem é dono de quem:
- o dono de 100% do BNDES é a União (marcada "S");
- o dono de 100% da BNDESPar é o BNDES.
- Logo, os dois fazem parte do **bloco controlador**.

| Forma de calcular | VOT | CFR | WEDGE |
|---|---|---|---|
| Só quem está marcado "S" (União) | 50,259% | 28,675% | 21,584 p.p. |
| **Bloco completo (União + BNDES + BNDESPar)** ← usar esta | **50,259%** | **36,613%** | **13,646 p.p.** |

A diferença é grande: 8 pontos de wedge. O script faz essa agregação automaticamente, e a regra é: *um acionista direto entra no bloco se está marcado "S" ou se é controlado (≥ 50% das ON, em cadeia) por alguém marcado "S"*.

**Checagem de consistência (dá para fazer na calculadora):**
- As ON são 57,05% do capital: 7,442 bi de 13,044 bi de ações (Passo 3).
- A União tem 50,259% das ON e nenhuma PN, então tem 50,259% × 57,05% = **28,67% do capital**, que é exatamente o `Percentual_Total` do FRE.

**Conferir na web:**
1. Abrir https://www.rad.cvm.gov.br/ENET/frmConsultaExternaCVM.aspx.
2. Buscar "Petrobras", categoria "Formulário de Referência", ano 2023. Escolher a versão 26 ou abrir direto: https://www.rad.cvm.gov.br/ENETCONSULTA/frmGerenciaPaginaFRE.aspx?NumeroSequencialDocumento=137831&CodigoTipoInstituicao=2 (tem captcha).
3. No menu, ir em **6. Controle e grupo econômico → quadro 6.1/2 (Posição acionária)**.
4. Os percentuais devem bater com a tabela acima.

### Passo 3 – Balanço, resultado e número de ações (DFP 2024)

**Documento:** `dfp_cia_aberta_2024.csv` → versão 1, `ID_DOC` 145077, recebida em 26/02/2025. Usar os arquivos **consolidados** (`_con`), linhas com `ORDEM_EXERC` = **ÚLTIMO** (ano t) ou **PENÚLTIMO** (ano t−1).

**Atenção à escala:** `ESCALA_MOEDA` = **MIL**, ou seja, o valor no CSV está em milhares de reais. Ex.: o Ativo Total aparece como 1.124.797.000 e vale R$ 1,1248 **trilhão**. O script sempre multiplica por 1.000 quando a escala é MIL.

| Conta | Descrição | 2024 (ÚLTIMO) | 2023 (PENÚLTIMO) | Arquivo |
|---|---|---|---|---|
| 1 | Ativo Total | 1.124.797.000 | 1.050.888.000 | BPA_con |
| 1.01 | Ativo Circulante | 135.212.000 | 157.079.000 | BPA_con |
| 1.01.04 | Estoques | 41.550.000 | 37.184.000 | BPA_con |
| 1.02.03 | Imobilizado | 843.917.000 | 742.774.000 | BPA_con |
| 2.01 | Passivo Circulante | 194.808.000 | 163.928.000 | BPP_con |
| 2.01.04 | Empréstimos e Financiamentos (CP) | 68.783.000 | 55.781.000 | BPP_con |
| 2.02 | Passivo Não Circulante | 562.475.000 | 504.620.000 | BPP_con |
| 2.02.01 | Empréstimos e Financiamentos (LP) | 304.684.000 | 247.281.000 | BPP_con |
| 3.01 | Receita | 490.829.000 | 511.994.000 | DRE_con |
| 3.05 | EBIT (resultado antes do financeiro e dos tributos) | 137.201.000 | 189.342.000 | DRE_con |

*(valores em R$ mil, exatamente como no CSV. A receita de 2022, de 641.256.000, vem da coluna PENÚLTIMO da DFP 2023.)*

Os empréstimos da Petrobras já incluem os arrendamentos (subcontas 2.01.04.03 e 2.02.01.03, "Financiamento por Arrendamento").

**Número de ações** (`dfp_cia_aberta_composicao_capital_2024.csv`; aqui **não** tem escala, é número de ações mesmo):

| | Integralizadas | Em tesouraria | **Em circulação** (= integralizadas − tesouraria) |
|---|---|---|---|
| ON | 7.442.454.142 | 222.760 | **7.442.231.382** |
| PN | 5.602.042.788 | 155.541.409 | **5.446.501.379** |

Ações em tesouraria são ações que a própria empresa recomprou. Elas não pertencem a nenhum investidor, por isso saem do valor de mercado.

**Conferir na web:** no mesmo site da CVM, categoria "Dados Econômico-Financeiros → DFP", 2024, ou direto https://www.rad.cvm.gov.br/ENETCONSULTA/frmGerenciaPaginaFRE.aspx?NumeroSequencialDocumento=145077&CodigoTipoInstituicao=2. Olhar as abas "Balanço Patrimonial Ativo/Passivo", "Demonstração do Resultado" e "Composição do Capital", nas **DFs Consolidadas**. As demonstrações também estão no site de RI da Petrobras.

### Passo 4 – Preço de fim de ano e liquidez (COTAHIST 2024)

O arquivo é texto de **largura fixa**: cada informação ocupa posições fixas da linha, conforme o layout publicado pela B3. As linhas de 30/12/2024, último pregão do ano:

```
012024123002PETR3       010PETROBRAS   ON  EDJ N2   R$  ...000000000394100...
012024123002PETR4       010PETROBRAS   PN  EDJ N2   R$  ...000000000361900...
```

| Campo | Posições | PETR3 | PETR4 |
|---|---|---|---|
| Data | 3–10 | 20241230 | 20241230 |
| Código | 13–24 | PETR3 | PETR4 |
| Tipo de mercado | 25–27 | 010 (à vista) | 010 |
| Especificação | 40–49 | `ON  EDJ N2` | `PN  EDJ N2` |
| Preço de fechamento (PREULT, 2 casas implícitas) | 109–121 | 0000000003941 → **39,41** | 0000000003619 → **36,19** |
| Fator de cotação (FATCOT) | 211–217 | 1 | 1 |

- **"N2"** no fim da especificação é o segmento (Nível 2), e bate com o FCA.
- **"EDJ"** significa que a ação estava "ex-dividendos e juros sobre capital". Isso não afeta o valor de mercado na data.
- **Liquidez:** o ano teve 251 pregões, e PETR3 e PETR4 negociaram em todos, ou seja, 100%. Passa no filtro de 50%.

**Conferir na web:** qualquer histórico de cotações (site da B3, Google Finance, Yahoo Finance) deve mostrar fechamento de **PETR3 R$ 39,41** e **PETR4 R$ 36,19** em 30/12/2024. Atenção: sites como o Yahoo mostram por padrão o preço *ajustado* por dividendos, que é menor. Olhem o "Close"/"Fechamento", não o "Adj Close".

### Passo 5 – Governança (CGVN, arquivo 2024 = exercício 2023)

**Documento:** `cgvn_cia_aberta_2024.csv` → `ID_Documento` 139999, entregue em 29/07/2024, `Data_Fim_Exercicio_Social` = **2023-12-31**. Por isso o arquivo "2024" mede a governança de 2023, isto é, t−1.

**Resposta da Petrobras às 54 práticas** (`cgvn_cia_aberta_praticas_2024.csv`):

| Resposta | Quantidade |
|---|---|
| Sim | 48 |
| Não | 2 |
| Não se aplica | 4 |

As duas práticas marcadas "Não":
- **1.1.1** "O capital social deve ser composto apenas por ações ordinárias". A Petrobras tem PN, então "Não".
- **2.5.1** "Plano de sucessão do diretor-presidente aprovado pelo conselho".

**Cálculo do IGOV:**
- Pontos: Sim = 1, Parcialmente = 0,5, Não = 0. "Não se aplica" sai da conta.
- Tiramos 5 itens que estão ligados por construção à estrutura de controle, ou que só valem para estatais:

| Item tirado | Por quê |
|---|---|
| 1.1.1 (só ações ON) | É o próprio wedge: tornaria H3 circular |
| 1.2.1 (acordos de acionistas) | Ligado à estrutura de controle |
| 1.8.1, 1.8.2, 5.5.3 | Só se aplicam a estatais, o que daria vantagem ou desvantagem artificial |

- IGOV com os 54 itens = 48 ÷ 50 = 0,960.
- **IGOV usado no TCC = 45 ÷ 46 = 0,978.**

**Conferir na web:** site da CVM, categoria "Informe do Código de Governança", 2024, ou direto https://www.rad.cvm.gov.br/ENETCONSULTA/frmGerenciaPaginaFRE.aspx?NumeroSequencialDocumento=139999&CodigoTipoInstituicao=2. Conferir que 1.1.1 e 2.5.1 estão como "Não".

### Passo 6 – Cálculos finais

**Valor de mercado** (preço × ações em circulação, classe por classe):
```
ON: 7.442.231.382 × 39,41 = R$ 293,3 bi
PN: 5.446.501.379 × 36,19 = R$ 197,1 bi
Total                     = R$ 490,4 bi
```
Conferir com o valor de mercado da Petrobras em 30/12/2024 num site de histórico de mercado (ex.: Stock Analysis). O site da B3 só publica o valor de mercado do mês corrente, então não serve para datas passadas. Deve dar perto de R$ 490 bi; pequenas diferenças vêm da inclusão ou não das ações em tesouraria (a nossa convenção é **sem** tesouraria).

**Q de Tobin** (aproximação de Chung e Pruitt, como em Caixe e Krauter, 2013):
```
Q = (valor de mercado + passivo circulante + passivo não circulante − (ativo circulante − estoques)) ÷ ativo total
  = (490,41 + 194,81 + 562,48 − (135,21 − 41,55)) ÷ 1.124,80
  = 1.154,03 ÷ 1.124,80 = 1,026
```
Q ≈ 1 significa que o mercado avalia a Petrobras mais ou menos pelo valor contábil dos ativos.

**ROA** = EBIT 2024 ÷ média do ativo = 137,20 ÷ ((1.050,89 + 1.124,80) ÷ 2) = **0,126**.

**Controles (t−1 = 2023):**
- Tamanho = ln(1.050.888.000 × 1.000) = **27,681**
- Alavancagem = (55.781.000 + 247.281.000) ÷ 1.050.888.000 = **0,288**
- Crescimento = ln(511.994.000 ÷ 641.256.000) = **−0,225** (a receita caiu de 2022 para 2023)

---

## 4. O que este exemplo ensinou para o pipeline das 250 empresas

1. **A flag de controlador do FRE não basta.** É preciso seguir a cadeia (BNDES e BNDESPar → União), senão o wedge da Petrobras sai com 21,6 p.p. em vez de 13,6. A regra já está no script.
2. **Escala MIL** em todas as contas da DFP. O número de ações não tem escala.
3. **Tesouraria** precisa ser descontada: são 155 milhões de PN na Petrobras.
4. **Versões:** o FRE 2023 da Petrobras teve 26 versões, e o CSV só guarda a última. Registrar no método que usamos "a última versão disponível".
5. **Datas:** o FRE "2023" traz posições de abril/2023, e o CGVN "2024" traz o exercício 2023. Os dois entram como t−1 para explicar o Q de dezembro/2024.
6. **O IGOV** precisa tirar os itens ligados à estrutura de controle (1.1.1 e outros), senão H3 vira circular.

**Próximo passo sugerido (piloto da semana 2):** rodar o script para 20 empresas bem diferentes e conferir à mão pelo menos 5 delas:
- sem PN, Novo Mercado (WEG, Localiza);
- com PN e controle familiar (Gerdau);
- sem controlador (Embraer);
- estatal estadual (Sabesp 2023, Cemig);
- com unit (Klabin, Taesa).

Não usar financeiras no piloto (Itaúsa, B3, bancos), porque saem da amostra. Onde a conferência manual não bater com o script, a regra precisa ser ajustada **antes** de rodar tudo.

---

## 5. Um aviso sobre o futuro do FRE

A CVM publicou em 2026 o Ofício Circular CVM/SEP 06/26, que traz um **novo quadro 6.1/2 (posição acionária)** no FRE. Isso pode mudar o formato dos arquivos **dos próximos anos**. Os FREs de 2019 a 2023, que são os que usamos, já estão publicados. Mesmo assim: **baixem todos os arquivos numa data só, guardem os zips e registrem a data do download.** Assim a base não muda no meio do trabalho.
