# Decisões de regras depois da auditoria do piloto

**Data:** 29/09/2026. **Base:** a auditoria independente das 20 empresas do piloto, que refez tudo a partir dos arquivos brutos. Cada correção foi conferida de novo nos dados antes de virar regra.

**Status do código:** o que está marcado ✅ já está em `src/extracao.py` e no piloto refeito (`dados/processed/piloto_*.csv`). O que está marcado ⏭ fica para a rodada completa.

---

## 1. Veredito de cada correção

| # | Correção do auditor | Conferi nos dados? | Veredito | O que muda | Status |
|---|---|---|---|---|---|
| 1 | **JBS:** o BNDESPar não controla (acordo vencido em 2019); VOT 69,30 → 48,48 | Sim: a flag de acordo do FRE continua "S" para o BNDESPar | **Aceita** | A flag de acordo do FRE não basta. Signatário sem "S" só entra no bloco se o acordo estiver numa **tabela de acordos de controle verificados** (hoje: Braskem e Ambev). Os outros geram alerta | ✅ |
| 2 | **Magalu e Renner:** o CSV traz a versão do FRE de 2024, não a de 31/12/2023 | Sim | **Aceita como diagnóstico, não como erro.** É uma questão de definição (ver 2.1) | Definimos a propriedade como a **do início de t** (última versão do FRE de t−1, entregue até ≈ maio de t). Vem antes do Q de 31/12/t e já reflete eventos do começo do ano, como o aumento de capital da Magalu. Isso vai escrito no método | ✅ (texto) |
| 3 | **Eletrobras:** somar os entes federais como na Petrobras | Sim: União 32,95 + BNDES 3,68 + BNDESPar 3,55 + FND 2,25 + BNB + FGHab = 42,50% das ON | **Aceita** | Entes públicos são agregados por controle comum (art. 116): União com BNDES, BNDESPar, FND, BNB, FGHab e Caixa; cada Estado com seus veículos. Gestoras de fundos (BB DTVM, Caixa DTVM) e fundos de pensão (Previ, Petros) ficam de fora | ✅ |
| 4 | **Acordo de acionistas aplicado de forma desigual** (Localiza 3,90 contra 19,20; Ultrapar 25,07 contra 32,75) | Sim | **Aceita** | Em empresa sem controlador, VOT e CFR passam a ser os do **maior bloco de voto**: o maior acionista (com entes públicos agregados) ou a soma dos signatários do acordo de voto, o que for maior. Localiza 19,20; Ultrapar 32,75 | ✅ |
| 5 | **Teto de voto** (Eletrobras e Copel 10%; Embraer 5%) | Sim. O teto da Embraer está no art. 14 do estatuto | **Aceita** | VOT = mínimo entre o voto nominal e o teto. Empresa com teto = sem controlador | ✅ |
| 6 | **Pirâmides:** somar participações diretas em vez de multiplicar pela cadeia muda o wedge | Sim, e o problema é maior que o apontado (ver 2.2) | **Aceita em parte** | **Wedge direto continua como medida principal**; o wedge pela cadeia vira **robustez**, com revisão manual das cadeias longas. Entra a variável PIRAMIDE como controle | ✅ (cálculo) / ⏭ (revisão manual) |
| 7 | **ESTATAL sem definição** (Taesa: Cemig + ISA) | Sim | **Aceita** | ESTATAL = ente público brasileiro com a maioria das ON do bloco (após agregação). ESTATAL_IND = controle por meio de uma companhia controlada por ente público (Taesa via Cemig) | ✅ |
| 8 | **Mudança de controle no ano t** (faltava a Copel 2023) | Sim | **Aceita** | O script compara o bloco do FRE t−1 com o do FRE t. Marca mudança quando muda a natureza (estatal ou sem controlador) ou quando o controlador principal sai do bloco (por CNPJ ou nome). No piloto marcou exatamente Copel 2023 e Sabesp 2024 | ✅ |
| 9 | **Tangibilidade em concessionárias:** a recomendação estava errada | Sim. Taesa: 68,5% do ativo é "ativo de contrato"; intangível 0,85% | **Aceita** | **Tangibilidade sai dos controles.** O setor foi agregado ("Emp. Adm. Part. – Energia Elétrica" vira "Energia Elétrica") | ✅ |
| 10 | **Universo:** 15 empresas líquidas perdidas por erro de ticker no FCA; 3 sem DFP entrando | Não refiz o universo inteiro | **Aceita** | Novo construtor de universo (seção 4) | ⏭ |
| 11 | **Escala do nº de ações:** 8 empresas escapavam | Sim, testei as 8 | **Aceita** | Segunda checagem pelo lucro por ação (ações ≈ lucro dos controladores ÷ LPA). Resultado nas 8: corrige Eternit, Wetzel, Manguinhos e Recrusul; Altona, TC, Springs e Oi ficam com alerta para conferência manual (tiveram grupamento ou dados faltando). Q fora de [0,15; 10] também gera alerta | ✅ |
| 12 | **Classe de ação sem negócio no ano** (Coelba PNB; Azul e GOL) | Não testei | **Aceita** | Classe com mais de 5% do capital sem negócio recebe o preço de outra classe, e a empresa-ano ganha `preco_imputado = 1`, que sai na robustez. Classes com **direitos econômicos diferentes** (Azul, GOL) precisam de tabela de conversão tirada do estatuto | ✅ (flag) / ⏭ (tabela Azul/GOL) |
| 13 | **H2 identificada por ≈47 empresas por ano, não 60–66** | Sim: 55 controladas com wedge direto > 1 p.p. em 2024, menos as com PL ≤ 0 | **Aceita** | Declarar no método: H2 e H3 dependem de ≈47–55 empresas por ano (≈240 empresas-ano) | ✅ (texto) |
| 14 | Bônus e direitos terminados em 11 passam no filtro | — | **Aceita** | Código terminado em 11 só entra se a B3 classificar como UNT (unit) | ✅ |
| 15 | Base da regra da golden share não definida | — | **Aceita** | PN ignorada se for menos de 0,1% do total de ações em circulação (ON + PN, sem tesouraria) | ✅ (texto) |
| 16 | Textos do relatório (13 empresas com wedge 0, Vale com golden share PN, Bovespa Mais, B3 só publica o mês corrente, Cemig não é checagem independente, quadro "6.1/2") | — | **Aceita** | Corrigidos no `PILOTO.md` e no `EXEMPLO_PETROBRAS.md` | ✅ |

**Sobre o e-mail usado na consulta à SEC:** regra para o projeto: **nenhum script ou agente usa e-mail pessoal de vocês.** O site da SEC exige um contato no cabeçalho, mas ele só serve para validar o controle de empresas com ADR, o que é opcional. Se precisarem, criem um e-mail do projeto e digitem vocês mesmos na hora.

---

## 2. As duas decisões que pedem explicação

### 2.1 Data da propriedade (Magalu e Renner)

O arquivo da CVM só guarda a **última versão** de cada FRE. A do FRE 2023 costuma ser entregue entre abril e maio de 2024, então a "propriedade 2023" já reflete o começo de 2024. Há duas formas de tratar isso:

| Opção | O que mede | Custo | Problema |
|---|---|---|---|
| **A. Última versão do FRE t−1** (escolhida) | Propriedade no **início de t** (até ≈ maio) | Zero: já está no CSV | Não é "31/12/t−1", e isso precisa estar escrito |
| B. Versão vigente em 31/12/t−1 | Propriedade no fim de t−1 | Baixar ≈1.250 documentos antigos do RAD (10–38 MB cada) | Inviável em 8 semanas |

**Por que A é defensável:** o Q é medido em 31/12/t. A propriedade do início de t continua sendo **anterior** ao Q e está mais perto da estrutura que vigorou durante o ano. Na Magalu, por exemplo, o 51,40% já inclui a diluição do aumento de capital de março/2024, que é a estrutura que existia quando o mercado precificou a empresa no fim de 2024. O único caso problemático seria uma versão entregue **depois** de 31/12/t, e o script já gera alerta para isso.

**Frase para o método:** *"A propriedade é medida pela última versão do Formulário de Referência do exercício t−1 disponível nos dados abertos da CVM, entregue em geral até maio de t. Ela representa, portanto, a estrutura de propriedade no início do ano t, anterior à data de mensuração do valor (31/12/t)."*

### 2.2 Pirâmides: por que o wedge direto continua como medida principal

O auditor mostrou que multiplicar as participações ao longo da cadeia muda o wedge de várias empresas. Implementei o cálculo e testei **duas regras razoáveis** de subir a cadeia:

| Empresa | Wedge direto | Pela cadeia, regra 1 (só elos marcados "S") | Pela cadeia, regra 2 (todos os caminhos até o controlador final) |
|---|---|---|---|
| Ambev | 0 | 32,2 | 7,0 |
| JBS | 0 | 12,6 | 1,0 |
| Alupar | 24,4 | 69,8 | 45,0 |
| Gerdau | 64,0 | 87,9 | 87,9 |
| Taesa | 26,4 | 51,7 | 51,7 |

A regra 2 é a mais correta, e é a que ficou no código. Ela pega casos como o da Alupar, em que a família também tem capital por um veículo marcado "N". Mas o valor muda muito conforme a regra, e na base toda de 2024 há **45 empresas com cadeia de 3 ou mais níveis** que precisariam de conferência manual. Em 8 semanas isso não cabe como medida principal.

**Decisão:**
- **Principal:** wedge direto (VOT − CFR direto do bloco). Mede a separação entre voto e capital **por meio de ações sem voto (PN)**, o mecanismo clássico no Brasil, e é objetivo e reprodutível.
- **Controle:** PIRAMIDE = 1 se, subindo a cadeia do FRE, o capital que chega aos controladores finais é menor que o capital direto do bloco (há "vazamento" de fluxo de caixa no caminho).
- **Robustez:** wedge pela cadeia (regra 2), primeiro revisando à mão as cadeias com 3 ou mais níveis entre as empresas da amostra final.
- **No texto:** a frase "no Novo Mercado o wedge é zero por construção" vale **só para a medida direta**. Pela cadeia, a Suzano (Novo Mercado) tem wedge 7,9.

**Números na base de 2024:**
- 206 empresas com controlador;
- 55 com wedge direto acima de 1 p.p.;
- 88 com wedge pela cadeia acima de 1 p.p.;
- 74 com pirâmide.

A correlação de postos entre as duas medidas é 0,72.

---

## 3. Regras consolidadas (texto do método)

1. **Acionistas diretos:** linhas do FRE (`posicao_acionaria`) sem `ID_Acionista_Relacionado`, excluindo "Outros" e "Ações Tesouraria".
2. **Agregação de entes públicos:**
   - União com BNDES, BNDESPar, FND, BNB, FGHab e Caixa Econômica Federal;
   - cada Estado com seus veículos (ex.: CPP em São Paulo);
   - fundos de pensão e gestoras de fundos de terceiros não são agregados.
3. **Bloco controlador:**
   - acionistas marcados como controladores ("S");
   - mais os controlados por eles em cadeia (≥ 50% das ON);
   - mais os outros veículos do mesmo ente público;
   - mais os signatários de acordo de controle verificado.
   - Sem nenhum "S": o ente público agregado ou o acionista com ≥ 50% das ON.
4. **Sem controlador (SEMCTRL = 1):** nenhum bloco pelas regras acima, **ou** teto estatutário de voto (Eletrobras a partir de t = 2023, Copel a partir de t = 2024, Embraer). VOT e CFR são os do maior bloco de voto; o **wedge é 0 por convenção**, porque ninguém controla e não há separação entre controle e capital a medir.
5. **VOT** = % das ON do bloco (limitado pelo teto, se houver). **CFR** = % do total de ações do bloco. **WEDGE** = VOT − CFR.
6. **ESTATAL** = 1 se um ente público brasileiro tem a maioria das ON do bloco. **ESTATAL_IND** = 1 se o principal membro do bloco é uma companhia controlada por ente público (ex.: Taesa via Cemig). Estado estrangeiro (ISA/Ecopetrol) não conta.
7. **PIRAMIDE** = 1 se o capital que chega aos controladores finais, multiplicado ao longo da cadeia do FRE, é menor que o capital direto do bloco. Uma holding familiar 100% da família não conta.
8. **Data:** propriedade e governança do início de t (FRE e Informe do Código de t−1); Q, ROA e preços em 31/12/t; controles em t−1.
9. **Mudança de controle em t:** marcada comparando o bloco do FRE t−1 com o do FRE t. Sai na robustez.

**Controles do modelo principal:** tamanho (ln do ativo), alavancagem, crescimento da receita, SEMCTRL, ESTATAL, PIRAMIDE, segmento de listagem, e efeitos de setor (agregado) e ano. **A tangibilidade saiu.**

**Robustez (lista atualizada):**
- (a) ROA no lugar do Q;
- (b) sem estatais (ESTATAL = 1 ou ESTATAL_IND = 1);
- (c) só empresas com controlador;
- (d) efeitos fixos de firma (só para mostrar por que não é o modelo principal);
- (e) sem empresas-ano com mudança de controle em t;
- (f) sem empresas com teto de voto;
- (g) sem `preco_imputado = 1`;
- (h) wedge pela cadeia no lugar do direto.

---

## 4. Status dos itens da rodada completa

| # | Item | Status |
|---|---|---|
| 1 | **Construtor do universo** (`src/universo.py`) | ✅ Feito em 30/09. Liga código → CNPJ pelo FCA de todos os anos (2018–2025) mais uma tabela manual de 18 códigos que o FCA registra errado ou sem ticker (CSN "4030", CSN Mineração "25585", BR Properties "BR3", Marisa "022055", Dommo etc.); tickers em minúsculas (Tegma, "tgma3") são normalizados. A base de ISIN da B3 não foi necessária: todas as ações líquidas foram ligadas |
| 2 | **Tabela de classes com direitos econômicos diferentes** | ✅ Azul (PN = 75 ON), GOL (PN = 35 ON) e Track & Field (PN = 10 ON, e a PN também vota) |
| 3 | Revisão manual das cadeias com 3 ou mais níveis | ⏭ Só para a robustez (h) |
| 4 | Revisar os alertas por tipo, com log das decisões | ⏭ Fila pronta em `dados/processed/fila_revisao.csv` (81 empresas); ver `plano/BASE_COMPLETA.md` |

---

## 5. Regras adicionadas na rodada completa (30/09/2026)

| # | Problema encontrado | Exemplo | Regra |
|---|---|---|---|
| 17 | Empresa sem balanço consolidado (não tem controladas) | 99 empresas-ano | Usa a DFP **individual** e registra `dfp_tipo = ind` |
| 18 | Escala declarada errada pela empresa | Padtec 2024: "UNIDADE", mas em milhares | Compara o ativo de t−1 na DFP de t com o da DFP de t−1; se a razão for ≈ 1/1.000, multiplica por 1.000 |
| 19 | Ação ON sem negócio no ano | Track & Field, Azul, GOL, Mangels, EMAE | Preço da PN mais líquida, dividido pela razão de direitos econômicos quando o estatuto dá à PN um múltiplo dos direitos da ON. `preco_imputado = 1` e sai na robustez (g) |
| 20 | PN com múltiplo dos direitos econômicos da ON | Azul: 67% dos votos com 4,5% do capital econômico | CFR ponderado pelos direitos econômicos; na Track & Field o VOT inclui a PN, que vota |
| 21 | Empresa sem operação | Fictor Alimentos 2024 (ativo de R$ 1 mil) | Ativo total < R$ 10 milhões sai da especificação principal |
| 22 | Nome do setor abreviado na versão "Emp. Adm. Part." | "Máqs., Equip., Veíc. e Peças" | Mapeado para o nome completo do setor |
| 23 | Escala do nº de ações diferente do FRE, mas confirmada pelo LPA | Emissões, grupamentos e desdobramentos entre as datas | Sem alerta quando o LPA confirma (razão entre 0,3 e 3) |
| 24 | Q negativo | GetNinjas, Enjoei, Melnick, Monark (muito caixa) | É da fórmula de Chung e Pruitt, que subtrai o ativo circulante. Fica na base e a winsorização a 1%/99% trata. Robustez com valor de mercado ÷ ativo |
| 25 | "Mudança de controle" que é reorganização dentro do grupo | Rumo (Cosan Logística → Cosan), Movida (JSL → Simpar) | Mantida no alerta: excluir na robustez é conservador. Se quiserem, revisar na fila |

---

## 6. Regras adicionadas na revisão de consistência (30/09/2026)

Vieram do `src/checagens.py`, que procura erros que a extração deixaria passar sem alerta (identidade contábil, limites, saltos de um ano para o outro, classificações que deveriam concordar). Cada regra foi testada nos casos que a motivaram antes de rodar a base inteira.

| # | Problema encontrado | Exemplo | Regra |
|---|---|---|---|
| 26 | Percentuais do FRE que não batem com as quantidades de ações | Coelba 2023: % das ON calculado sobre o total (57% em vez de 98,4%); Omega 2022: linhas de versão antiga davam VOT de 148,8% | Se a soma dos percentuais diretos foge de 100% (±1,5 p.p.) ou algum percentual difere mais de 2 p.p. do calculado pelas quantidades, recalcula tudo pelas quantidades, com alerta |
| 27 | Acionista com maioria das ON sem a marcação "S" | Taurus, FRE 2022: BYK com 74% das ON sem "S" | Quem tem ≥ 50% das ON entra no bloco (art. 116 da Lei 6.404), com ou sem marcação |
| 28 | ESTATAL definido por "ente público no bloco" marcava empresas privadas | Tupy (BNDESPar + Previ) | ESTATAL = entes públicos somam **mais de 50% das ON** (definição do art. 4º da Lei 13.303/2016). Entes reconhecidos passaram a incluir "UNIÃO FDERAL" (grafia errada no FRE da Telebras), FINEP, Tesouro Nacional e o Distrito Federal (CEB) |
| 29 | Tesouraria acima do limite legal | PRIO 2022: 44% das ON "em tesouraria" na DFP; valor de mercado caía de R$ 33 bi para R$ 18,5 bi | Tesouraria acima de 10% da classe (limite do art. 9º da RCVM 77/2022: "10% de cada espécie ou classe de ações em circulação no mercado") é erro de preenchimento: ignorada, com alerta |
| 30 | Valor de mercado implausível (< 0,5% do ativo) | Eletro Aço Altona 2021–2024 (nº de ações em milhares sem aviso); TC 2024 (grupamento, Q ficava negativo); Restoque 2022; Casas Bahia 2023 (nº em milhares) | Tenta o nº de ações × 1.000; se não bastar, o nº do FRE t−1. Aplica só se o valor de mercado corrigido ficar entre 1% e 20 vezes o ativo. Alerta em todos os casos |
| 31 | Veículo do mesmo grupo fora do bloco | CPFL 2021–2022: ESC Energia (20,3% das ON, 100% da State Grid Brazil Power) ficava fora; VOT de 63,4% em vez de 83,7% | Acionista direto que, pela cadeia do FRE, é controlado por um membro do bloco ou pelo mesmo controlador final entra no bloco |
| 32 | Marcação "S" isolada, com fatia irrelevante | Fleury 2021–2024 (uma médica com 1% das ON como "controladora"); Iochpe-Maxion 2024 (0,2%) | Bloco marcado com menos de 5% das ON não é controle: a empresa é tratada como sem controlador, com o maior bloco de voto como referência |
| 33 | **Preço de fechamento do dia errado** (o erro mais grave da revisão) | O COTAHIST não vem ordenado por data (≈140 mil quebras de ordem em 2021 e ≈160 mil em 2022), e o código guardava o último registro lido. Em 2022, a maioria das empresas usava um preço que não era o de 29/12 (Vale 2022: R$ 318 bi em vez de R$ 398 bi). Achado pela conferência externa de valor de mercado | Guarda o registro do pregão mais recente de cada ticker |
| 34 | Ticker antigo depois de troca de código | Casas Bahia 2023 (VIIA3 → BHIA3, com grupamento de 25 para 1 em dez./2023); Blue Tech 2021 (JBDU → BLUT) | O preço de cada classe vem do ticker que negociou por último; empate, o mais líquido |
| 35 | PN contadas duas vezes | CEB 2020–2023, Cosern 2021–2023, Copel 2020, Eletrobras 2020, Sansuy, Equatorial Pará: sem a divisão entre PNA e PNB, cada classe recebia peso 1 | Divisão pelo FRE t−1 ou t (capital integralizado, emitido ou subscrito); sem ela, divide igualmente, com alerta |
| 36 | Desdobramento ou grupamento entre 31/12 e a entrega da DFP | Copel 2020: a DFP (entregue em 2021) já trazia o nº de ações depois do desdobramento de 10 para 1, mas o preço de 31/12/2020 era o antigo; valor de mercado de R$ 276 bi e Q de 6,2 | Se o nº da DFP difere do FRE t−1 e o ticker tem, entre janeiro e abril de t+1, um salto de preço do tamanho inverso, ajusta o nº de ações para a data do preço |
| 37 | Holding sem setor na CVM ("Sem Setor Principal") | 39 empresas-ano (CSU, OSX, BR Properties, São Carlos, GPS, Monteiro Aranha etc.) | Setor da operação pela descrição da atividade no FCA (CSU → Comunicação e Informática; OSX → Petróleo e Gás; BR Properties e São Carlos → Construção Civil, como Multiplan e JHSF). As sem operação dominante formam o grupo "Holdings diversificadas" (`src/analise.py`, `SETOR_MANUAL`) |
| 38 | Setor que muda de um ano para o outro no FCA | Iguatemi como "Telecomunicações" em 2020–2022; Mills, Irani, Valid, Marisa | Um setor por empresa: o último declarado no FCA (exceto "Sem Setor Principal"). Evita trocar de efeito fixo por mudança de cadastro |

**O que as checagens encontraram e não é erro** (fica como está, com a explicação):
- **Saltos de nº de ações > 3 vezes:** grupamentos e desdobramentos reais (Magalu 10:1 em 2024, Méliuz, Dotz, Kora, Cosan 4:1 em 2021, Ferbasa, Aeris, Neogrid) e conversões de dívida em ações (Americanas, Restoque, Alphaville). O preço da B3 não é ajustado, então o valor de mercado continua certo quando nº de ações e preço são da mesma data.
- **Saltos de VOT > 20 p.p.:** quase todos têm mudança de controle registrada no ano anterior (a propriedade de t vem do FRE t−1; ver `checagens.py`), IPO (Boa Safra, Allied), saída de sócio do acordo (SBF: Nefele deixou o bloco; HBR: Tierra saiu) ou fusão (Hapvida–Intermédica).
- **Dívida financeira > ativo:** 38 dos 40 casos têm PL ≤ 0 e já saem da especificação principal.

### 6.1 Acordos de acionistas e marcações do FRE (revisão manual)

As 38 companhias da fila de acordos (41 entradas, com repetições por troca de nome) foram conferidas na fonte primária (quadro de acordos do FRE e acordos e fatos relevantes no IPE da CVM), com a URL de cada uma em `dados/log_revisao_manual.csv`. **16 têm acordo de controle**, e os signatários entram no bloco dentro da janela de vigência (`ACORDOS_CONTROLE` em `src/extracao.py`), como já acontecia com Braskem e Ambev: Celesc, Multilaser (até 2022), Plano & Plano, Mills, Biomm (até 2023), Profarma, Melnick (até 2024), Renova (desde 2022), Bahema (desde 2021), Rede D'Or (desde 2023, acordo SASA), CSN (desde 2023), Minerva, Serena (desde 2023), Locamerica (até 2022), Eletromidia (2024) e CCR (desde 2023). **As outras 22 não são de controle** (proteção de minoritário, lock-up, bloco de voto sem controle declarado): JBS/BNDESPar, Atacadão, Neoenergia/Previ, Eneva, Allos, Intelbras, Fleury, Alupar, AES Tietê, Cogna, MPM, Mater Dei, Fras-le, Ourofino, Kora, Desktop, Boa Safra, Heringer, TPI, Afluente, Padtec e Livetech.

Regras novas que saíram dessa revisão:

| # | Regra |
|---|---|
| 39 | Acordo de controle verificado forma o bloco mesmo quando o FRE não marca ninguém como controlador (Profarma, FRE 2019–2022: BPL e BMK votam em bloco, com 64% das ON) |
| 40 | Acionista marcado "S" por erro, conferido na fonte, sai do bloco (`EXCLUIR_DO_BLOCO`): BlackRock na CCR e na Cogna; marcas de acordos extintos na Eletromidia 2021–2022 |
| 41 | Veículo do mesmo grupo que a cadeia do FRE só liga em outro ano entra no bloco em todos os anos (`GRUPO_MANUAL`): Energisa Participações Minoritárias na Rede Energia |

**Casos limítrofes (decisão dos autores a confirmar):** na CSN (CFL Ana) e na Eletromidia 2024 (Globo), o acordo vincula o voto na eleição do conselho, mas o próprio acordo trata a Vicunha e a Vesuvius como únicas controladoras. Entraram no bloco pelo critério do art. 116 (grupo vinculado por acordo de voto). Na Rede D'Or, a inclusão da Lako Participações é inferida pela soma das participações.

---

## 7. Regras que saíram da auditoria independente (30/09/2026, antes de congelar a base)

Um workflow de agentes recalculou do zero, a partir dos arquivos brutos, 39 empresas-ano sorteadas por estrato; quatro revisores leram o código com lentes diferentes (preços e ações; controle; contas, datas e IGOV; universo e análise), cada achado foi reproduzido por um verificador cético, e um crítico procurou o que ficou de fora. As correções abaixo foram testadas nos casos que as motivaram.

| # | Problema | Exemplo | Regra |
|---|---|---|---|
| 42 | Troca de código no meio do ano: o código novo fica abaixo do corte de liquidez e nunca entra | Americanas 2021 (BTOW3 → AMER3): Q de 1,64 com o preço de julho; o certo é 0,91. Também Syn 2021, Zamp 2022, Bahema 2024 | O corte de liquidez é por empresa, mas a extração recebe **todas** as raízes que a empresa negociou no ano |
| 43 | Empresa que deixou de negociar meses antes de 31/12 (incorporação ou OPA) | Locamerica 2022, EDP Brasil 2023, Iguatemi ESC 2021, AES Brasil 2024: Q com preço de meses antes e, em três casos, os mesmos ativos contados na compradora | Nova etapa do funil: **listada em 31/12** (algum código da empresa negociou nos últimos 20 pregões do ano) |
| 44 | Holding duplicada fora da lista fixa | Jereissati 2020 (98% do ativo é a Iguatemi); Simpar 2021–2024 (JSL, Movida e Vamos somam 75–83% do ativo) | Critério aplicado nos dados: controladas da amostra com mais de 50% do ativo da holding. Energisa, Lojas Americanas 2020 e Monteiro Aranha ficam abaixo do limite |
| 45 | País de origem com a situação cadastral no lugar | J. B. Duarte 2020 ("Ativo") saía como estrangeira | "Ativo", "Em análise" e "Cancelado" valem como vazio; usa o FCA mais próximo com país |
| 46 | Classe com preço velho ou quase sem negócio | Schulz 2021: SHUL3 com 2 pregões a R$ 111 contra SHUL4 a R$ 8,41; Q de 4,44 em vez de 0,81. Também Metisa, EMAE 2024, Coelce, Elektro | Classe com último negócio a mais de 60 pregões de 31/12 ou com negócio em menos de 5% dos pregões é tratada como sem preço: recebe o preço da classe mais líquida (ajustado pela razão de direitos) e `preco_imputado = 1` se tiver mais de 5% das ações |
| 47 | PN que só negocia dentro da unit, ou nunca negocia, ficava fora do valor de mercado | Iguatemi 2021 (IGTI11 = 1 ON + 2 PN): Q de 0,50 em vez de 0,88. Multiplan 2020–2022, DTCOM | Preço da PN implícito na unit; sem unit, o preço da ON (ajustado pela razão de direitos); `preco_imputado = 1` se a PN tiver mais de 5% das ações |
| 48 | DFP de outro período no arquivo do ano | Tenda 2023: o arquivo traz a DFP de 31/03/2023 e a de 31/12/2023, e o código pegava a primeira (receita de um trimestre) | Só documentos com data de referência 31/12/t |
| 49 | Nº de ações do FRE para a checagem de escala tirado da linha histórica | Springs 2024 usava o capital de 2012; a razão DFP/FRE estava errada em 154 empresas-ano | Maior versão do FRE e o aumento de capital mais recente |
| 50 | "S" das linhas de cadeia tratado como controlador da companhia | Engie 2020–2024 (VOT 78,6 em vez de 68,7), SLC, Hypera, Multilaser 2023–2024, Alpargatas (Bonsucex), CSN Mineração, Metalfrio | Um acionista entra pela cadeia só se for controlado por um marcado "S" **da própria companhia** (ou por um controlador final dele); o "S" de uma linha de cadeia só diz quem controla o veículo |
| 51 | Gestora de recursos de terceiros marcada como controladora | BlackRock (Iguatemi 2023, Natura 2023), Norges Bank (Iguatemi 2023), Dynamo (Cyrela 2021, CM Hospitalar 2023), Safra Asset (Trisul 2021) | Gestoras nunca entram no bloco, em nenhuma empresa ou ano, com alerta. Mais a Eletrobras na ISA Energia 2024 (marcação só no FRE 2023): wedge de 27,7 para 53,7, igual ao de 2020–2023 |
| 52 | FRE sem nenhum acionista direto virava "sem controlador" com VOT = 0 | PBG 2020, PRIO 2024 | Propriedade **faltante** (NaN), com alerta; a empresa-ano sai da amostra de regressão |
| 53 | PIRAMIDE disparada por vazamento desprezível | Cosan 2020: veículo com 0,001% das ON | PIRAMIDE = 1 se o CFR que chega aos controladores finais for mais de 1 p.p. menor que o CFR direto |
| 54 | ESTATAL_IND errado | Tupy (o controlador é o próprio BNDESPar, veículo da União) marcada como estatal indireta; Renova (Cemig GT ← Cemig ← MG) não | O veículo do próprio ente não conta; a busca do ente sobe a cadeia em qualquer nível |
| 55 | Versão do FRE não filtrada; alerta de entrega depois de 31/12 inexistente | Serena 2022 (versões 1 e 10 misturadas) | Maior versão do FRE t−1 e do FRE t; alerta quando a versão usada foi entregue depois de 31/12/t |
| 56 | Segmento pela moda dos códigos, com empate alfabético | GPA 2020 (N1 em vez de NM), Irani 2020, Dimed 2021 | Segmento do código que negociou por último |
| 57 | Valores de t−1 de uma empresa-casca | AES Brasil 2021: ativo de t−1 de R$ 500 (tamanho 6,2, a 9 desvios da média) | Valor de t−1 menor que 1% do ativo de t não é plausível: usa a predecessora da reorganização (AES Tietê) ou deixa faltante, com alerta |
| 58 | Dívida financeira fora das contas 2.01.04 e 2.02.01 | ALLOS 2020–2024 e Livetech 2022–2024 com alavancagem 0; Braskem e Heringer subestimadas | Soma as contas-folha do passivo com descrição de empréstimo, financiamento, debênture, CCB, CRI ou CCI (sem arrendamento, partes relacionadas ou debêntures participativas), com alerta |
| 59 | Crescimento sobre receita de período parcial | Vivara 2021 (receita de 2019 de 7 meses) | Receita de t−2 com período menor que 12 meses: crescimento faltante |
| 60 | Robustez (f) excluía só os anos com teto | Eletrobras 2020–2022 e Copel 2020–2023 ficavam | Exclui as três empresas em todos os anos, como diz o plano |

**Decisões documentadas sem mudança de código:**
- **Balcão organizado** (código com sufixo "B", ex.: EQMA3B, Equatorial Maranhão): fica fora. O TCC usa ações negociadas em bolsa; a Equatorial Maranhão, além disso, é controlada pela Equatorial, que está na amostra.
- **Robustez (h), wedge pela cadeia:** as cadeias de 3 ou mais níveis (61 empresas na amostra) não foram revisadas uma a uma. A robustez é reportada como está e a limitação é declarada no texto.
| 61 | Marcação de "participante de acordo" que não vale como bloco de voto | Oceanpact (o DYNA II saiu do acordo no IPO; o bloco é 37–40%, não 51–54%), Vibra (GIC marcada por erro), Brava 2024 (acordo assinado em maio/2024, depois de t−1), LPS (acordo de proteção com o Itaú, 100 ações) | Tabela `ACORDO_NAO_VALE`: esses signatários não entram na referência de maior bloco de voto. Enjoei, Vibra, Dexxos e Oceanpact têm acordo de voto sem controle declarado e seguem sem controlador, com a soma dos signatários como referência |
| 62 | Veículos de ente público e de família fora do bloco | EMAE: Metrô de SP (97% da Fazenda de SP); Rede D'Or 2023: quatro veículos Lux da família Larragoiti | Metrô entra em `VEICULOS_ESTADUAIS`; os veículos Lux entram no acordo SASA da Rede D'Or |
| 63 | Controlador de um membro do bloco que também é acionista direto ficava fora (achado do crítico de completude) | Baumer 2020–2024: quem controla a Condustil tem 33% das ON diretamente (VOT 50,4 → 83,2); Romi: a família que controla a Fênix tem 28,7% (17,8 → 46,5); Alliança 2024, Fras-le, Lavvi, Azevedo e Travassos, Afluente (Iberdrola Energia) | Entra no bloco todo acionista direto que aparece nos caminhos de controle (subindo pela cadeia) de um membro do bloco |
| 64 | Exclusão conferida na fonte valia só para a marcação "S" | Previ aparece "S" na cadeia da Neoenergia (Afluente, Coelba), mas o acordo Iberdrola × Previ não é de controle; HPT II (Carlyle) na Rede D'Or 2022, porque o FRE 2021 copia a tabela da companhia como cadeia do fundo | `EXCLUIR_DO_BLOCO` vale por qualquer caminho de entrada no bloco |
| 65 | Empresa sem controlador: o "maior bloco de voto" não somava a pessoa e as holdings que ela controla | Terra Santa 2020–2023: Silvio Tini (25%) e a Bonsucex (99,998% dele) dão 43% das ON | Na referência (e na regra dos 50%), acionistas com o mesmo controlador final contam juntos, como os entes públicos |
| 66 | IPO em t depois da última versão do FRE t−1: estrutura pré-IPO (VOT = 100) | Boa Safra, Allied e Blau 2021 (100% → 60,3, 65,4 e 82,5) | Se a empresa não negociou em t−1 e o primeiro pregão em t é posterior à entrega do FRE t−1, usa o FRE t, com alerta; a mudança de controle não é calculada nesse ano |
| 67 | Coteminas: holding da Springs (74–76% do ativo), com wedge de 45 p.p. | Mesmos ativos entrando duas vezes com wedges diferentes | Entra em `HOLDINGS_DUPLICADAS` |
| 68 | Acordos que o crítico achou sem revisão (lote D, conferidos na fonte) | Acordo de controle: Soma 2021, Aeris 2022–2023, Rumo 2020 (Julia Arduini com a Cosan), Unipar 2020–2024 (Anibal do Vale; Barra FIM), Romi (família + Fênix). Não são de controle: Klabin (Monteiro Aranha), Eucatex (Econômico Agro Pastoril, do BTG), JSL 2020 (só direito de preferência), SLC 2024 | Os de controle entram em `ACORDOS_CONTROLE`, com vigência. **Eucatex:** os fundos estrangeiros dos FRE 2019–2021 eram minoritários segundo os próprios documentos (liminar contra a AGO de 2020, pedido de voto múltiplo); a IFF Holding (família Maluf) aparece marcada "S" a partir do FRE 2022. O salto do VOT e do wedge em 2023 segue o FRE e fica registrado como quebra de divulgação |
