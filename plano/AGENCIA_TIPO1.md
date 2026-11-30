# Como medir o conflito gestor × acionistas (agência Tipo I)

**Data:** 02/10/2026. Levantamento feito por agentes de IA, cada frente conferida por um verificador cético que refez as contas e abriu as fontes. Nada aqui foi estimado como hipótese; são medidas candidatas, com a cobertura na amostra de regressão (1.105 empresas-ano). Onde o verificador corrigiu algo, a correção aparece logo abaixo do item e prevalece sobre o texto original.

Scripts usados (fora do repositório): pasta `scratchpad/tipo1/` da sessão de 01–02/10/2026.

---

## Literatura e visão geral

FRENTE LITERATURA: como medir o conflito Tipo I (gestores × acionistas). Conferi os metadados de cada obra no Crossref, pelo DOI, ou na página oficial da revista ou do repositório (SciELO bloqueia acesso automatizado; nesses casos os metadados e o resumo vieram do depósito Crossref do próprio DOI). Os achados vêm do resumo da obra, aberto no Crossref, IDEAS/RePEc, Semantic Scholar, NBER ou OJS da revista. Quando o resumo não pôde ser aberto, o texto diz isso.

A literatura empírica mede o Tipo I por quatro vias:
(1) alinhamento de incentivos: participação acionária dos administradores (Morck, Shleifer & Vishny, 1988; McConnell & Servaes, 1990) e nível e composição da remuneração (Jensen & Murphy, 1990; Mehran, 1995; Core et al., 1999; Bebchuk & Fried, 2003);
(2) monitoramento pelo conselho: independência (Weisbach, 1988), tamanho (Yermack, 1996; Coles et al., 2008), separação CEO/presidente (Brickley et al., 1997) e comitê de auditoria (Klein, 2002);
(3) proxies de resultado: despesas/receita e giro do ativo (Ang, Cole & Lin, 2000; Singh & Davidson, 2003), fluxo de caixa livre com baixo Q (Jensen, 1986; Lehn & Poulsen, 1989; Lang et al., 1991), caixa excessivo (Opler et al., 1999; Dittmar et al., 2003; Dittmar & Mahrt-Smith, 2007; Harford et al., 2008; Kalcheva & Lins, 2007), sobreinvestimento (Richardson, 2006) e payout (Rozeff, 1982; Easterbrook, 1984; La Porta et al., 2000);
(4) índices de entrincheiramento: G (Gompers et al., 2003) e E (Bebchuk et al., 2009). No Brasil eles se traduzem mal. O conselho é destituível a qualquer tempo e tem mandato de no máximo 3 anos (art. 140 da Lei 6.404, conferido no Planalto), o que tira força do staggered board. A defesa típica daqui é a 'poison pill' estatutária de OPA, com cláusula pétrea (Gorga, 2009; Ambrozini et al., 2015; Azevedo et al., 2021).

Estudos brasileiros que mediram o Tipo I com dados da CVM e apoiam a hipótese de que ele pesa mais nas empresas sem controlador:
- Pinto & Leal (2013): 315 empresas, dados de remuneração exigidos a partir de 2010. Empresas menos concentradas pagam mais aos executivos, o que apoia a hipótese do poder gerencial.
- Ermel & Do Monte (2018): empresas sem controlador pagam mais ao gestor, e o ROA não explica a remuneração.
- Aguiar & Pimentel (2017): 333 empresas de 2011 a 2015; a relação remuneração-desempenho é bidirecional.
- Silveira, Barros & Famá (2003): separar diretor executivo e presidente do conselho associa-se a maior valor.
- Black, Carvalho & Gorga (2012): no Brasil, mais independência do conselho prediz Q menor.
- Também usam proxies de resultado ou dados da CVM: Baioco & Almeida (2017), Lerner & Victor (2019), Delgado & Barbedo (2019), Vancin & Procianoy (2016), Andrade et al. (2009) e Black et al. (2010, 2014).

Cobertura calculada por mim sobre as 1.105 empresas-ano e 271 empresas de resultados/amostra_regressao.csv. Dessas, 222 empresas-ano (64 empresas) são SEMCTRL e 883 têm controlador. Medidas com 95% a 100% de cobertura:
- conselho, independência e tamanho (FRE t−1);
- remuneração da diretoria realizada em t−1 (FRE t): 95,9%;
- participação de conselheiros e diretores pelo VLMO, posição em jan/t: 95,4% (exige baixar os zips VLMO de 2020 a 2024 do portal da CVM, que não estão em dados/raw);
- despesas G&A/receita e giro (DFP): 99,2% e 99,6%;
- caixa/ativo: 100%;
- itens 2.2.1, 2.3.1, 3.4.2 e 4.1.1 do Informe do Código: 99,9%.
O fluxo de caixa livre e o sobreinvestimento dependem de identificar o capex por texto na DFC, o que funcionou em 87,1%.

Comparação descritiva bruta, sem controles (SEMCTRL × com controlador):
- conselheiros independentes, mediana: 60% × 33%;
- dualidade CEO/presidente: 1,0% × 6,8%;
- comitê de auditoria: 74,3% × 59,9%;
- parcela da remuneração da diretoria baseada em ações, mediana: 25% × 0%;
- maior remuneração individual, mediana: R$ 5,5 mi × R$ 2,8 mi;
- participação de conselheiros e diretores (VLMO), mediana: 2,1% × 0,15%;
- despesas G&A/receita, mediana: 10,4% × 6,9%.

Sugestão para o TCC: escolher 1 ou 2 medidas por grupo (por exemplo, % de independentes, dualidade, parcela em ações, participação dos administradores via VLMO e G&A/receita) e interagi-las com SEMCTRL.

Pendências:
- A página final de Gorga (2009) NÃO FOI VERIFICADA (só a primeira, 439). O índice secundário indica 551.
- Os achados de Mehran (1995), Weisbach (1988) e Klein (2002) foram conferidos só em fonte secundária, porque o resumo da Elsevier não abriu. Os metadados de todos os três foram conferidos pelo DOI.
- Retirei Dalton et al. (1998) por não conseguir abrir o resumo; os metadados conferem pelo DOI.

Scripts e saídas em /tmp/claude-0/-home-user-TCC/3eef19e1-533f-5d49-9636-8de8ce555692/scratchpad/tipo1/: cobertura.py, resumo.py, vlmo.py, cobertura_tipo1.csv, vlmo_cobertura.csv, crossref.py, cq.py e cra.py. Nenhum arquivo do repositório foi alterado.

**Comentário do verificador:** Recalculei a cobertura com scripts próprios, sem reaproveitar os resultados do proponente. Os scripts estão em /tmp/claude-0/-home-user-TCC/3eef19e1-533f-5d49-9636-8de8ce555692/scratchpad/tipo1/vc/ (base.py, vlmo_v.py, board3.py, board4.py, cgvn.py, rem.py, rem2.py, dfp.py). Os metadados dos 45 DOIs foram conferidos no Crossref (cr.json) e os resumos no OpenAlex, Semantic Scholar e IDEAS (oa.txt, s2.txt, ideas.txt). O VLMO 2024 baixado de novo da CVM tem o mesmo MD5 da cópia do scratchpad.

O que se sustenta: todos os DOIs existem com os metadados declarados, e as afirmações dos resumos conferem. A maior parte dos números de FRE, VLMO, CGVN e remuneração se reproduz exatamente.

Problemas encontrados:
(a) Capex (itens 9 e 11): o 962/1.105 vem de uma regex mais restritiva do que a descrita. Com uma regra de aquisição de imobilizado ou intangível sem linhas de venda, a cobertura é de 1.066/1.105 (96,5%), e a ordem SEMCTRL × com controlador se inverte.
(b) Tamanho do conselho (item 5): CPFs ausentes foram juntados como se fossem uma só pessoa. As médias corretas são 7,17 × 7,02.
(c) Medianas de remuneração do grupo com controlador (item 2): foram calculadas com zeros. Os valores corretos são R$ 10,0 mi e R$ 2,9 mi.
(d) Extração da DFP: pegar o consolidado antes do individual e não filtrar DT_REFER gerou desvios de 2 a 3 observações nos itens 7, 8 e 9.
(e) Datas do FRE t−1: 76% das últimas versões foram entregues a partir de maio/t, depois da AGO de t. Isso afeta todas as medidas de conselho dos itens 3 a 6.
(f) Dividendos (item 12): a presença da linha não indica pagamento. Com valor diferente de zero, a cobertura é de 803 (72,7%).

Fama & Jensen (1983), McConnell & Servaes (1990), Mehran (1995), Weisbach (1988), Coles et al. (2008), LSW (1991) e Dittmar & Mahrt-Smith (2007) não puderam ser abertos na fonte primária (paywall). Os metadados conferem no Crossref, e o conteúdo é compatível com o que se sabe desses artigos; os itens já os sinalizam como conferidos em fonte secundária.

### 0. Enquadramento: separar Tipo I (proprietário × gestor) de Tipo II (controlador × minoritário)

**Como medir.** Não é uma variável, e sim o desenho do teste. O Tipo I deve aparecer onde não há controlador para monitorar o gestor. Estime Q = b1·MEDIDA_TIPO_I + b2·MEDIDA_TIPO_I×SEMCTRL + controles; o Tipo I é relevante se b2 for diferente de zero. Villalonga & Amit (2006) comparam explicitamente o custo do conflito proprietário-gestor com o do conflito entre acionistas grandes e pequenos.

**Fonte dos dados.** resultados/amostra_regressao.csv (colunas SEMCTRL e ESTATAL)

**Cobertura.** 1.105 empresas-ano e 271 empresas. SEMCTRL = 222 empresas-ano (64 empresas); com controlador = 883; ESTATAL = 52. Cálculo meu.

**Referências.** Jensen, M. C., & Meckling, W. H. (1976). Theory of the firm: Managerial behavior, agency costs and ownership structure. Journal of Financial Economics, 3(4), 305–360. https://doi.org/10.1016/0304-405X(76)90026-X. Base teórica: custo de agência = monitoramento + garantias + perda residual (p. 308).

Fama, E. F., & Jensen, M. C. (1983). Separation of ownership and control. The Journal of Law and Economics, 26(2), 301–325. https://doi.org/10.1086/467037. Base teórica: o conselho como topo do sistema de controle das decisões.

Shleifer, A., & Vishny, R. W. (1997). A survey of corporate governance. The Journal of Finance, 52(2), 737–783. https://doi.org/10.1111/j.1540-6261.1997.tb04820.x. Resenha da proteção legal e da concentração de propriedade (resumo, p. 737).

Villalonga, B., & Amit, R. (2006). How do family ownership, control and management affect firm value? Journal of Financial Economics, 80(2), 385–417. https://doi.org/10.1016/j.jfineco.2004.12.005. Achado: a propriedade familiar cria valor quando o fundador é CEO e destrói valor quando descendentes assumem a presidência (resumo, p. 385).

Saito, R., & Silveira, A. D. M. da. (2008). Governança corporativa: Custos de agência e estrutura de propriedade. Revista de Administração de Empresas, 48(2), 79–86. https://doi.org/10.1590/S0034-75902008000200007. Ensaio que parte de Berle e Means: a pulverização fortalece o poder dos gestores (p. 79).

**Ressalvas.** SEMCTRL é definida pela estrutura de controle do FRE t−1. Empresas com controlador também têm Tipo I, porque o controlador pode não monitorar. Interagir com SEMCTRL testa se o Tipo I é relativamente mais forte, não se é ausente no outro grupo.

**Verificação:** confirmado. ok. Recalculei: 1.105 empresas-ano e 271 empresas; SEMCTRL = 222 (64 empresas); com controlador = 883; ESTATAL = 52. As 52 estatais estão todas no grupo com controlador (831 privadas + 52 estatais). Os metadados das 5 referências conferem com o Crossref. Também conferi: JM (1976), p. 308, no PDF (custo de agência = monitoramento + garantias + perda residual); o resumo de SV (1997); o resumo de VA (2006), que compara explicitamente o conflito proprietário × gestor com o conflito entre família e não família; e Saito & Silveira (2008), p. 79 (pulverização fortalece os gestores). Fama & Jensen (1983) não abri, porque o texto é pago. A ideia do conselho como topo do controle das decisões está no artigo, mas não conferi a página. Sugestão: escrever o modelo com o efeito principal de SEMCTRL explícito (Q = b1·M + b2·M×SEMCTRL + b3·SEMCTRL + controles).

### 1a. Participação acionária dos administradores (conselho + diretoria)

**Como medir.** Ações detidas por conselheiros e diretores ÷ total de ações, em t−1. Morck, Shleifer & Vishny (1988) usam spline 0–5%, 5–25% e acima de 25%; McConnell & Servaes (1990) usam termos linear e quadrático. Nos dados da CVM, a melhor fonte é o VLMO (formulário de valores mobiliários negociados e detidos, rotulado 'art. 11 da Instr. CVM nº 358'): some o 'Saldo Inicial' de jan/t de 'Conselho de Administração ou Vinculado' + 'Diretor ou Vinculado' (Tipo_Empresa = Companhia, Tipo_Ativo = Ações) e divida por n_on + n_pn. Alternativa pior: cruzar o CPF dos administradores (FRE administrador_membro_conselho_fiscal) com a posição acionária do FRE.

**Fonte dos dados.** VLMO: https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/VLMO/DADOS/vlmo_cia_aberta_AAAA.zip, de 2020 a 2024. NÃO está em dados/raw; baixei os zips para o scratchpad. O FRE posicao_acionaria só lista acionistas com 5% ou mais e a cadeia de controle. Conferi os 36 CSVs do zip FRE 2024: nenhum traz a participação agregada dos administradores.

**Cobertura.** VLMO com posição de jan/t entregue: 1.054/1.105 (95,4%); SEMCTRL 219/222; com controlador 835/883. Por ano, de 93,9% (2020) a 96,9% (2024).
Participação de conselho + diretoria, mediana: SEMCTRL 2,11% (média 10,6%) × com controlador 0,15% (média 4,1%). Participação de 1% ou mais: 57,5% × 27,5%.
Via FRE (CPF do administrador entre os acionistas com 5% ou mais ou na cadeia): 711/1.105 (64,3%); SEMCTRL 32,4% × com controlador 72,4%. Isso capta sobretudo o controlador que também é administrador.

**Referências.** Morck, R., Shleifer, A., & Vishny, R. W. (1988). Management ownership and market valuation. Journal of Financial Economics, 20, 293–315. https://doi.org/10.1016/0304-405X(88)90048-7. Mede a participação do conselho, com Q de Tobin. Achado: em 371 empresas da Fortune 500, o Q primeiro sobe, depois cai e por fim sobe levemente conforme cresce a participação do conselho (resumo, p. 293).

McConnell, J. J., & Servaes, H. (1990). Additional evidence on equity ownership and corporate value. Journal of Financial Economics, 27(2), 595–612. https://doi.org/10.1016/0304-405X(90)90069-C. Achado: relação curvilínea entre o Q e a participação de insiders, crescente até cerca de 40–50% (resumo segundo índice de busca; o resumo não abriu no IDEAS).

Bhagat, S., & Bolton, B. (2008). Corporate governance and firm performance. Journal of Corporate Finance, 14(3), 257–273. https://doi.org/10.1016/j.jcorpfin.2008.03.006. Achado: a participação acionária dos conselheiros e a separação CEO/presidente correlacionam-se positivamente com o desempenho operacional, mas nenhuma medida prevê retorno futuro (resumo, p. 257).

**Ressalvas.** No VLMO, 6 empresas-ano têm participação dos administradores acima de 100% e 79 têm administradores + controlador acima de 100%. Isso indica dupla contagem (controlador que é conselheiro aparece nos dois grupos) ou erro de unidade; é preciso limpar antes de usar. O VLMO inclui pessoas vinculadas (cônjuge, sociedades). Nas empresas com controlador, a participação de quem é administrador mistura Tipo I e Tipo II. A relação é endógena e não monotônica.

**Verificação:** confirmado. ok. Tudo se reproduz: VLMO jan/t 1.054/1.105 (SEMCTRL 219, com controlador 835). Mediana 2,11% × 0,15% e média 10,6% × 4,1%. Participação ≥ 1%: 57,5% × 27,5%. Acima de 100%: 6 empresas-ano (administradores) e 79 (administradores + controlador). Via FRE: 711/1.105 (64,3%), com 32,4% × 72,4%. O FRE 2024 tem mesmo 36 CSVs, nenhum com a participação agregada. Ajustes: (a) a cobertura anual não vai 'de 93,9% a 96,9%': os valores são 93,9 (2020), 92,8 (2021), 97,1 (2022), 95,8 (2023) e 96,9 (2024). (b) A regra Tipo_Ativo = 'Ações' deixa de fora as Units dos administradores em 24 empresas-ano (7 empresas, todas com controlador: Energisa, Taesa, Alupar, Renova, Iguatemi, Copel e Sanepar). (c) Parte dos casos acima de 100% vem de defasagem no número de ações: o denominador n_on + n_pn é de t e o numerador de jan/t (ex.: Gafisa 2022, com 264% após grupamento). Três desses casos são SEMCTRL.

### 1b. Remuneração dos executivos: nível, parcela variável e parcela baseada em ações (e indenização por desligamento)

**Como medir.** Diretoria Estatutária, exercício t−1: ln(remuneração total); parcela variável = (Bonus + Participacao_Resultados + Participacao_Reunioes + Outros_Valores_Variaveis + Comissoes) ÷ Total_Remuneracao_Orgao; parcela em ações = Baseada_Acoes ÷ total; maior remuneração individual (Valor_Maior_Remuneracao) como proxy do CEO.
Remuneração 'excessiva' à la Core et al. (1999): resíduo de uma regressão do nível de remuneração em tamanho, Q e desempenho.
Sensibilidade ao desempenho (Jensen & Murphy, 1990): Δremuneração sobre Δriqueza do acionista.
Para golden parachute, usar Cessacao_Cargo > 0.

**Fonte dos dados.** Para a remuneração realizada em t−1, usar o FRE t: dados/raw/fre_cia_aberta_{t}.zip, arquivos remuneracao_total_orgao, remuneracao_variavel, remuneracao_acao e remuneracao_maxima_minima_media. O FRE do ano Y traz Y−3 a Y−1 realizados e Y previsto: o FRE 2023 tem exercícios 2020–2023. Usar FRE t−1 daria só a previsão de t−1.

**Cobertura.** Diretoria com total > 0 em t−1: 1.060/1.105 (95,9%); SEMCTRL 221/222 (99,5%); com controlador 839/883 (95,0%).
Maior remuneração individual > 0: 1.048/1.105 (94,8%).
Medianas, SEMCTRL × com controlador: total da diretoria R$ 15,3 mi × R$ 9,6 mi; maior remuneração R$ 5,5 mi × R$ 2,8 mi; parcela variável 27,5% × 29,2%; parcela em ações 25,3% × 0%.
Entre as 1.087 empresas-ano com linha da diretoria: alguma remuneração em ações 75,2% × 46,2%; cessação do cargo > 0 19,8% × 8,1%.

**Referências.** Jensen, M. C., & Murphy, K. J. (1990). Performance pay and top-management incentives. Journal of Political Economy, 98(2), 225–264. https://doi.org/10.1086/261677. Achado: a riqueza do CEO varia US$ 3,25 para cada US$ 1.000 de variação na riqueza do acionista (resumo, p. 225).

Mehran, H. (1995). Executive compensation structure, ownership, and firm performance. Journal of Financial Economics, 38(2), 163–184. https://doi.org/10.1016/0304-405X(94)00809-F. Mede a parcela da remuneração baseada em ações. Achado conferido só em citação secundária: o desempenho se relaciona positivamente à participação acionária dos gestores e à parcela em ações (resumo não aberto).

Core, J. E., Holthausen, R. W., & Larcker, D. F. (1999). Corporate governance, chief executive officer compensation, and firm performance. Journal of Financial Economics, 51(3), 371–406. https://doi.org/10.1016/S0304-405X(98)00058-0. Achado: CEOs ganham mais onde a governança é menos eficaz, e o componente de remuneração explicado pela governança prevê pior desempenho (resumo, p. 371).

Bebchuk, L. A., & Fried, J. M. (2003). Executive compensation as an agency problem. Journal of Economic Perspectives, 17(3), 71–92. https://doi.org/10.1257/089533003769204362. Achado: com propriedade dispersa, o conselho não negocia em condições de mercado e os gestores influenciam a própria remuneração (hipótese do poder gerencial; resumo, p. 71).

Pinto, M. B., & Leal, R. P. C. (2013). Ownership concentration, top management and board compensation. Revista de Administração Contemporânea, 17(3), 304–324. https://doi.org/10.1590/S1415-65552013000300004. Usa os dados da CVM disponíveis desde 2010 para 315 empresas. Achado: menor concentração implica maior remuneração dos executivos, apoiando o poder gerencial nas empresas menos concentradas (resumo, p. 304).

Aguiar, A. B. de, & Pimentel, R. C. (2017). Remuneração de executivos e desempenho no mercado brasileiro: Relações contemporâneas e defasadas. Revista de Administração Contemporânea, 21(4), 545–568. https://doi.org/10.1590/1982-7849rac2017160228. Analisa 333 empresas de 2011 a 2015. Achado: relação bidirecional entre remuneração e desempenho, e aumentos de remuneração antecedem melhor desempenho (resumo, p. 545).

Ermel, M. D. A., & Do Monte, P. A. (2018). Controle acionário, remuneração de executivos e desempenho empresarial: Evidências para o mercado brasileiro. Brazilian Review of Finance, 16(3), 455–491. https://doi.org/10.12660/rbfin.v16n3.2018.55898. Cobre 2010 a 2013. Achado: empresas sem controlador remuneram mais o gestor, e o ROA não é significativo, indicando mecanismos de remuneração fracos (resumo, p. 455).

**Ressalvas.** O art. 152 da Lei 6.404 (conferido) faz a assembleia fixar o montante global ou individual, e a remuneração em ações do FRE é o valor contábil reconhecido, não o valor de incentivo (delta). Nas estatais, a parcela em ações tem mediana 0, o que limita a variação. O nível de remuneração cresce com o tamanho; é preciso controlar ln(ativo). Também é preciso checar observações com 'PROBLEMA SISTÊMICO' e divisores fracionários de membros, como o exemplo do BB no FRE 2024.

**Verificação: corrigido.** Duas medianas do grupo com controlador foram calculadas incluindo zeros, embora o próprio item trate zero como ausência. Na amostra de cobertura (total > 0, n = 1.060), a mediana do total da diretoria é R$ 15,3 mi × R$ 10,0 mi (9,97), e não R$ 9,6 mi. O 9,6 só aparece incluindo os zeros (865 empresas-ano com controlador com linha). Para a maior remuneração > 0 (n = 1.048), a mediana é R$ 5,5 mi × R$ 2,9 mi (2,93); o 2,8 inclui zeros (n = 1.071). Os demais números se reproduzem: 1.060 (221/839), 1.048, 27,5% × 29,2%, 25,3% × 0%, 75,2% × 46,2%, 19,8% × 8,1% e n = 1.087. O FRE Y traz Y−3 a Y, e o art. 152 está correto. Bebchuk & Fried (2003): o resumo da JEP na página da AEA não traz a afirmação. A frase sobre o conselho que não negocia em condições de mercado ('arm's length') na propriedade dispersa e sobre a influência dos gestores na própria remuneração está no resumo do NBER WP 9813 (2003) e no corpo do artigo; cite assim, e não como 'resumo, p. 71'. 'PROBLEMA SISTÊMICO' aparece em 0 das linhas de diretoria t−1 da amostra; o exemplo do BB (FRE 2024, exercício 2022, 31,83 membros) é de um banco fora da amostra. Os membros fracionários aparecem em 363 linhas da amostra. Os resumos de Jensen & Murphy, Core et al., Pinto & Leal, Aguiar & Pimentel e Ermel & Do Monte conferem.

### 2a. Independência do conselho de administração

**Como medir.** Proporção de conselheiros efetivos independentes no conselho. No FRE, são os códigos de Cargo_Eletivo_Ocupado que contêm 'Independente' (24, 25, 27 e 28), excluindo suplentes. Alternativa autodeclarada: item 2.2.1 do Informe do Código (maioria externa e pelo menos 1/3 de independentes), codificado Sim = 1, Parcialmente = 0,5, Não = 0.

**Fonte dos dados.** FRE t−1, última versão: fre_cia_aberta_administrador_membro_conselho_fiscal_{t−1}.csv. CGVN t (exercício t−1), item 2.2.1.

**Cobertura.** 1.105/1.105 (100%), com conselho listado em todas.
Mediana de independentes: SEMCTRL 60% (média 59,4%) × com controlador 33,3% (média 32,3%).
Item 2.2.1 respondido: 1.104/1.105. SEMCTRL: Sim 84, Parcialmente 123, Não 15. Com controlador: Sim 185, Parcialmente 479, Não 218.

**Referências.** Weisbach, M. S. (1988). Outside directors and CEO turnover. Journal of Financial Economics, 20, 431–460. https://doi.org/10.1016/0304-405X(88)90053-0. Achado conferido só em fonte secundária: em conselhos dominados por externos, a demissão do CEO é mais sensível ao mau desempenho (resumo não aberto).

Bhagat, S., & Bolton, B. (2008), ver 1a. Achado: dado mau desempenho, a troca disciplinar do gestor é mais provável com conselho independente (resumo, p. 257).

Silveira, A. D. M. da, Barros, L. A. B. de C., & Famá, R. (2003). Estrutura de governança e valor das companhias abertas brasileiras. Revista de Administração de Empresas, 43(3), 50–64. https://doi.org/10.1590/S0034-75902003000300005. Usa INDEP, tamanho e separação de cargos, de 1998 a 2000. Achado: a separação dos cargos foi a variável mais relevante (resumo, p. 50).

Black, B. S., de Carvalho, A. G., & Gorga, É. (2012). What matters and for which firms for corporate governance in emerging markets? Evidence from Brazil (and other BRIK countries). Journal of Corporate Finance, 18(4), 934–952. https://doi.org/10.1016/j.jcorpfin.2011.10.001. Achado: no Brasil, maior independência do conselho prediz Q menor (resumo, p. 934).

Black, B. S., de Carvalho, A. G., & Gorga, É. (2010). Corporate governance in Brazil. Emerging Markets Review, 11(1), 21–38. https://doi.org/10.1016/j.ememar.2009.09.004. Achado: muitos conselhos são pequenos e formados por insiders ou representantes do controlador, e mesmo grandes empresas não têm independentes (resumo, p. 21).

**Ressalvas.** A independência é autodeclarada pela companhia. Os critérios mudaram: o regulamento do Novo Mercado e o Código fixam definições próprias. A última versão do FRE t−1 pode ter sido entregue já em t, após a AGO, e refletir o conselho eleito em t. É preciso checar a data de entrega (DT_RECEB), como o repositório já faz para a propriedade. Black et al. (2012) mostram sinal negativo no Brasil: não presuma que mais independência significa menos custo de agência.

**Verificação:** confirmado. ok, com ajustes menores. 100% de cobertura; mediana 60% × 33,3%. A média do grupo com controlador dá 32,4% (chave CPF ou, na falta dele, o nome); usando só o CPF, 33,4%. SEMCTRL: 59,4%. Os códigos 24, 25, 27 e 28 conferem (28 é suplente). O item 2.2.1 tem resposta em 1.105, e não em 1.104: a empresa 82.901.000/0001-27 tem dois documentos do CGVN 2022 com a mesma versão, e o grupo com controlador fica com Parcialmente = 480. A ressalva de datas está subestimada: a última versão do FRE t−1 foi recebida em t em 1.065/1.105 empresas-ano, e a partir de maio/t em 840/1.105 (76%), isto é, normalmente depois da AGO de t. Isso é a regra, não a exceção. O repositório só alerta quando DT_RECEB > 31/12/t, então não trata esse caso. Use a versão entregue até abril/t (ou a primeira versão de t−1). Os resumos de Black et al. (2010, 2012), Silveira et al. (2003) e Bhagat & Bolton conferem; Weisbach, conforme a sinalização.

### 2b. Dualidade CEO/presidente do conselho e CEO no conselho

**Como medir.** DUAL = 1 se o mesmo CPF ocupa um cargo de presidente do conselho (códigos 20, 24 ou 30) e um de diretor-presidente (10, 13, 30, 31, 33 ou 36), ou se há o código '30 – Presidente do C.A. e Diretor Presidente'. Variante mais fraca: o CEO também é conselheiro. Checagem cruzada: item 2.3.1 do Informe ('o diretor-presidente não deve acumular o cargo de presidente do conselho').

**Fonte dos dados.** FRE t−1 administrador_membro_conselho_fiscal (Cargo_Eletivo_Ocupado e CPF); CGVN t, item 2.3.1.

**Cobertura.** CEO e presidente do conselho identificados: 943/1.105 (85,3%); SEMCTRL 196/222 (88,3%); com controlador 747/883 (84,6%).
DUAL = 1: SEMCTRL 1,0% × com controlador 6,8%. CEO no conselho (n = 1.018): 28,0% × 41,7%.
Concordância entre FRE e CGVN 2.3.1: 917/943 (97,2%). Em 20 casos o FRE indica dualidade mas o CGVN diz 'Sim'; em 5, o inverso.
CGVN 2.3.1: SEMCTRL 222 'Sim'; com controlador 841 'Sim' e 41 'Não'.

**Referências.** Brickley, J. A., Coles, J. L., & Jarrell, G. (1997). Leadership structure: Separating the CEO and chairman of the board. Journal of Corporate Finance, 3(3), 189–220. https://doi.org/10.1016/S0929-1199(96)00013-2. Achado: para a maioria das grandes empresas, os custos da separação superam os benefícios (resumo, p. 189).

Silveira, Barros & Famá (2003), ver 2a. Achado: empresas brasileiras com pessoas distintas nos dois cargos são, em média, mais valorizadas (resumo, p. 50).

Bhagat & Bolton (2008), ver 1a: a separação CEO/presidente correlaciona-se com melhor desempenho operacional (resumo, p. 257).

**Ressalvas.** A variação é pequena: só cerca de 6% das observações têm dualidade, e quase nenhuma entre as SEMCTRL. Isso dá pouco poder estatístico; o 'CEO no conselho' varia mais. Em 162 empresas-ano não identifiquei o CEO ou o presidente pelos códigos (cargo '19 – Outros Diretores' ou '39 – Outros'). Seria preciso ler Complemento_Cargo_Eletivo_Ocupado.

**Verificação:** confirmado. ok. Reproduzi 943 identificados (747/196; 84,6% e 88,3%), DUAL de 6,8% × 1,0%, CEO no conselho de 41,7% × 28,0% (n = 1.018), 162 não identificados, e os 20 e 5 casos discordantes. Mantido o documento CGVN duplicado (ver item 3), a concordância é de 918/943 (97,3%) e há 842 'Sim' no grupo com controlador. Ajuste: 'cerca de 6% das observações' é impreciso. São 53 casos de dualidade, 4,8% das 1.105 (5,6% dos 943 identificados). O resumo de Brickley et al. confere.

### 2c. Tamanho do conselho

**Como medir.** Número de conselheiros efetivos distintos (CPF), ou seu logaritmo. Pela literatura, o efeito pode ser não linear e depender da complexidade da empresa (Coles et al., 2008); convém incluir um termo quadrático ou interagir com o tamanho da empresa.

**Fonte dos dados.** FRE t−1 administrador_membro_conselho_fiscal, Orgao_Administracao contendo 'Conselho de Administração', sem suplentes.

**Cobertura.** 1.105/1.105 (100%). Mediana 7 nos dois grupos; média SEMCTRL 7,14 × com controlador 6,83.

**Referências.** Yermack, D. (1996). Higher market valuation of companies with a small board of directors. Journal of Financial Economics, 40(2), 185–211. https://doi.org/10.1016/0304-405X(95)00844-5. Achado: relação inversa entre tamanho do conselho e Q em 452 grandes empresas dos EUA, de 1984 a 1991 (resumo, p. 185).

Coles, J. L., Daniel, N. D., & Naveen, L. (2008). Boards: Does one size fit all? Journal of Financial Economics, 87(2), 329–356. https://doi.org/10.1016/j.jfineco.2006.08.008. Achado: o Q cresce com o tamanho do conselho nas empresas complexas e cai nas simples (resumo em índice de busca).

Andrade, L. P. de, Salazar, G. T., Calegário, C. L. L., & Silva, S. S. (2009). Governança corporativa: Uma análise da relação do conselho de administração com o valor de mercado e desempenho das empresas brasileiras. RAM. Revista de Administração Mackenzie, 10(4), 4–31. https://doi.org/10.1590/S1678-69712009000400002. Achado: no Brasil, o número de conselheiros relaciona-se positivamente com o valor de mercado e com o desempenho (resumo, p. 4).

**Ressalvas.** O tamanho mede tanto a capacidade de monitorar quanto de aconselhar, e é fortemente correlacionado com o tamanho da empresa. Os sinais na literatura são opostos (EUA negativo, Brasil positivo em Andrade et al., 2009). É um indicador fraco de Tipo I isoladamente.

**Verificação: corrigido.** As médias resultam de um erro de contagem. O script conta CPFs distintos e junta numa pessoa só todos os conselheiros sem CPF (estrangeiros); 181 empresas-ano têm membro sem CPF válido, e existe também '000.000.000-00'. Com a chave CPF, ou o nome quando falta o CPF, a mediana é 7 × 7 e a média 7,17 (SEMCTRL) × 7,02 (com controlador), e não 7,14 × 6,83. Contando só CPFs válidos: 7,06 × 6,67, com mediana 7 × 6. As referências conferem: Yermack (452 empresas, 1984–1991, relação inversa), Andrade et al. (relação positiva) e Coles et al. (pelo conteúdo conhecido).

### 2d. Comitê de auditoria (e conselho fiscal)

**Como medir.** Dummy de existência de comitê de auditoria, pelos membros com Tipo_Comite = 'Comitê de Auditoria' no FRE. Variante: proporção de independentes no comitê, retirada do texto de Experiencia_Profissional. Item 4.1.1 do Informe (comitê estatutário com maioria independente). Conselho fiscal instalado: membros com Orgao_Administracao = 'Conselho Fiscal'.

**Fonte dos dados.** FRE t−1: membro_comite e administrador_membro_conselho_fiscal. CGVN t, item 4.1.1.

**Cobertura.** Comitê de auditoria no FRE: 694/1.105 (62,8%); SEMCTRL 165/222 (74,3%) × com controlador 529/883 (59,9%). Por ano: 45,3% (2020), 55,2%, 64,7%, 68,8%, 75,8% (2024).
Conselho fiscal listado: 701/1.105 (63,4%); SEMCTRL 60,4% × com controlador 64,2%.
CGVN 4.1.1 respondido: 1.104/1.105.

**Referências.** Klein, A. (2002). Audit committee, board of director characteristics, and earnings management. Journal of Accounting and Economics, 33(3), 375–400. https://doi.org/10.1016/S0165-4101(02)00059-9. Mede accruals anormais. Achado conferido só em fonte secundária: relação negativa entre independência do comitê de auditoria e gerenciamento de resultados (resumo não aberto).

Baioco, V. G., & Almeida, J. E. F. de. (2017). Effects of the audit committee and the fiscal council on earnings quality in Brazil. Revista Contabilidade & Finanças, 28(74), 229–248. https://doi.org/10.1590/1808-057x201703250. Usa dados do Formulário de Referência de 2010 a 2013. Achado: o comitê de auditoria aumenta a relevância do lucro, e o conselho fiscal permanente, a do patrimônio líquido e o conservadorismo (resumo, p. 229).

Black et al. (2010), ver 2a. Achado: comitês de auditoria são incomuns no Brasil e muitas empresas usam o conselho fiscal como substituto (resumo, p. 21).

**Ressalvas.** A existência cresce muito no tempo (de 45% a 76%), então é indispensável efeito fixo de ano. O FRE não distingue de forma padronizada o comitê estatutário do não estatutário. O conselho fiscal é instalado a pedido de acionistas e é mais um instrumento do Tipo II.

**Verificação:** confirmado. ok. Reproduzi: comitê de auditoria em 694 (165 × 529; 74,3% × 59,9%); por ano, 45,3 / 55,2 / 64,7 / 68,8 / 75,8; conselho fiscal em 701 (60,4% × 64,2%). O item 4.1.1 tem resposta em 1.105 se o documento duplicado for mantido. Baioco & Almeida: o resumo atribui a relevância do PL à presença do conselho fiscal, e não especificamente ao permanente; o conservadorismo, sim, aparece nas empresas com conselho fiscal permanente. Klein: o resumo da versão de trabalho (SSRN 246674) confirma a relação negativa (não linear) entre a independência do comitê e o gerenciamento de resultados.

### 3a. Índice de despesas: despesas gerais e administrativas (ou SG&A) ÷ receita

**Como medir.** Ang, Cole & Lin (2000): despesas operacionais ÷ vendas, comparadas a uma empresa de custo de agência zero, gerida pelo único dono. Com dados da CVM: |DRE 3.04.02 Despesas Gerais e Administrativas| ÷ DRE 3.01 Receita, ou (3.04.01 + 3.04.02) ÷ 3.01 para SG&A. Use a DFP de t, consolidada se houver, senão a individual, e mediana ou desvio em relação ao setor-ano.

**Fonte dos dados.** dados/raw/dfp_cia_aberta_{t}.zip: DRE_con e DRE_ind, ORDEM_EXERC = 'ÚLTIMO'.

**Cobertura.** Conta 3.04.02 não nula: 1.096/1.105 (99,2%); SEMCTRL 222/222; com controlador 874/883. O rótulo da 3.04.02 contém 'administrativ' em 1.105/1.105.
Mediana de G&A/receita: SEMCTRL 10,4% × com controlador 6,9%.

**Referências.** Ang, J. S., Cole, R. A., & Lin, J. W. (2000). Agency costs and ownership structure. The Journal of Finance, 55(1), 81–106. https://doi.org/10.1111/0022-1082.00201. Achado: custos de agência maiores quando um gestor externo administra a empresa, decrescentes com a participação do gestor e crescentes com o número de acionistas não gestores (resumo, p. 81).

Singh, M., & Davidson, W. N., III. (2003). Agency costs, ownership structure and corporate governance mechanisms. Journal of Banking & Finance, 27(5), 793–816. https://doi.org/10.1016/S0378-4266(01)00260-6. Achado: em grandes empresas, a participação dos gestores melhora o giro, mas não inibe despesas discricionárias excessivas (resumo, p. 793).

Lerner, A. F., & Victor, F. G. (2019). Análise da influência do fluxo de caixa livre nos custos de agência em companhias abertas brasileiras. Revista de Administração, Contabilidade e Economia da Fundace, 10(3), 80–101. https://doi.org/10.13059/racef.v10i3.660. Usa despesas operacionais/RL, despesas administrativas/RL e RL/ativo (ACL; Singh & Davidson), com dados da B3 de 2009 a 2017. Achado: resultados variam conforme a proxy, e a regressão quantílica indica problemas de agência nos quantis superiores (resumo).

Delgado, R. P., & Barbedo, C. H. da S. (2019). Custos de agência e estrutura de controle em empresas petrolíferas. Revista de Administração Contemporânea, 23(4), 476–498. https://doi.org/10.1590/1982-7849rac2019180068. Usa índice de gastos discricionários e giro, para petrolíferas listadas nos EUA. Achado: as estatais têm maior custo de agência pelo giro; o índice de gastos aponta o mesmo sentido, mas sem significância (resumo, p. 476).

**Ressalvas.** A medida depende muito do setor (varejo e serviços × utilities); comparar apenas dentro do setor-ano. ACL usam pequenas empresas com uma referência sem custo de agência, que não existe entre companhias abertas. A classificação das contas 3.04.01 e 3.04.02 varia entre empresas. Para holdings e empresas sem receita relevante, o índice explode.

**Verificação:** confirmado. ok, com ajuste de contagem. A conta 3.04.02 não nula aparece em 1.098 (com controlador: 876), e não em 1.096/874. A diferença vem de um erro de extração: o script pega o consolidado antes do individual, ignorando dfp_tipo. Na TIM 2024 (02.421.421/0001-11) e em 02.998.301/0001-81 2024, o arquivo consolidado vem zerado. As medianas se reproduzem (10,4% × 6,9%), e o rótulo é 'Despesas Gerais e Administrativas' em 1.105. Há 14 empresas-ano com G&A/receita > 1, o que reforça a ressalva sobre holdings. Lerner & Victor: as páginas 80–101 conferem no PDF. Os dados vêm da Economática, com frequência trimestral (a amostra é de empresas da B3; não são 'dados da B3'). O IDA é atribuído a Crutchley & Hansen (1989) e a Singh & Davidson. Os resumos de ACL, Delgado & Barbedo e Singh & Davidson (por índice) conferem.

### 3b. Giro do ativo (receita ÷ ativo total)

**Como medir.** DRE 3.01 ÷ BPA 1 (ativo de t ou médio de t e t−1). Giro menor indica pior uso dos ativos, isto é, maior custo de agência (ACL, 2000; Singh & Davidson, 2003). Use o desvio em relação à mediana do setor-ano.

**Fonte dos dados.** DFP t, DRE e BPA (ou as colunas receita e ativo_total já presentes em amostra_regressao.csv).

**Cobertura.** Receita > 0 e ativo > 0: 1.101/1.105 (99,6%); SEMCTRL 222/222; com controlador 879/883.
Mediana do giro: SEMCTRL 0,50 × com controlador 0,55.

**Referências.** Ang, Cole & Lin (2000), ver 3a: o giro é a segunda medida do artigo, e os achados do resumo valem para ambas (p. 81).

Singh & Davidson (2003), ver 3a: a participação dos gestores relaciona-se positivamente ao giro (resumo, p. 793).

Delgado & Barbedo (2019), ver 3a: as estatais têm giro pior (resumo, p. 476).

**Ressalvas.** O giro é fortemente determinado pela intensidade de capital do setor (energia e saneamento têm giro baixo por natureza). Como o Q também usa o ativo no denominador, a relação mecânica entre giro e Q exige cuidado ao usá-lo como mediador.

**Verificação:** confirmado. ok, com ajuste de contagem. Receita > 0 e ativo > 0 em 1.104/1.105 (com controlador: 882/883). Só Monteiro Aranha 2022 tem receita zero. O valor 1.101/879 vem do mesmo erro de extração do item 7 (TIM 2024 e 02.998.301/0001-81 em 2023 e 2024). As medianas se reproduzem: 0,50 × 0,55 (0,504 × 0,546).

### 3c. Fluxo de caixa livre combinado com baixas oportunidades de crescimento (hipótese de Jensen)

**Como medir.** Jensen (1986, p. 323): o fluxo de caixa livre é o caixa que excede o necessário para financiar todos os projetos de VPL positivo. Duas operacionalizações:
(i) Lehn & Poulsen (1989): lucro operacional antes da depreciação − IR − juros − dividendos, ÷ ativo;
(ii) DFC: 6.01 (caixa operacional) − capex (linhas de 6.02 com 'imobilizado' ou 'intangível'), ÷ ativo.
Interação à la Lang, Stulz & Walkling (1991): dummy FCF acima da mediana × Q < 1 (ou crescimento da receita abaixo da mediana).

**Fonte dos dados.** DFP t: DFC_MI (DFC_MD em 9 casos), contas 6.01 e 6.02.xx; DVA 7.04.01 (depreciação) para a versão Lehn & Poulsen; DRE.

**Cobertura.** Conta 6.01 presente: 1.105/1.105 (DFC MI 1.096, MD 9). Linha de capex identificada por texto em 6.02: 962/1.105 (87,1%); SEMCTRL 204/222 (91,9%); com controlador 758/883 (85,8%). Depreciação na DVA 7.04.01: 1.098/1.105 (99,4%).

**Referências.** Jensen, M. C. (1986). Agency costs of free cash flow, corporate finance, and takeovers. The American Economic Review, 76(2), 323–329. Sem DOI; metadados conferidos no IDEAS/RePEc e no link JSTOR. Teoria: gestores com fluxo de caixa livre tendem a investir abaixo do custo de capital, e a dívida e os pagamentos aos acionistas reduzem esse custo.

Lehn, K., & Poulsen, A. (1989). Free cash flow and stockholder gains in going private transactions. The Journal of Finance, 44(3), 771–787. https://doi.org/10.1111/j.1540-6261.1989.tb04390.x. Achado: o fluxo de caixa não distribuído explica a decisão de fechar o capital e o prêmio pago, sobretudo quando os gestores tinham pouca participação (resumo, p. 771).

Lang, L. H. P., Stulz, R. M., & Walkling, R. A. (1991). A test of the free cash flow hypothesis: The case of bidder returns. Journal of Financial Economics, 29(2), 315–335. https://doi.org/10.1016/0304-405X(91)90005-5. Achado conferido só em fonte secundária: em adquirentes com Q < 1, mais fluxo de caixa associa-se a retornos menores na aquisição.

Lerner & Victor (2019), ver 3a: no Brasil, a teoria do fluxo de caixa livre não é rejeitada nos quantis superiores dos custos de agência (resumo).

**Ressalvas.** Os descritores de capex na DFC são texto livre: é preciso auditar a regex, e 143 empresas-ano ficaram sem linha identificada. Em utilities, o investimento em infraestrutura de concessão pode aparecer como ativo de contrato ou intangível, fora do imobilizado. Usar Q < 1 cria colinearidade com a variável dependente; prefira o crescimento da receita como medida de oportunidades.

**Verificação: corrigido.** (1) O número 962/1.105 só se reproduz com a regex efetiva do script, que exige um verbo (aquisi|adiç|compra|investimento|pagamento|aplica) além de imobiliz|intang. A regra descrita no item não é essa. Aplicada a regra literal ('imobilizado' ou 'intangível' em 6.02), há 1.079 empresas-ano, mas entram linhas de venda ('recebimento pela venda de imobilizado', 'alienação', 'baixa'). Excluindo venda|alien|receb|baixa|resgat, a cobertura é de 1.066/1.105 (96,5%): SEMCTRL 210/222 (94,6%) × com controlador 856/883 (96,9%). A ordem entre os grupos se inverte. As '143 sem linha' são um artefato: muitas trazem 'Imobilizado', 'Intangível', 'No imobilizado' ou 'Acréscimo de imobilizado'. (2) DFC: MI 1.094 e MD 11, e não 1.096/9. O script pegou um documento MI de outra data para 37.663.076/0001-07 em 2021–2022, porque não filtra DT_REFER. (3) A conta DVA 7.04.01 está presente em 1.105 e é não nula em 1.100; o 1.098 vem do erro de extração. (4) Lehn & Poulsen: a definição do numerador confere via Lie (2000, RFS 13(1)), que a adota 'seguindo Lehn e Poulsen'. Não consegui confirmar no artigo original o denominador '÷ ativo', e fontes secundárias indicam o valor de mercado do PL. Atribua a escala pelo ativo a LSW (1991) ou a Lie (2000), ou confira no original. (5) Lerner & Victor: a não rejeição da hipótese de Jensen está na conclusão, não no resumo. O resto confere: Jensen (1986) p. 323 e o resumo de Lehn & Poulsen.

### 3d. Caixa excessivo (e valor do caixa)

**Como medir.** Nível: (caixa e equivalentes 1.01.01 + aplicações financeiras 1.01.02) ÷ ativo, ou ÷ ativo líquido de caixa.
Excesso: resíduo de um modelo de determinantes (Opler et al., 1999: tamanho, Q, fluxo de caixa, capital de giro, capex, alavancagem, risco, dividendos).
Valor do caixa (Dittmar & Mahrt-Smith, 2007): regressão de Q ou de retorno sobre o caixa e caixa × governança. Aplicado ao TCC: caixa × SEMCTRL.

**Fonte dos dados.** DFP t: BPA 1.01.01, 1.01.02 e 1.

**Cobertura.** Conta 1.01.01 presente: 1.105/1.105 (100%). Mediana de caixa e aplicações ÷ ativo: SEMCTRL 14,1% × com controlador 12,3%.

**Referências.** Opler, T., Pinkowitz, L., Stulz, R., & Williamson, R. (1999). The determinants and implications of corporate cash holdings. Journal of Financial Economics, 52(1), 3–46. https://doi.org/10.1016/S0304-405X(99)00003-3. Achado: mais caixa em empresas com fortes oportunidades de crescimento e fluxos arriscados; o efeito de curto prazo do excesso de caixa sobre investimento e payout é pequeno (resumo, p. 3).

Dittmar, A., Mahrt-Smith, J., & Servaes, H. (2003). International corporate governance and corporate cash holdings. Journal of Financial and Quantitative Analysis, 38(1), 111–133. https://doi.org/10.2307/4126766. Achado: em países com fraca proteção ao acionista, as empresas têm até o dobro de caixa (resumo, p. 111).

Dittmar, A., & Mahrt-Smith, J. (2007). Corporate governance and the value of cash holdings. Journal of Financial Economics, 83(3), 599–634. https://doi.org/10.1016/j.jfineco.2005.12.006. Achado: o caixa vale mais em empresas bem governadas (resumo conferido em índice de busca).

Harford, J., Mansi, S. A., & Maxwell, W. F. (2008). Corporate governance and firm cash holdings in the US. Journal of Financial Economics, 87(3), 535–555. https://doi.org/10.1016/j.jfineco.2007.04.002. Achado: nos EUA, empresas com governança fraca têm menos caixa porque gastam rápido em aquisições e capex (resumo).

Kalcheva, I., & Lins, K. V. (2007). International evidence on cash holdings and expected managerial agency problems. The Review of Financial Studies, 20(4), 1087–1112. https://doi.org/10.1093/rfs/hhm023. Achado: com proteção externa fraca, o valor da empresa é menor quando gestores controladores retêm mais caixa (resumo).

**Ressalvas.** O sinal esperado é ambíguo: acúmulo (Dittmar et al., 2003) ou gasto (Harford et al., 2008). Prefira testar o valor do caixa por grupo em vez do nível. A conta 1.01.02 inclui aplicações de longo prazo classificadas como circulantes de forma heterogênea.

**Verificação:** confirmado. ok. A conta 1.01.01 está presente em 1.105/1.105, e a 1.01.02 também. Mediana de (1.01.01 + 1.01.02) ÷ ativo: 14,1% × 12,3%. Os resumos conferem: Opler et al. (IDEAS), Harford et al. (IDEAS), Kalcheva & Lins (OpenAlex) e Dittmar et al. (2003), com 'até o dobro de caixa' em 45 países (por índice). Dittmar & Mahrt-Smith (2007), conforme a sinalização.

### 3e. Sobreinvestimento (Richardson, 2006)

**Como medir.** I_NOVO = capex + aquisições − venda de ativos − depreciação (manutenção), ÷ ativo. Estime I_NOVO,t = f(Q ou crescimento, alavancagem, caixa, idade, tamanho, retorno e I_NOVO,t−1) por setor-ano. O sobreinvestimento é o resíduo positivo; FCF = CFO − manutenção − investimento esperado. Teste se o resíduo cresce com o FCF e se isso é mais forte nas SEMCTRL.

**Fonte dos dados.** DFP t e t−1: DFC 6.02.xx (capex, aquisições e vendas, por texto), DVA 7.04.01 (depreciação), BPA e DRE. Q e crescimento da amostra.

**Cobertura.** Limitada pelo capex: 962/1.105 (87,1%); depreciação 1.098/1.105 (99,4%). Aquisições e vendas de ativos não foram mapeadas (texto livre); a cobertura delas não foi calculada.

**Referências.** Richardson, S. (2006). Over-investment of free cash flow. Review of Accounting Studies, 11(2–3), 159–189. https://doi.org/10.1007/s11142-006-9012-1. Achado: o sobreinvestimento concentra-se nas empresas com mais fluxo de caixa livre, e acionistas ativistas parecem mitigá-lo (resumo, p. 159).

**Ressalvas.** É a medida mais trabalhosa e ruidosa: o modelo de investimento esperado em uma amostra de cerca de 270 empresas gera resíduos instáveis. Exige t−1, o que a DFP de t fornece na coluna PENÚLTIMO. Recomendo só como robustez.

**Verificação: corrigido.** A cobertura herda o erro do capex do item 9. Com a regex de aquisições de imobilizado ou intangível sem linhas de venda, a cobertura é de cerca de 1.066/1.105 (96,5%), e não 962 (87,1%). A depreciação é não nula em 1.100 (presente em 1.105). Para aquisições e vendas, use as regras separadas e audite. Em Richardson (2006), o I_TOTAL inclui P&D, que a fórmula proposta omite (no Brasil, o desenvolvimento costuma ser capitalizado no intangível; mencione isso). Os metadados da referência conferem (RAST 11(2–3), 159–189).

### 3f. Payout de dividendos (dividendos + JCP pagos ÷ lucro ou ÷ ativo)

**Como medir.** Dividendos e JCP pagos (DFC 6.03.xx com 'dividend' ou 'juros sobre capital') ÷ lucro líquido ou ÷ ativo. Mais adequado ao Brasil (Vancin & Procianoy, 2016): payout acima do mínimo obrigatório, isto é, dummy ou montante que excede o dividendo obrigatório estatutário (art. 202 da Lei 6.404). Hipóteses: payout como saída para disciplinar o gestor (Easterbrook, 1984; Rozeff, 1982) ou como resultado da proteção ao minoritário (La Porta et al., 2000).

**Fonte dos dados.** DFP t: DFC_MI 6.03.xx, DRE 3.11, DMPL; o estatuto, para o percentual obrigatório (não está em dados/raw).

**Cobertura.** Linha de dividendos ou JCP pagos na DFC: 977/1.105 (88,4%); SEMCTRL 186/222 (83,8%); com controlador 791/883 (89,6%). A ausência de linha pode significar não pagamento, não falta de dado.

**Referências.** Rozeff, M. S. (1982). Growth, beta and agency costs as determinants of dividend payout ratios. Journal of Financial Research, 5(3), 249–259. https://doi.org/10.1111/j.1475-6803.1982.tb00299.x. Achado: o payout cai com a fração detida por insiders e cresce com o número de acionistas, como previsto (resumo, p. 249).

Easterbrook, F. H. (1984). Two agency-cost explanations of dividends. The American Economic Review, 74(4), 650–659. Sem DOI; metadados conferidos no IDEAS/RePEc e no link JSTOR. Teoria: dividendos forçam idas ao mercado, que monitoram o gestor.

La Porta, R., Lopez-de-Silanes, F., Shleifer, A., & Vishny, R. W. (2000). Agency problems and dividend policies around the world. The Journal of Finance, 55(1), 1–33. https://doi.org/10.1111/0022-1082.00199. Achado: em cerca de 4.000 empresas de 33 países, os dados apoiam o 'outcome model', em que mais direitos do minoritário levam a mais dividendos (resumo, p. 1).

Vancin, D. F., & Procianoy, J. L. (2016). Os fatores determinantes do pagamento de dividendos: O efeito do obrigatório mínimo legal e contratual nas empresas brasileiras. Brazilian Review of Finance, 14(1), 89–123. https://doi.org/10.12660/rbfin.v14n1.2016.53448. Achado: quem paga só o mínimo obrigatório apenas cumpre a lei, e misturá-los com quem paga acima enviesa os determinantes (resumo, p. 89).

**Ressalvas.** O dividendo obrigatório (art. 202 da Lei 6.404, conferido: na omissão do estatuto, metade do lucro ajustado; ao introduzir a regra, mínimo de 25%) e o JCP, que tem incentivo fiscal, tornam o payout bruto um indicador fraco de disciplina do gestor no Brasil. Use o payout acima do mínimo.

**Verificação:** confirmado. ok quanto ao número: 977/1.105 (186/791; 83,8% × 89,6%) se reproduz com a regex. Ressalva importante: 174 dessas empresas-ano têm a linha com valor zero. Com valor pago diferente de zero, são 803/1.105 (72,7%): SEMCTRL 126/222 (56,8%) × com controlador 677/883 (76,7%). A regex também capta 'dividendos pagos a acionistas não controladores' (pagos por controladas) e algumas linhas de 'dividendos recebidos'; é preciso excluí-las. O art. 202 (metade do lucro ajustado; mínimo de 25% ao introduzir a regra, §2º) confere, e os resumos de Rozeff, LLSV (2000) e Vancin & Procianoy também.

### 4. Índices de entrincheiramento (G e E) e sua tradução para o Brasil: poison pill estatutária, cláusula pétrea e indenização por desligamento

**Como medir.** EUA: G = soma de 24 provisões do IRRC (Gompers et al., 2003); E = 6 provisões (Bebchuk et al., 2009: staggered board, limites a emendas de bylaws, poison pill, golden parachute e supermaioria para fusões e para emendas ao estatuto).
No Brasil, várias provisões não existem ou não têm o mesmo efeito: o conselho é destituível a qualquer tempo, o mandato é de no máximo 3 anos (art. 140) e há voto múltiplo a pedido de 10% (art. 141); ambos conferidos na Lei 6.404.
Versão brasileira possível de um índice E (0 a 3):
(i) poison pill de OPA por atingimento de participação relevante;
(ii) cláusula pétrea;
(iii) indenização por cessação do cargo > 0 (FRE).
Proxy pelo Informe do Código: responder os itens 1.4.1 a 1.4.3 (em vez de 'Não se Aplica') indica que há medida de defesa; 1.4.2 = 'Não' indica cláusula pétrea. O índice amplo brasileiro (BCGI) de Black et al. (2012, 2014) é a alternativa já validada.

**Fonte dos dados.** CGVN t, itens 1.4.1, 1.4.2 e 1.4.3; FRE t remuneracao_total_orgao (Cessacao_Cargo); estatutos sociais (IPE/CVM, não estão em dados/raw) para validar.

**Cobertura.** Item 1.4.2 respondido (Sim, Não ou Parcialmente): 560/1.105 (50,7%); SEMCTRL 135/222 (60,8%) × com controlador 425/883 (48,1%). 'Não se Aplica': 544 (49,2%); SEMCTRL 87 (39,2%) × com controlador 457 (51,8%). 1.4.2 = 'Não' (há cláusula pétrea): SEMCTRL 19 × com controlador 35.
Item 1.4.3 respondido: 525/1.105 (47,5%); SEMCTRL 145 (65,3%) × com controlador 380 (43,0%).
Cessação do cargo > 0 na diretoria (n = 1.087): SEMCTRL 19,8% × com controlador 8,1%.

**Referências.** Gompers, P., Ishii, J., & Metrick, A. (2003). Corporate governance and equity prices. The Quarterly Journal of Economics, 118(1), 107–155. https://doi.org/10.1162/00335530360535162. Páginas conforme o NBER; o Crossref registra 107–156. Achado: comprar o decil de direitos mais fortes e vender o de mais fracos rendeu 8,5% ao ano de retorno anormal nos anos 1990 (resumo, p. 107).

Bebchuk, L., Cohen, A., & Ferrell, A. (2009). What matters in corporate governance? The Review of Financial Studies, 22(2), 783–827. https://doi.org/10.1093/rfs/hhn099. Publicação online em 2008. Achado: aumentos do índice E de 6 provisões associam-se monotonicamente a menor valor, e as outras 18 provisões não importam (resumo, p. 783).

Bhagat & Bolton (2008), ver 1a. Achado: G e E correlacionam-se com desempenho operacional, mas não com retorno futuro (resumo, p. 257).

Black, Carvalho & Gorga (2012), ver 2a. Achado: o índice brasileiro e os subíndices de estrutura de propriedade, procedimentos do conselho e direitos do minoritário predizem Q maior (resumo, p. 934).

Black, B. S., de Carvalho, A. G., & Sampaio, J. O. (2014). The evolution of corporate governance in Brazil. Emerging Markets Review, 20, 176–195. https://doi.org/10.1016/j.ememar.2014.04.004. Achado: só os elementos exigidos pelo Novo Mercado e pelo Nível 2 predizem maior valor (resumo, p. 176).

Gorga, É. (2009). Changing the paradigm of stock ownership from concentrated towards dispersed ownership: Evidence from Brazil and consequences for emerging countries. Northwestern Journal of International Law & Business, 29(2), 439–551. https://scholarlycommons.law.northwestern.edu/njilb/vol29/iss2/14. A página final, 551, NÃO FOI VERIFICADA (veio de índice secundário); a primeira, 439, foi conferida no repositório. Achado: a dispersão concentra-se no Novo Mercado, e cresce a adoção de defesas anti-takeover nos estatutos (resumo).

Ambrozini, M. A., Pimenta Junior, T., & Gaio, L. E. (2015). As pílulas de veneno: Cláusulas em estatutos sociais de empresas para dificultar o takeover hostil. Revista de Administração IMED, 5(1), 59–69. https://doi.org/10.18256/2237-7956/raimed.v5n1p59-69. Achado: em 51 empresas do Novo Mercado, os gatilhos são baixos, os prêmios altos e as cláusulas pétreas dificultam a remoção (resumo no Dialnet).

Azevedo, Y. G. P., Gomes, H. B., & Nakao, S. H. (2021). Poison pills e governança corporativa: Um estudo no mercado acionário brasileiro. Revista de Contabilidade e Organizações, 15, Artigo e169831. https://doi.org/10.11606/issn.1982-6486.rco.2021.169831. Achado: em 217 empresas de 2010 a 2017, a adoção de poison pill está positivamente associada à listagem no Novo Mercado ou no Nível 2 (resumo).

**Ressalvas.** Inferir a existência de poison pill pela aplicabilidade dos itens 1.4.x é dedução minha, não definição do formulário; é preciso validar em uma subamostra de estatutos. Nas empresas com controlador, a poison pill protege o controlador (Tipo II); só nas SEMCTRL ela se aproxima do entrincheiramento do gestor. A indenização por cessação mede golden parachute de forma parcial: é o valor reconhecido no exercício, não a previsão contratual. G e E não são replicáveis com dados abertos da CVM.

**Verificação:** confirmado. ok. Reproduzi: 1.4.2 respondido em 560 (50,7%), com 135 (60,8%) × 425 (48,1%); 'Não' em 19 × 35; 1.4.3 respondido em 525 (145 × 380); cessação do cargo 19,8% × 8,1%. Mantido o documento duplicado, 'Não se Aplica' soma 545 (49,3%), com 458 no grupo com controlador. Os arts. 140 e 141 da Lei 6.404 conferem, assim como os resumos de GIM, BCF, Black et al. (2012, 2014), Ambrozini et al. e Azevedo et al. Gorga (2009): o vol. 29(2) e a p. 439 conferem no repositório da Northwestern. O resumo citado (dispersão concentrada no Novo Mercado e adoção crescente de defesas anti-takeover nos estatutos) está na versão do repositório da Cornell e do SSRN, cujo título traz '?'. A página final diverge nas fontes secundárias: 551, segundo os autores, e 439–554 numa referência registrada no Crossref pelo artigo 10.1057/jdg.2011.6. Não imprima a página final sem conferir no HeinOnline.

---

## Dados do FRE, do VLMO e do Informe do Código

FRENTE: dados da CVM para medir o conflito Tipo I. Todos os números abaixo saem de cálculos meus nos arquivos de dados/raw e nos VLMO baixados. Os CNPJ e anos foram cruzados com resultados/amostra_regressao.csv: 1.105 empresas-ano, sendo 222 sem controlador, 824 de controle privado e 59 estatais. Usei o MESMO FRE e a MESMA versão da propriedade: o FRE t-1 em 1.101 casos e o FRE t em 4 IPOs (3 em 2021 e 1 em 2024). A versão bate em 1.105 de 1.105. Não alterei nada no repositório (git status limpo) e nenhum arquivo de saída tem nome de pessoa ou CPF.

(1) O FRE permite construir quase todas as medidas pedidas, com cobertura de 85% a 100%:
- Tamanho do CA, % de independentes e % do CA eleito pelo controlador: 100%.
- Dualidade CEO = presidente do CA: 85% pelos nomes; o código 30 está sempre definido.
- CEO no CA: 92%.
- Comitê de auditoria: 100%, como dummy.
- Remuneração variável ÷ total e em ações ÷ total da Diretoria: 95%.
- Média por diretor ÷ ativo: 95%.
- Total da Diretoria ÷ lucro: 76%, porque exige LL > 0.
- Maior remuneração individual: 94%.

(2) O portal tem o VLMO: https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/VLMO/DADOS/, com arquivos de 2018 a 2026. É mensal e consolidado por grupo de cargo: controlador, CA, Diretoria, CF e órgão estatutário. Não traz nome nem CPF. A participação de CA + Diretoria no fim de t-1 (formulário de jan/t) cobre 95% da amostra: 97% sem controlador, 94% privado e 100% estatal. A participação do controlador no VLMO fica a ±10 p.p. do CFR do TCC em 75% dos casos (572/762).

(3) Diferenças entre os grupos, que confirmam a intuição dos autores:

| Medida | Sem controlador | Controle privado | Estatal |
|---|---|---|---|
| % de independentes (média) | 59,5% | 31,8% | 40,5% |
| Dualidade | 1,0% | 6,9% | 5,9% |
| CEO no CA | 28% | 40% | 63% |
| Diretoria com remuneração em ações | 72% | 42% | 7% |
| Participação de CA + Diretoria (mediana) | 2,1% | 0,2% | 0 |
| Idem (p75) | 9,1% | 1,5% | 0 |

O alerta mais importante: 94% das empresas-ano sem controlador estão no Novo Mercado (NM). O regulamento do NM (vigente desde 02/01/2018) obriga a ter no mínimo 2 conselheiros independentes ou 20% do conselho (art. 15), proíbe acumular presidente do CA e diretor-presidente (art. 20) e exige comitê de auditoria (art. 22). A Lei 14.195/2021 proibiu a dualidade em todas as companhias abertas a partir de ago/2022. Por isso dualidade, comitê de auditoria e independência mínima quase não variam dentro do grupo sem controlador e têm muita variação regulatória no tempo:
- Comitê de auditoria no NM: 70% em t=2020 e 99% em t=2024, por causa do prazo de adaptação do art. 68.
- Dualidade: 6,0% a 6,8% em t=2020–2023 e 2,9% em t=2024.

Para o Tipo I nas empresas sem controlador, as medidas mais informativas são:
- independência acima do mínimo (p10 = 29% e p90 = 89% dentro do grupo);
- composição da remuneração (variável e em ações);
- participação dos administradores (VLMO);
- CEO no CA;
- tempo de mandato do CEO.

O desvio-padrão dentro da empresa é cerca de metade do total (ex.: % de independentes 0,12 contra 0,24; VLMO 0,05 contra 0,12), o que importa em modelos com efeito fixo. As correlações de Spearman com o IGOV vão de 0,30 a 0,49 para % de independentes, comitê de auditoria e remuneração em ações. Há sobreposição com o IGOV, mas não redundância.

Armadilhas gerais:

a) Versões do FRE:
- Cada CSV temático do FRE guarda só a ÚLTIMA versão de cada empresa (1 versão no arquivo contra cerca de 7 no índice).
- A última versão do FRE t-1 costuma chegar entre março e maio de t (769 das 1.105 em maio). Para pegar o conselho numa data específica, seria preciso o documento no RAD (LINK_DOC).

b) Mudança de layout em 2023 (FRE WEB, RCVM 80/RCVM 59):
- O DT_REFER vira 31/12 do ano de entrega (o FRE 2023 foi entregue em maio/2023 com DT_REFER 2023-12-31).
- Data_Inicio_Primeiro_Mandato só é preenchida a partir de 2023 (0% antes; 92% em 2023).
- Numero_Mandatos_Consecutivos e Percentual_Participacao_Reunioes ficam vazios a partir de 2023 (1,3% e 1%).
- As tabelas remuneracao_variavel, remuneracao_acao e acao_entregue só existem a partir do FRE 2023, ou seja, t=2024.
- politica_negociacao some: 8 linhas em 2023 e nenhum arquivo a partir de 2024.
- O índice de 2023 mistura 92 linhas 'FRE NOVO' com 5.122 'FRE WEB'.

c) Unidades:
- A remuneração vem em R$, mas há empresas em R$ mil.
- 4 empresas mudam de unidade entre FREs para o mesmo exercício (BRF, WLM, Fleury, PBG). Em 9 empresas-ano a média por diretor fica abaixo de R$ 50 mil por ano (ex.: Cia Hering 2020, PBG 2021, Natura 2024, Fleury 2024; Atom informa R$ 1 simbólico). As razões (variável/total, ações/total) não dependem da unidade.
- Diluicao_Potencial mistura % com fração: p99 de 7,0 no FRE 2023 e de 188,5 no FRE 2024.
- A composição do capital da DFP só existe a partir da DFP 2020 e às vezes vem em milhares de ações.

d) Campos vazios ou zerados:
- Percentual_Participacao_Reunioes vale 0,00 em cerca de 64% das linhas do layout antigo; trate 0 como faltante.
- A Diretoria tem remuneração total = 0 em 30 empresas-ano, 28 delas de controle privado.
- A soma dos componentes difere do total em mais de 1% em 61 de 1.051 casos.
- Há componentes negativos: a fração variável vai de -0,77 a 2,44.

e) Leitura dos arquivos:
- relacao_familiar de 2020 e de 2021 tem uma linha malformada cada, que quebra o pandas (use on_bad_lines).
- Os campos de experiência profissional passam de 131.072 caracteres e estouram o módulo csv do Python.

f) CPF: os arquivos administrador, relacao_familiar e relacao_subordinacao trazem CPF. Meus scripts usam nomes normalizados e não exportam CPF.

g) O item 8.13 (ações detidas pelos administradores, por órgão) não tem CSV nos dados abertos do FRE. Por isso o VLMO.

Scripts e saídas ficam em /tmp/claude-0/-home-user-TCC/3eef19e1-533f-5d49-9636-8de8ce555692/scratchpad/tipo1/:
- cab.py, medidas_fre.py, medidas_vlmo.py e cobertura.py;
- medidas_tipo1_empresa_ano.csv (medidas por empresa-ano, sem nomes nem CPF);
- cobertura.csv (tabela final de cobertura).

Os VLMO de 2019 a 2024 e os metadados estão em vlmo/. As fontes normativas conferidas (resol080consolid.pdf, resol044consolid.pdf, nm2017.pdf e l14195.htm) estão na mesma pasta.

Fontes conferidas:
- [Dataset VLMO da CVM](https://dados.cvm.gov.br/dataset/cia_aberta-doc-vlmo)
- [Regulamento do Novo Mercado 2017 (B3)](https://www.b3.com.br/data/files/3B/B7/44/2B/A4B2F510ACF0E0F5790D8AA8/OC-061-2017-DP-Regulamento-do-Novo%20Mercado-Anexo.pdf)
- [Lei 14.195/2021 (Planalto)](https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14195.htm)
- [RCVM 80 consolidada](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/resolucoes/anexos/001/resol080consolid.pdf)
- [RCVM 44 consolidada](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/resolucoes/anexos/001/resol044consolid.pdf)

**Comentário do verificador:** Refiz todas as contas de forma independente, com scripts em /tmp/claude-0/-home-user-TCC/3eef19e1-533f-5d49-9636-8de8ce555692/scratchpad/tipo1/verif/. O cruzamento usa CNPJ, ano do FRE e versão exata da propriedade. Quatro empresas-ano usam o FRE t: Boa Safra, Allied, Blau e Vitru 2024.

As fontes estão em ordem. Os 9 DOIs foram conferidos no Crossref, e os metadados batem. Conferi nos textos primários a RCVM 80 consolidada (itens 7.3–7.6, 8.2–8.15 e Anexo K), a ICVM 480 (itens antigos 12.x e 13.x), a RCVM 44 (art. 11), a Lei 14.195 no Planalto, o Regulamento do NM na OC 061/2017 da B3, a página do VLMO e o diretório da CVM. As colunas dos CSVs existem como descrito.

A maioria das coberturas reproduz exatamente. Há quatro problemas relevantes:
1. Falta a RCVM 168/2022, que incluiu no Anexo K da RCVM 80 os arts. 4º, 5º e 8º. A vedação da dualidade não alcança companhias com receita bruta abaixo de R$ 500 milhões. O piso de 20% de independentes vale para as listadas de categoria A. As duas regras só valem para mandatos iniciados a partir de 01/01/2023, o que afeta as ressalvas dos itens 0 e 1.
2. No item 8, os números do VLMO saem de um denominador diferente do que o COMO descreve.
3. No item 5, 'ações entregues' mede só a existência de linha, não a entrega efetiva de ações.
4. Algumas contagens auxiliares estão erradas ou subdimensionadas: código 29, soma dos componentes ≠ total, total ÷ LL com totais zero, mudanças de unidade e zeros de presença.

### % de conselheiros independentes no CA (e independência acima do mínimo do Novo Mercado)

**Como medir.** fre_cia_aberta_administrador_membro_conselho_fiscal_AAAA.csv, filtrado por CNPJ e pela versão usada para a propriedade (fre_versao). CA = Orgao_Administracao em {'Pertence apenas ao Conselho de Administração', 'Pertence à Diretoria e ao Conselho de Administração'}, excluídos os suplentes (códigos 23, 28, 36, 37 e 38 de Cargo_Eletivo_Ocupado). Independentes = códigos 24 (Presidente do CA Independente), 25 (Vice-Presidente Independente) e 27 (Conselho de Adm. Independente, efetivo). Contar pessoas distintas pelo nome normalizado, sem CPF. CA_INDEP_PCT = independentes ÷ tamanho do CA. Variante útil para as empresas sem controlador: excesso sobre o mínimo do NM, ou seja, independentes − max(2; ceil(0,2 × tamanho do CA)).

**Fonte dos dados.** FRE (dados abertos CVM), item 7.3 do layout novo (RCVM 80, Anexo C) e 12.5/12.6 do layout antigo; não há coluna própria de independência nos CSVs, só o código do cargo.

**Cobertura.** 1.105/1.105 (100%): sem controlador 222/222, privado 824/824, estatal 59/59. Média: sem controlador 59,5% (p10 = 29%, p90 = 89%); privado 31,8%; estatal 40,5%. Validação: 93,7% das empresas-ano do Novo Mercado cumprem max(2; 20%) pelo código do cargo; fora do NM, a média é 21,1%.

**Referências.** RCVM 80/2022, Anexo C, item 7.3, alínea j ('se é membro independente', redação da RCVM 168/2022), conferido no PDF consolidado (conteudo.cvm.gov.br/.../resol080consolid.pdf). Regulamento do Novo Mercado (B3, vigente desde 02/01/2018), arts. 15 e 16, conferido no PDF da B3 (OC 061/2017-DP, anexo). Lei 14.195/2021, que dá nova redação ao art. 140, §2º, da Lei 6.404 (participação obrigatória de conselheiros independentes 'nos termos e nos prazos definidos pela CVM'), conferida no Planalto. Hermalin, B. E., & Weisbach, M. S. (1991). The effects of board composition and direct incentives on firm performance. Financial Management, 20(4), 101 (página inicial). DOI 10.2307/3665716 (Crossref). Black, B. S., de Carvalho, A. G., & Gorga, É. (2012). What matters and for which firms for corporate governance in emerging markets? Evidence from Brazil (and other BRIK countries). Journal of Corporate Finance, 18(4), 934–952. DOI 10.1016/j.jcorpfin.2011.10.001 (Crossref).

**Ressalvas.** A independência é autodeclarada pela companhia, pelo código do cargo. O código 29 (Outros Conselheiros) tem 12 linhas com 'independente' no complemento (FRE 2022) que não entram. No NM existe um piso regulatório, e a variação dentro do grupo sem controlador está acima do piso. Correlação de Spearman com o IGOV = 0,37 (o IGOV já contém item sobre independentes). O desvio-padrão dentro da empresa é 0,12, contra 0,24 no total.

**Verificação: corrigido.** Os números conferem. Recalculei com a versão do FRE usada para a propriedade (4 empresas-ano usam o FRE t por IPO, entre elas a Vitru em 2024): 1.105/1.105; média sem controlador 59,5% (p10 28,6%, p90 88,9%), privado 31,8%, estatal 40,5%; 93,7% do NM cumprem max(2; 20%); média fora do NM 21,1%; Spearman com o IGOV 0,372; DP within 0,122 contra 0,244 no total. Códigos 23/28/36/37/38, 24/25/27 e a ausência de coluna própria de independência conferem. Crossref confere os metadados de Hermalin & Weisbach (FM 20(4), 101; intervalo completo 101–112) e de Black, de Carvalho & Gorga (JCF 18(4), 934–952). NM arts. 15 e 16, RCVM 80 Anexo C 7.3.j (redação da RCVM 168) e Lei 14.195 (art. 140, §2º) também conferem. Há dois erros. (1) A ressalva do código 29 está subdimensionada: as 12 linhas são do arquivo FRE 2022 inteiro (só 2 estão na amostra). Na amostra, são 36 linhas de código 29 com 'independente' no complemento, em 15 empresas-ano, nos FRE 2019–2022 (5, 9, 20 e 2). Nos arquivos inteiros são 11, 17, 41 e 12. São quase todas empresas do NM (Vulcabras, Clear Sale, Petrorecôncavo, HBR, Azzas, Três Tentos, Bemobi, Zamp), o que explica parte dos 6,3% do NM 'fora do piso'. Sugestão: incluir o código 29 quando o complemento disser 'independente' e não 'suplente', ou reportar as duas versões. (2) Falta a norma da CVM que regulamentou o art. 140, §2º. A RCVM 168/2022 (em vigor em 03/10/2022) incluiu no Anexo K da RCVM 80 o art. 5º: mínimo de 20% de independentes, sem o piso de 2, para toda companhia de categoria A com ações em circulação negociadas em bolsa. O art. 8º do mesmo Anexo restringe a regra aos mandatos iniciados a partir de 01/01/2023. Conferi no PDF da RCVM 168 e no consolidado da RCVM 80. Portanto, a partir de t=2024 (FRE 2023) há piso legal também fora do NM, e a ressalva 'no NM existe um piso regulatório' tem de mencionar isso.

### Dualidade CEO = presidente do conselho (mesma pessoa)

**Como medir.** No mesmo arquivo e versão do FRE. CEO = códigos 10 (Diretor Presidente/Superintendente), 13 (DP/DRI), 30 (Presidente do C.A. e Diretor Presidente), 31, 33 e 36. Presidente do CA = códigos 20, 24 e 30. DUAL = 1 se algum nome normalizado (sem acento, maiúsculas, só letras) aparece nos dois conjuntos; fica faltante se faltar CEO ou presidente. O código 30 sozinho já marca a dualidade numa linha só: achou 51 casos, e a comparação por nomes acrescentou 2 (53 no total). Nenhum CPF foi usado.

**Fonte dos dados.** FRE, item 7.3 (layout novo) e 12.5/12.6 (layout antigo), arquivo administrador_membro_conselho_fiscal.

**Cobertura.** Por nomes: 943/1.105 (85%). Sem controlador 196/222 (88%), privado 696/824 (84%), estatal 51/59 (86%). Pelo código 30: 1.105/1.105 (100%), valendo 0 quando falta informação. Taxa de dualidade: sem controlador 1,0%, privado 6,9%, estatal 5,9%. Fora do NM 16,2%; no NM 1,2%. Por ano: 6,0% (2020), 6,0%, 6,5%, 6,8% e 2,9% (2024).

**Referências.** Lei 14.195, de 26/08/2021 (DOU 27/08/2021). O art. 5º inclui no art. 138 da Lei 6.404 o §3º ('É vedada, nas companhias abertas, a acumulação do cargo de presidente do conselho de administração e do cargo de diretor-presidente ou de principal executivo') e o §4º (a CVM pode excepcionar as companhias de menor porte). O art. 58, II, fixa a produção de efeitos em 360 dias. Texto conferido no Planalto. Regulamento do Novo Mercado (2018), art. 20 (vedação, com exceção para vacância), conferido no PDF da B3. Brickley, J. A., Coles, J. L., & Jarrell, G. (1997). Leadership structure: Separating the CEO and Chairman of the Board. Journal of Corporate Finance, 3(3), 189–220. DOI 10.1016/S0929-1199(96)00013-2 (Crossref).

**Ressalvas.** CEO não identificado pelo código em 87 empresas-ano (7,9%) e mais de um CEO em 61; presidente do CA ausente em 84 e repetido em 88. Isso vem de troca de gestão dentro da versão ou de co-CEOs. Em 53 dos 87 casos sem CEO, o texto de Complemento_Cargo_Eletivo_Ocupado ou Outro_Cargo_Funcao sugere quem é o CEO; exige revisão manual, porque 'vice-presidente' também casa. Há quebra regulatória: NM desde 2018 e lei para todas as abertas desde ago/2022. Por isso a variação vem quase toda das empresas fora do NM, e quase não há dualidade nas sem controlador (2 casos).

**Verificação: corrigido.** Os números conferem: 943/1.105 por nomes; 196/222, 696/824 e 51/59; taxas de 1,0%, 6,9% e 5,9%; 16,2% fora do NM e 1,2% no NM; 6,0%, 6,0%, 6,5%, 6,8% e 2,9% por ano; código 30 com 51 casos, mais 2 por nomes (53); 87 empresas-ano sem CEO, 61 com mais de um CEO, 84 sem presidente do CA e 88 com mais de um. Conferi no Planalto a Lei 14.195: art. 5º com o art. 138, §§ 3º e 4º, art. 58, II (360 dias), DOU 27/08/2021. Também conferem o art. 20 do NM (exceção por vacância) e Brickley, Coles & Jarrell (JCF 3(3), 189–220). Erro na ressalva 'lei para todas as abertas desde ago/2022': a CVM usou o §4º. A RCVM 168/2022 incluiu no Anexo K da RCVM 80 o art. 4º, cujo parágrafo único exclui da vedação as companhias com receita bruta consolidada inferior a R$ 500 milhões no último exercício. O art. 8º aplica o art. 4º só aos mandatos iniciados a partir de 01/01/2023. Correto: 'NM desde 2018; para as demais abertas com receita ≥ R$ 500 milhões, mandatos iniciados a partir de 01/01/2023 (RCVM 80, Anexo K, arts. 4º e 8º, incluídos pela RCVM 168/2022)'. Na amostra, a quebra aparece em t=2024 (FRE 2023), o que bate com a queda para 2,9%.

### Tamanho do conselho de administração e presença de executivos (CEO e diretores) no CA

**Como medir.** CA_TAM = número de nomes distintos no CA, só efetivos. CEO_NO_CA = 1 se o nome do CEO está no CA. CA_EXECUTIVOS_N = pessoas com Orgao_Administracao 'Pertence à Diretoria e ao Conselho de Administração'. Usar o mesmo arquivo e a mesma versão das medidas anteriores.

**Fonte dos dados.** FRE, item 7.3 / 12.5–12.6 (arquivo administrador_membro_conselho_fiscal).

**Cobertura.** CA_TAM: 1.105/1.105 (100%), de 3 a 15, mediana 7. Médias: sem controlador 7,2; privado 6,9; estatal 9,5. CEO_NO_CA: 1.018/1.105 (92%), sendo sem controlador 207/222 (93%), privado 757/824 (92%) e estatal 54/59 (92%). O CEO é membro do CA em 28% das sem controlador, 40% das privadas e 63% das estatais.

**Referências.** Yermack, D. (1996). Higher market valuation of companies with a small board of directors. Journal of Financial Economics, 40(2), 185–211. DOI 10.1016/0304-405X(95)00844-5 (Crossref). RCVM 80/2022, Anexo C, item 7.3 (conferido no PDF consolidado).

**Ressalvas.** O tamanho do CA varia pouco dentro da empresa (desvio-padrão within 0,67, contra 2,14 no total). Há linhas inconsistentes: em 2022, 21 linhas com código 20 (Presidente do CA) e órgão 'Pertence apenas à Diretoria', e linhas de Conselho Fiscal (código 40) marcadas como CA ou Diretoria. Use o órgão e o código juntos.

**Verificação:** confirmado. ok. Os números conferem: CA_TAM de 3 a 15, mediana 7; médias 7,2 (sem controlador), 6,9 (privado) e 9,5 (estatal); CEO_NO_CA 1.018/1.105 (207/222, 757/824, 54/59); CEO no CA em 28%, 40% e 63%; DP within 0,671 contra 2,144 no total. Crossref confere Yermack (1996), JFE 40(2), 185–211. Duas precisões. (a) As 21 linhas com código 20 e órgão 'Pertence apenas à Diretoria' são do arquivo FRE 2022 inteiro; na amostra são 5. (b) Os números seguem o COMO, que filtra só pelo órgão. Por isso entram no CA_TAM 23 linhas de Conselho Fiscal (códigos 40/41) marcadas com órgão de CA, em 20 empresas-ano. Se a regra 'órgão e código juntos' for adotada, o tamanho cai em cerca de 1 nesses casos.

### Existência de comitê de auditoria (e de comitê de remuneração/pessoas)

**Como medir.** fre_cia_aberta_membro_comite_AAAA.csv, mesma versão. COM_AUDIT = 1 se Tipo_Comite == 'Comitê de Auditoria' ou se Tipo_Comite == 'Outros Comitês' e Descricao_Outros_Comites contém 'auditoria'. COM_REMUN: 'Comitê de Remuneração', ou descrição com 'remunera' ou 'pessoas'. Empresa sem nenhuma linha recebe 0.

**Fonte dos dados.** FRE, item 7.4 (layout novo) / 12.7 (layout antigo): comitês estatutários e comitês de auditoria, risco, financeiro e remuneração, mesmo os não estatutários.

**Cobertura.** Definida em 1.105/1.105 (dummy). Empresas-ano sem nenhuma linha de comitê: privado 22,5%, sem controlador 7,2%, estatal 0%. Proporção com comitê de auditoria: sem controlador 88,7%, privado 70,3%, estatal 98,3%. Por ano, entre as sem controlador: 76% (2020), 81%, 89%, 96% e 98% (2024). No NM: 70% (2020), 79%, 93%, 98% e 99% (2024).

**Referências.** Regulamento do Novo Mercado (2018): art. 22 (comitê de auditoria obrigatório) e art. 68, parágrafo único (as companhias já listadas tinham até a AGO que aprovasse as contas de 2020 para criar o comitê e adequar o conselho). Conferido no PDF da B3. RCVM 80/2022, Anexo C, item 7.4 (conferido).

**Ressalvas.** O zero mistura ausência real com não preenchimento. A variação é sobretudo temporal e regulatória: no NM, o comitê converge para cerca de 100% depois do prazo do art. 68. Correlação de Spearman com o IGOV = 0,49, a maior entre as medidas; parte do conteúdo já está no Informe do Código.

**Verificação:** confirmado. ok. Reproduz desde que se inclua o FRE 2024 para a Vitru (t=2024 usa o FRE t). Sem nenhuma linha de comitê: privado 22,5%, sem controlador 7,2%, estatal 0%. Comitê de auditoria: 88,7%, 70,3% e 98,3%. Sem controlador por ano: 76%, 81%, 89%, 96% e 98%. Spearman com o IGOV 0,489, de fato a maior entre as medidas: a seguinte é o excesso de independentes, com 0,456. Precisão: no NM em 2022 o valor é 92,5% (ver arredondamento); os demais anos (70%, 79%, 98% e 99%) conferem. Conferi no PDF da B3 os arts. 22 e 68, parágrafo único, alínea c, do NM e o item 7.4 da RCVM 80.

### Remuneração variável ÷ remuneração total da Diretoria estatutária

**Como medir.** fre_cia_aberta_remuneracao_total_orgao_AAAA.csv, Orgao_Administracao == 'Diretoria Estatutária', ano do exercício = ano de Data_Fim_Exercicio_Social. Variável = Bonus + Participacao_Resultados + Participacao_Reunioes + Comissoes + Outros_Valores_Variaveis. Fixa = Salario + Beneficios_Diretos_Indiretos + Participacoes_Comites + Outros_Valores_Fixos. Também há Pos_emprego, Cessacao_Cargo e Baseada_Acoes. Dividir pelo Total_Remuneracao_Orgao. O FRE t-1 traz o realizado de t-4, t-3 e t-2 e o previsto de t-1. Variante principal: realizado t-2. Alternativas: previsto t-1 no FRE t-1, ou realizado t-1 no FRE t (entregue em maio de t, antes do Q de dezembro de t).

**Fonte dos dados.** FRE, item 8.2 (layout novo; remuneração reconhecida nos 3 últimos exercícios e prevista para o corrente) e 13.2 (layout antigo). A partir do FRE 2023 há também a tabela 8.3 (remuneracao_variavel), com valores mínimo, máximo, de metas atingidas e efetivo de bônus e PLR.

**Cobertura.** FRE t-1, realizado t-2: 1.051/1.105 (95%); sem controlador 218/222 (98%), privado 775/824 (94%), estatal 58/59 (98%). FRE t-1, previsto t-1: 933/1.105 (84%); 89%, 84% e 76%. FRE t, realizado t-1: 1.060/1.105 (96%); 100%, 95% e 100%. Tabela 8.3 com alvo > 0 (só FRE 2023, t=2024): 194/226 (86%); sem controlador 46/47, privado 143/169, estatal 5/10. Mediana da fração variável: sem controlador 25%, privado 29%, estatal 17%.

**Referências.** RCVM 80/2022, Anexo C, itens 8.2 e 8.3 (conferidos no PDF consolidado). Core, J. E., Holthausen, R. W., & Larcker, D. F. (1999). Corporate governance, chief executive officer compensation, and firm performance. Journal of Financial Economics, 51(3), 371–406. DOI 10.1016/S0304-405X(98)00058-0 (Crossref). Jensen, M. C., & Meckling, W. H. (1976). Theory of the firm: Managerial behavior, agency costs and ownership structure. Journal of Financial Economics, 3(4), 305–360. DOI 10.1016/0304-405X(76)90026-X (Crossref).

**Ressalvas.** Componentes negativos (estornos) levam a fração para [-0,77; 2,44]; 3 casos ficam fora de [0, 1] e devem ser limitados a [0, 1] (clip). Soma dos componentes ≠ total (diferença > 1%) em 61 de 1.051. Diretoria com total = 0 em 30 empresas-ano (28 privadas), em geral diretores pagos pela controladora; trate como faltante. A razão não depende de R$ ou R$ mil, ao contrário dos níveis. O previsto (P1) cobre menos e é intenção, não realizado.

**Verificação: corrigido.** Cobertura e estatísticas conferem: realizado t-2 com 1.051/1.105 (218/222, 775/824, 58/59); previsto t-1 com 933 (89%, 84% e 76%); FRE t com 1.060 (221/222, 780/824, 59/59); tabela 8.3 com 194/226 (46/47, 143/169, 5/10; o 226 exclui a Vitru, que usa o FRE 2024); medianas de 25%, 29% e 17%; faixa [-0,774; 2,445] com 3 casos fora de [0, 1]; total = 0 em 30 empresas-ano (28 privadas). Conferem também o item 8.2 (3 exercícios mais o previsto, com componentes iguais às colunas do CSV), o 8.3 e os DOIs de Core, Holthausen & Larcker (JFE 51(3), 371–406) e Jensen & Meckling (JFE 3(4), 305–360). Um número não reproduz. A soma dos componentes difere do total (> 1%) em 53 das 1.051, não em 61. O 61 mistura as 1.081 empresas-ano com linha e inclui 8 casos com total = 0 e componentes não nulos.

### Remuneração baseada em ações (fração do total e dummy) e diluição potencial dos planos

**Como medir.** No mesmo registro do item 8.2: Baseada_Acoes ÷ Total_Remuneracao_Orgao da Diretoria, mais uma dummy Baseada_Acoes > 0. Só no layout novo (FRE 2023 em diante): remuneracao_acao.csv (8.5; Diluicao_Potencial e preços médios das opções) e acao_entregue.csv (8.9–8.11; quantidade de ações entregues e preços).

**Fonte dos dados.** FRE, itens 8.2, 8.5 e 8.9–8.11 (layout novo) / 13.2 e 13.4–13.8 (layout antigo; nos CSVs abertos antigos só existe o valor agregado Baseada_Acoes).

**Cobertura.** Fração em ações (FRE t-1, realizado t-2): 1.051/1.105 (95%); sem controlador 218/222, privado 775/824, estatal 58/59. Diretoria com ações > 0: sem controlador 72%, privado 42%, estatal 7%. Diluição potencial > 0 (só t=2024): 92/226 (41%); sem controlador 29/47 (62%), privado 63/169 (37%), estatal 0/10. Ações entregues (8.9–8.11, t=2024): 54% no total, 74% das sem controlador.

**Referências.** RCVM 80/2022, Anexo C, itens 8.4, 8.5 e 8.9–8.11 (conferidos no PDF consolidado). Core, Holthausen & Larcker (1999), DOI 10.1016/S0304-405X(98)00058-0. Jensen & Meckling (1976), DOI 10.1016/0304-405X(76)90026-X.

**Ressalvas.** Diluicao_Potencial mistura percentual com fração e tem erros: p90 = 2,38 e p99 = 7,0 no FRE 2023; p99 = 188,5 no FRE 2024. Precisa padronizar. Baseada_Acoes é o valor contábil reconhecido no exercício (pode ser negativo por estorno). Esta é a medida em que as sem controlador mais se diferenciam, e tem correlação de Spearman de 0,30 com o IGOV.

**Verificação: corrigido.** Conferem: fração em ações com 1.051 (218/775/58); diluição > 0 com 92/226 (29/47, 63/169, 0/10); Spearman com o IGOV de 0,298 (0,293 para a dummy); ausência de remuneracao_acao e acao_entregue nos FRE 2019–2022; itens 8.4, 8.5 e 8.9–8.11 da RCVM 80. Há três erros. (1) 'Ações entregues: 54% e 74%' mede só a existência de linha em acao_entregue. Com Quantidade_Acoes > 0, são 33% no total, 60% nas sem controlador, 28% nas privadas e 0% nas estatais (só Diretoria: 32% e 57%). Além disso, as colunas de acao_entregue (quantidade, preço de aquisição, preço de mercado e diferença) correspondem ao item 8.11, e não às alíneas de 8.9 e 8.10. (2) 'Diretoria com ações > 0' de 72%, 42% e 7% usa como base as 1.105 empresas-ano, faltantes incluídos. Sobre as 1.051 com dado, são 73%, 45% e 7%. É preciso declarar a base. (3) Os quantis da diluição (p90 2,38 e p99 7,0 no FRE 2023; p99 188,5 no FRE 2024) valem só para as linhas da Diretoria. No arquivo todo, p90 = 1,01 e p99 = 5,0 no FRE 2023, mas o máximo chega a 4.509.709. Isso reforça a necessidade de padronizar e de cortar os outliers.

### Nível da remuneração da Diretoria (média por membro ÷ ativo; total ÷ lucro) e maior remuneração individual (proxy do CEO e de 'pay slice')

**Como medir.** REM_MEDIA = Total_Remuneracao_Orgao ÷ Numero_Membros_Remunerados (ou Numero_Membros, se o primeiro for 0), dividida por ativo_total da amostra (em R$). REM_DIR_LL = total da Diretoria ÷ lucro_liquido, só com LL > 0. MAIOR = Valor_Maior_Remuneracao da Diretoria em remuneracao_maxima_minima_media.csv, que só traz os 3 exercícios realizados. Variantes: MAIOR ÷ total da Diretoria (análogo ao CEO pay slice) e MAIOR ÷ média.

**Fonte dos dados.** FRE, itens 8.2 e 8.15 (layout novo) / 13.2 e 13.11 (layout antigo); ativo e lucro da DFP já na amostra.

**Cobertura.** Média ÷ ativo: 1.051/1.105 (95%); 98%, 94% e 98%. Total ÷ LL (LL > 0): 842/1.105 (76%); sem controlador 151/222 (68%), privado 639/824 (78%), estatal 52/59 (88%); LL ≤ 0 em 31% das sem controlador. Maior remuneração > 0: 1.036/1.105 (94%); sem controlador 218/222 (98%), privado 761/824 (92%), estatal 57/59 (97%). Para o ano previsto, a maior remuneração quase não existe (0,5%). Mediana de maior ÷ média: sem controlador 1,64, privado 1,47, estatal 1,06.

**Referências.** RCVM 80/2022, Anexo C, item 8.15 (maior, menor e média da remuneração individual nos 3 últimos exercícios) e 8.2 (conferidos). Bebchuk, L. A., Cremers, K. J. M., & Peyer, U. C. (2011). The CEO pay slice. Journal of Financial Economics, 102(1), 199–221. DOI 10.1016/j.jfineco.2011.05.006 (Crossref). Core, Holthausen & Larcker (1999), DOI 10.1016/S0304-405X(98)00058-0.

**Ressalvas.** Unidades: há empresas em R$ mil. 4 empresas mudam a unidade entre FREs para o mesmo exercício (BRF 2019 e 2020; WLM 2022; Fleury 2020 e 2022; PBG 2017–2019, razão de cerca de 1.000×). 9 empresas-ano têm média abaixo de R$ 50 mil por ano (Cia Hering 2020, PBG 2021, Natura 2024, Fleury 2024, Rede Energia 2024, Serena 2023; Atom com R$ 1 simbólico). É preciso uma regra de reescala e conferência manual. A maior remuneração pode estar omitida por decisão judicial (encontrei 1 observação citando liminar) e não é necessariamente o CEO. A razão sobre o lucro é instável quando o LL é pequeno; prefira a razão sobre o ativo, em logaritmo.

**Verificação: corrigido.** Conferem: média ÷ ativo com 1.051 (98%, 94% e 98%); LL ≤ 0 em 31% das sem controlador; maior ÷ média (média do 8.2) com medianas de 1,64, 1,47 e 1,06; previsto com maior > 0 em 0,5%; 9 casos com média abaixo de R$ 50 mil, exatamente os listados; 1 observação com liminar. Conferem também os itens 8.15 e 8.2 e o DOI de Bebchuk, Cremers & Peyer (JFE 102(1), 199–221). Há três erros. (1) Total ÷ LL: os 842 incluem 19 empresas-ano privadas com total da Diretoria = 0, que o item 4 manda tratar como faltantes. Com essa regra, são 823/1.105 (74%): privado 620/824 (75%), sem controlador 151/222 e estatal 52/59. (2) Maior remuneração > 0: os 1.036 (218/761/57) só contam os casos com linha no 8.2. Lida direto no 8.15 (remuneracao_maxima_minima_media), a cobertura é de 1.048/1.105 (95%): 219/222, 771/824 e 58/59. (3) Mudança de unidade entre FREs para o mesmo exercício (razão de cerca de 1.000×): são 5 empresas, não 4. Natura também muda (2022, 945×; 2024, 750×), e a Fleury muda também em 2023 (931×), além de BRF 2019–2020, WLM 2022, Fleury 2020 e 2022 e PBG 2017–2019. A Gafisa tem ainda uma divergência de cerca de 108× em 2022. Observação: com a média do próprio 8.15 (Valor_Medio_Remuneracao), as medianas de maior ÷ média seriam 1,68, 1,62 e 1,13. É preciso declarar qual média se usa.

### Tempo no cargo do CEO (entrincheiramento) e presença em reuniões do CA

**Como medir.** Layout novo (FRE 2023 em diante): CEO_TENURE = 31/12 do ano do FRE − Data_Inicio_Primeiro_Mandato do CEO (item 7.3.k). Layout antigo (FRE 2019–2022): só Numero_Mandatos_Consecutivos (número de mandatos, não anos). Presença: média de Percentual_Participacao_Reunioes dos conselheiros, só no layout antigo e tratando 0 como faltante.

**Fonte dos dados.** FRE, item 7.3 (layout novo; alínea k = data de início do primeiro mandato) e 12.5/12.6 (layout antigo).

**Cobertura.** Tempo no cargo em anos: 212/1.105 (19%), só em t=2024 (94% desse ano); sem controlador 45/222, privado 157/824, estatal 10/59. Mediana: privado 3,8 anos, sem controlador 3,4, estatal 0,9. Mandatos consecutivos (t=2020–2023): 627/1.105 (57%), cerca de 70% por ano. Presença em reuniões: 792/1.105 (72%), entre 85% e 93% por ano em t=2020–2023 e 0% em 2024.

**Referências.** RCVM 80/2022, Anexo C, item 7.3, alínea k ('data de início do primeiro de tais mandatos'), conferido no PDF consolidado.

**Ressalvas.** Não há série homogênea de tempo no cargo: a data de início só existe a partir de 2023, e as colunas de mandatos e de presença ficam vazias a partir de 2023 (1,3% e 1%). Antes de 2023, 64% das linhas de presença valem 0,00, que é campo não preenchido. Para t=2020–2023, o tempo no cargo teria de ser reconstruído encadeando os FREs pelo nome do CEO, ou com a data do 1º mandato do FRE 2023 aplicada para trás quando o CEO é o mesmo.

**Verificação: corrigido.** Conferem: tempo no cargo com 212/1.105 (45/157/10), medianas de 3,4, 3,8 e 0,9 anos; presença com 792/1.105 e 85–93% por ano; 7.3.k ('data de início do primeiro de tais mandatos') na RCVM 80; Data_Inicio_Primeiro_Mandato vazia nos FRE 2019–2022. Há quatro erros. (1) A cobertura do tempo no cargo em t=2024 é 212/227 = 93%, não 94%. (2) Os 627 de mandatos consecutivos só contam valores > 0. Há 189 linhas de CEO com 0, e com elas a cobertura sobe para 798. O COMO precisa dizer que 0 é tratado como faltante. (3) 'Antes de 2023, 64% das linhas de presença valem 0,00' não reproduz. São 58% das linhas da amostra (FRE 2019–2022) e 62,5% nos arquivos inteiros. Entre os membros do CA, que são as linhas da medida, são 33%; o grosso dos zeros está na Diretoria, onde o campo não se aplica. (4) Nas linhas da amostra, mandatos e presença ficam vazios em 100% das linhas a partir do FRE 2023. No arquivo inteiro do FRE 2023, a taxa de preenchimento é de 1,7% para os dois campos, e não de 1,3% e 1%.

### Participação acionária dos administradores (CA + Diretoria), separada do controlador — VLMO

**Como medir.** Baixe https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/VLMO/DADOS/vlmo_cia_aberta_AAAA.zip. O índice vlmo_cia_aberta_AAAA.csv traz CNPJ, Data_Referencia mensal, Versao, Categoria, Tipo, Data_Entrega, Tipo_Apresentacao e Link_Download. O arquivo consolidado vlmo_cia_aberta_con_AAAA.csv traz Tipo_Empresa (Companhia/Controladora/Controlada), Empresa, Tipo_Cargo, Tipo_Movimentacao, Tipo_Operacao (Crédito/Débito), Tipo_Ativo, Caracteristica_Valor_Mobiliario, Data_Movimentacao, Quantidade, Preco_Unitario e Volume. Tipo_Cargo assume: Controlador ou Vinculado; Conselho de Administração ou Vinculado; Diretor ou Vinculado; Conselho Fiscal ou Vinculado; Órgão Estatutário ou Vinculado. Tipo_Movimentacao inclui Saldo Inicial, compra/venda à vista, ações de plano de remuneração etc. Tipo_Ativo inclui Ações, Units, Debêntures, opções etc. Medida: posição no fim de t-1 = 'Saldo Inicial' do formulário de jan/t (Data_Referencia = t-01-01, última versão). Use Tipo_Empresa == 'Companhia', Tipo_Ativo em {Ações, Units} e units convertidas pela composição. Some CA + Diretor e divida pelas ações em circulação na mesma data (DFP t-1, composição do capital, com conferência de escala). Formulário entregue sem linha para o cargo = 0. Extensão possível: compras líquidas dos diretores no ano.

**Fonte dos dados.** VLMO (RCVM 44, art. 11), portal de dados abertos da CVM. Conjunto 'Cias Abertas: Documentos: Valores Mobiliários Negociados e Detidos', atualização semanal. Baixei de 2019 a 2024 para o scratchpad (vlmo/). Em 2022: 5.838 linhas no índice, 52.898 no consolidado, 546 companhias e 12 meses.

**Cobertura.** Formulário de jan/t entregue: 1.054/1.105 (95%); sem controlador 219/222 (99%), privado 776/824 (94%), estatal 59/59 (100%). Valor plausível em [0, 1]: 1.048/1.105 (95%); 216/222 (97%), 773/824 (94%), 59/59 (100%). Pelo menos um mês de t-1: 96%; os 12 meses de t-1: 88%. Participação de CA + Diretoria, mediana e p75: sem controlador 2,1% e 9,1%; privado 0,2% e 1,5%; estatal 0 e 0. Só a Diretoria, mediana: sem controlador 0,21%, privado 0,04%. Validação: a participação do controlador no VLMO fica a ±10 p.p. do CFR do TCC em 572/762 empresas-ano controladas (75%).

**Referências.** Resolução CVM 44/2021, art. 11 (diretores, membros do CA, do CF e de órgãos estatutários informam titularidade e negociações, inclusive de cônjuge, dependentes e sociedades controladas; saldo antes e depois). Conferido no PDF consolidado (conteudo.cvm.gov.br/.../resol044consolid.pdf). Página do conjunto: dados.cvm.gov.br/dataset/cia_aberta-doc-vlmo (conferida). Morck, R., Shleifer, A., & Vishny, R. W. (1988). Management ownership and market valuation. Journal of Financial Economics, 20, 293–315. DOI 10.1016/0304-405X(88)90048-7 (Crossref). McConnell, J. J., & Servaes, H. (1990). Additional evidence on equity ownership and corporate value. Journal of Financial Economics, 27(2), 595–612. DOI 10.1016/0304-405X(90)90069-C (Crossref).

**Ressalvas.** (i) O VLMO aberto é agregado por cargo, sem nome nem CPF; não isola o CEO. O item 8.13 do FRE (ações detidas por órgão) não tem CSV nos dados abertos. (ii) Só há 'Saldo Inicial' mais movimentos, sem saldo final. (iii) Controladores que sentam no CA às vezes são lançados como 'Conselho' (Guararapes 83%, Dohler, Baumer, Monteiro Aranha). Nas empresas controladas, a medida fica contaminada pelo controlador; é mais limpa nas sem controlador. (iv) Denominador: a DFP só traz a composição do capital a partir de 2020, às vezes em milhares de ações. Desdobramentos e grupamentos (ex.: Magazine Luiza 2024) distorcem o resultado se o número de ações for de outra data. Há 15 a 18 valores acima de 100% (Gafisa, Technos, Restoque, Kora, TC, Recrusul etc.) e 18 empresas-ano com units cuja composição não consegui ler. (v) 'Controlador' aparece em 3,2% das empresas-ano classificadas como sem controlador (ex.: Vibra 2020–2021). (vi) A página do conjunto lista só os últimos cinco anos (2021–2026), embora o diretório ainda tenha os arquivos de 2018–2020. Arquive cópias com SHA-256 em dados/raw.

**Verificação: corrigido.** Conferem: estrutura do VLMO (índice com CNPJ_Companhia etc.; consolidado com as colunas e os valores de Tipo_Cargo, Tipo_Movimentacao e Tipo_Ativo citados); 2022 com 5.838 linhas no índice, 52.898 no consolidado, 546 companhias e 12 meses; o SHA-256 do zip de 2022 é igual ao que baixei da CVM. Jan/t entregue em 1.054 (219/776/59); algum mês de t-1 em 96%; 12 meses em 88%; 18 units sem composição; 'Controlador' em 3,2% das sem controlador (Vibra, BR Distribuidora); Guararapes, Dohler, Baumer e Monteiro Aranha conferem. A página do conjunto confere (últimos cinco anos, 2021–2026, atualização semanal), e o diretório traz 2018–2026. Também conferem a RCVM 44, art. 11 (caput, §2º e §3º, II), Morck, Shleifer & Vishny (JFE 20, 293–315) e McConnell & Servaes (JFE 27(2), 595–612); a DFP só traz composicao_capital a partir de 2020. Erro: a cobertura 'plausível' e as medianas não saem do denominador descrito no COMO (ações da DFP t-1). Saem de n_on + n_pn da amostra, que é o número de ações no fim de t, outra data. Com o denominador descrito (DFP t-1, ×1.000 quando a escala indica, e FRE t-1 em 2020), o resultado é: plausível em 1.030/1.105 (93%), com 211/222, 763/824 e 56/59; CA + Diretoria com mediana e p75 de 2,2% e 11,3% nas sem controlador e de 0,23% e 1,41% nas privadas; só Diretoria com mediana de 0,23% e 0,04%; 15 valores acima de 100%. Com n_on + n_pn: 1.048 (216/773/59), 2,1% e 9,1%, 0,21% e 1,5%, 0,20% e 0,03%, e 6 acima de 100%. A validação também mistura variantes: são 572/756 (75,7%) com o denominador da DFP t-1, ou 555/762 (72,8%) com n_on + n_pn. Não existe 572/762. Ressalva adicional: pelo §6º do art. 11, o formulário só é devido nos meses com alteração de posição, o que reforça a regra 'entregue sem linha = 0', mas não cobre o mês não entregue.

### Vínculos dos administradores com o controlador e com a gestão: % do CA eleito pelo controlador, relação familiar do CEO e relações de subordinação

**Como medir.** CA_ELEITO_CTRL_PCT = fração dos conselheiros efetivos com Eleito_Controlador == 'S' (arquivo de administradores). FAM_CEO = 1 se o nome normalizado do CEO aparece como administrador ou como pessoa relacionada em relacao_familiar.csv (item 7.5, parentesco até 2º grau). relacao_subordinacao.csv (7.6) traz Tipo_Relacao (subordinação, prestação de serviço, controle) e Categoria_Pessoa_Relacionada (controlador direto ou indireto, controlada, fornecedor...), útil para medir independência de fato.

**Fonte dos dados.** FRE, itens 7.3 (alínea i: 'se foi eleito pelo controlador'), 7.5 e 7.6 (layout novo) / 12.5, 12.9 e 12.10 (layout antigo).

**Cobertura.** CA_ELEITO_CTRL_PCT: 1.105/1.105 (100%). Médias: sem controlador 9,2% (coerente com a classificação do TCC), privado 85,4%, estatal 68,0%. FAM_CEO: 1.018/1.105 (92%); com vínculo familiar declarado em 22% das privadas, 6% das sem controlador e 0% das estatais.

**Referências.** RCVM 80/2022, Anexo C, itens 7.3 (alínea i), 7.5 e 7.6 (conferidos no PDF consolidado). Black, de Carvalho & Gorga (2012), DOI 10.1016/j.jcorpfin.2011.10.001.

**Ressalvas.** São mais medidas do Tipo II (proximidade com o controlador) do que do Tipo I. Servem de contraste e de controle, e para separar o 'CEO-dono' do CEO profissional. Os arquivos relacao_familiar e relacao_subordinacao têm colunas de CPF (CPF_Administrador, CPF_Pessoa_Relacionada, Documento_Pessoa_Relacionada); não exporte. relacao_familiar de 2020 e de 2021 tem 1 linha malformada cada, que derruba o pandas sem on_bad_lines. No FRE 2025 (fora da janela) a proporção de 'S' cai para 47,5%, contra cerca de 73% antes; atenção se a amostra for estendida.

**Verificação:** confirmado. ok. Os números conferem: CA_ELEITO_CTRL_PCT com 1.105/1.105 e médias de 9,2%, 85,4% e 68,0%; FAM_CEO com 1.018/1.105, com vínculo em 22% das privadas, 6% das sem controlador e 0% das estatais. relacao_familiar 2020 e 2021 têm exatamente 1 linha malformada cada (24 campos em vez de 17), e as colunas de CPF existem. Conferem os itens 7.3.i, 7.5 e 7.6 da RCVM 80 e os itens 12.5, 12.9 e 12.10 da ICVM 480. Precisão sobre a ressalva do FRE 2025: a queda para 47,5% de 'S' acontece no arquivo inteiro, mas vem toda da Diretoria, onde 3.165 de 3.172 linhas 'Pertence apenas à Diretoria' ficaram com Eleito_Controlador vazio. Entre os membros do CA, a fração de 'S' fica estável: 75,8%, 76,1%, 76,8% e 77,3% nos FRE 2022 a 2025. Logo, CA_ELEITO_CTRL_PCT não é afetado; só uma medida que use os diretores seria.

---

## Proxies contábeis na DFP

FRENTE DFP (proxies contábeis e de mercado do Tipo I). As seis medidas pedidas podem ser calculadas com a DFP para praticamente toda a amostra de regressão (1.105 empresas-ano; 271 empresas). A única exceção relevante é o payout, que só existe quando o lucro é positivo. Nenhum arquivo do repositório foi alterado (git status limpo).

Regras de extração (as mesmas do pipeline):
- DFP do ano t, última versão, DT_REFER = 31/12/t, coluna ÚLTIMO.
- Mesmo tipo de demonstração da amostra: consolidada em 1.017 empresas-ano e individual em 88 (71 de controle privado, 13 estatais, 4 sem controlador).
- Grupos definidos como em src/analise.py: sem controlador = 222 empresas-ano (64 empresas); controle privado = 824 (212); estatal = 59 (13).
- Média winsorizada a 1%/99% na amostra empilhada, mais a mediana. Não rodei regressões nem testes.

Conclusões principais:
(1) Despesas G&A/receita (3.04.02/3.01) e giro do ativo (3.01/1): contas fixas, rótulo padrão em 100% das empresas-ano, cobertura de 99,9% a 100% em todos os grupos. É o par de Ang, Cole e Lin (2000) e de Singh e Davidson (2003). Precisa de ajuste por setor-ano.
(2) Fluxo de caixa livre: os totais 6.01 e 6.02 são fixos (100%). O capex sai de linhas livres da 6.02 classificadas por texto (259 descrições, 1.970 linhas) e cobre 99,0%. A medida de Lehn e Poulsen cobre 99,5%. Três cuidados:
   - os juros pagos estão na 6.01 em 561 empresas-ano e na 6.03 em 344;
   - pelo IFRS 16, os arrendamentos pagos vão para a 6.03 (818 de 1.094 empresas-ano);
   - a DVA zera dividendos em 194 empresas-ano (ex.: Vale 2023), por isso os dividendos vêm da DMPL.
(3) O corte q < 1 de Lang, Stulz e Walkling pega 65% da amostra. É melhor usar Q abaixo da mediana do setor-ano.
(4) Caixa/ativo: cobertura de 100%, mas quase não se correlaciona com as outras proxies (|rho| ≤ 0,07) e é ambíguo.
(5) Payout: o dividendo obrigatório (Lei 6.404, art. 202) amontoa 92 dos 795 payouts entre 23% e 24,5% (25% × 95% depois da reserva legal). La Porta et al. (2000) excluíram o Brasil por isso. Serve mais como "distribui ou não" e como dividendos/ativo.
(6) Richardson (2006): os componentes contábeis saem da DFP (I_TOTAL e I_NOVO em 98,5%; I_NOVO de t−1 em 98,4%). Falta P&D, que a DFP não traz. Exige uma regressão de primeiro estágio, que não rodei.

Quadro descritivo, sem teste: as empresas sem controlador têm G&A/receita maior (mediana de 10,4% contra 6,8% no controle privado e 8,8% nas estatais), distribuem com menos frequência (56% contra 74% e 88%), têm dividendos/ativo menor e I_NOVO mediano menor. As estatais têm FCL e payout maiores. Isso pode refletir setor e tamanho.

Prazo: as mesmas medidas em t−1 (coluna PENÚLTIMO da DFP t, como os controles do TCC) cobrem 99,5% (sem controlador e controle privado) e 98,3% (estatais).

Referências: metadados conferidos na Crossref (DOI) ou no RePEc, NBER e Planalto. As definições de Lehn e Poulsen e os detalhes do modelo de Richardson foram conferidos em fontes secundárias, indicadas nas ressalvas.

Arquivos em /tmp/claude-0/-home-user-TCC/3eef19e1-533f-5d49-9636-8de8ce555692/scratchpad/tipo1/dfp_proxies/:
- scripts: carregar.py, medidas.py, descritivas.py, defasadas.py, doi.py;
- medidas.csv (sep ';', decimal ','): uma linha por empresa-ano, com todas as contas e medidas;
- descritivas_por_grupo.csv e descritivas.txt: cobertura, descritivas e diagnósticos;
- linhas_*.csv: as descrições da DFC e da DMPL classificadas, para auditoria.

**Comentário do verificador:** Refiz tudo de forma independente, a partir dos zips da CVM, com o dfp_tipo da amostra, a última versão e DT_REFER 31/12. Removi as linhas duplicadas da Bradsaúde 2023. Rodei as regras de texto do autor sobre essa extração própria. Todas as coberturas, médias winsorizadas (1%/99%), medianas e contagens de linhas e descrições se reproduzem exatamente.

As referências foram conferidas assim:
- Crossref, para todos os DOIs;
- RePEc, para Jensen (1986), Dittmar et al. (2003) e McKnight e Weir (2009);
- PDF, para Singh e Davidson (2003), Opler et al. (1999), Habib (2011), CPC 03 (R2) Rev. 14 e La Porta et al. (NBER w6594);
- Planalto, para as leis 6.404 e 9.249.

Não consegui abrir os textos integrais de Ang, Cole e Lin (2000), Lehn e Poulsen (1989), Lang, Stulz e Walkling (1991) e Richardson (2006). As afirmações sobre Ang, Cole e Lin se apoiam no texto de Singh e Davidson. A ressalva de conferir os outros três no original continua válida.

Erros substantivos:
- Item 0: a ressalva (f) chama de 'holdings' as 88 empresas-ano com DFP individual, que na verdade são empresas sem controladas, sobretudo utilities. A citação de Singh e Davidson está na Introdução, não na seção 3.2.
- Item 2: a Unidas não está na amostra; a locadora certa é a Movida.
- Item 6: a fonte de Essex é um artigo publicado (Tunyi et al., 2024, RAF 23(3), doi 10.1108/RAF-11-2022-0319) e precisa de autores. A ressalva (h) diz que o V/P de Richardson depende de previsões de analistas, e não depende.

Ponto transversal: as 6 empresas-ano 'sem ativo de t−1' são recuperáveis pela DFP t−1 individual, como já faz extracao.fonte_anterior.

Os scripts de verificação estão em /tmp/claude-0/-home-user-TCC/3eef19e1-533f-5d49-9636-8de8ce555692/scratchpad/tipo1/verif2/ (load.py, base.py, i0.py a i6.py, medidas_v.py e saídas em out/).

### Despesas discricionárias: despesas gerais e administrativas ÷ receita (variante: vendas + G&A ÷ receita)

**Como medir.** GA_REC = −(3.04.02) ÷ 3.01, em t. Variante SG&A = −(3.04.01 + 3.04.02) ÷ 3.01. Valor maior indica mais gasto discricionário ou consumo de benefícios pelos gestores, ou seja, mais custo Tipo I. Ang, Cole e Lin (2000) usam despesas operacionais totais ÷ vendas. Singh e Davidson (2003) trocam por SG&A ÷ vendas, por ser uma aproximação mais próxima de salários e benefícios da gestão. Recomendo também a versão ajustada por setor-ano (a diferença para a mediana do setor no ano), porque o nível depende muito do setor. Só vale com receita > 0.

**Fonte dos dados.** DFP, DRE_con ou DRE_ind (conforme dfp_tipo da amostra):
- 3.01 'Receita de Venda de Bens e/ou Serviços';
- 3.04.01 'Despesas com Vendas';
- 3.04.02 'Despesas Gerais e Administrativas'.
São contas fixas (ST_CONTA_FIXA = S), com rótulo padrão em 100% das 1.105 empresas-ano: todas usam o modelo de empresa não financeira. O valor vem negativo, e o script inverte o sinal. Para t−1, coluna PENÚLTIMO da DFP t.

**Cobertura.** GA_REC: 1.104 de 1.105 empresas-ano. A única falta é a Monteiro Aranha 2022, com receita ≤ 0.
- Sem controlador: 222/222 (100%), 64 empresas. Média winsorizada 0,175; mediana 0,104.
- Controle privado: 823/824 (99,9%), 212 empresas. Média 0,113; mediana 0,068.
- Estatal: 59/59 (100%), 13 empresas. Média 0,128; mediana 0,088.
- Total: média 0,126; mediana 0,074.

SGA_REC (média/mediana): sem controlador 0,292/0,184; controle privado 0,204/0,156; estatal 0,159/0,137.

Em t−1: 221/222, 820/824 e 58/59.

**Referências.** Ang, J. S., Cole, R. A., & Lin, J. W. (2000). Agency costs and ownership structure. The Journal of Finance, 55(1), 81–106. https://doi.org/10.1111/0022-1082.00201

Singh, M., & Davidson, W. N., III. (2003). Agency costs, ownership structure and corporate governance mechanisms. Journal of Banking & Finance, 27(5), 793–816. https://doi.org/10.1016/S0378-4266(01)00260-6. No PDF, a seção 3.2 diz que usam SG&A "instead of total operating expenses used by ACL".

Jensen, M. C., & Meckling, W. H. (1976). Journal of Financial Economics, 3(4), 305–360. https://doi.org/10.1016/0304-405X(76)90026-X

**Ressalvas.** (a) Receita muito pequena faz a razão explodir. Em 11 empresas-ano G&A > receita: CVC 2020–21 (pandemia), CR2 2020–21, Monteiro Aranha 2021 (23×), T4F 2020–21, TC 2022–24 e GetNinjas 2022. Winsorizar ou usar a mediana.
(b) Classificação por natureza ou função: em 12 empresas-ano a 3.04.02 vem zerada ou positiva. Zerada: Méliuz 2021–24, Ecorodovias 2020, Armac 2023 e Iguatemi 2024. Positiva, com outras receitas compensadas: HBR Realty 2021–24 e Rio Paranapanema 2024. Tratar como faltante.
(c) Concessionárias: a receita de construção (ICPC 01) infla a 3.01. Há linha de custo de construção na 3.02.xx em 53 empresas-ano (24 de controle privado, 23 estatais, 6 sem controlador), com mediana de 10% da receita em energia e 15% em saneamento. Isso subestima a razão justamente nas estatais.
(d) A 3.04.01 é zero em 24% das empresas-ano (utilities); aí SG&A ≈ G&A.
(e) Correlação de Spearman com o giro do ativo = −0,40: as duas medem coisas parecidas, mas não iguais.
(f) Holdings com DFP individual (88 empresas-ano, quase todas de controle privado) têm estrutura de despesa diferente.

**Verificação: corrigido.** Os números se sustentam. Recalculei tudo a partir dos zips da DFP, com o dfp_tipo da amostra, a última versão e DT_REFER 31/12, e bate: 1.104/1.105, sendo a única falta a Monteiro Aranha 2022, com receita = 0. Sem controlador 222, 0,175/0,104; controle privado 823, 0,113/0,068; estatal 59, 0,128/0,088; total 0,126/0,074, com winsorização de 1%/99% na amostra inteira. SGA_REC também bate, assim como t−1 (221/820/58). Rótulos e ST_CONTA_FIXA = S estão em 100%. Conferem ainda as 11 empresas-ano com G&A > receita, as 12 com 3.04.02 zerada ou positiva, as 53 com custo de construção (24/23/6; mediana de 10,3% em energia e 14,6% em saneamento), a 3.04.01 zerada em 24,4% e o rho de Spearman com o GIRO, de −0,400. Os DOIs conferem na Crossref.

Erros:
(1) A frase "instead of total operating expenses used by ACL" está na Introdução de Singh e Davidson (p. 794), não na seção 3.2. Na 3.2 o texto é: "Rather than utilizing ACL's ratio of operating expense to sales, we use SG&A expense scaled by total sales".
(2) A ressalva (f) está errada. As 88 empresas-ano com DFP individual não são holdings: são empresas sem controladas, que não apresentam DFP consolidada (regra de src/extracao.py). Em geral são utilities operacionais: Coelba, Coelce, Cosern, Elektro, Equatorial Pará, Energisa MT, Comgás, Afluente, Sanepar, Sabesp e Telebras, além de Monark, Dohler, Tronox e outras. A divisão é 71 de controle privado, 13 estatais (Sanepar 5, Telebras 5, Sabesp 3) e 4 sem controlador. A mediana do GA_REC é 0,045 na DFP individual e 0,076 na consolidada.
(3) Detalhe: 5 das 53 linhas de custo de construção são zero (Rede Energia 2020–24), o que deixa 48 com valor.

Sugestão: a medida da literatura é SG&A ÷ vendas (Singh e Davidson). Convém tratar SGA_REC como principal e G&A como variante, ou justificar a escolha inversa.

### Giro do ativo (vendas ÷ ativo total)

**Como medir.** GIRO = 3.01 ÷ 1 (ativo total no fim de t). Variante: 3.01 ÷ ativo médio de t e t−1. Valor maior indica uso mais eficiente dos ativos, ou seja, menos custo Tipo I. Ang, Cole e Lin (2000) usam vendas anuais ÷ ativo total como medida de eficiência no uso dos ativos; Singh e Davidson (2003) e McKnight e Weir (2009) repetem a medida. Usar a versão ajustada por setor-ano.

**Fonte dos dados.** DFP:
- DRE 3.01 'Receita de Venda de Bens e/ou Serviços';
- BPA 1 'Ativo Total', coluna ÚLTIMO para t e PENÚLTIMO para t−1.
Ambas são contas fixas.

**Cobertura.** GIRO: 1.105/1.105 (100%) em todos os grupos (média winsorizada / mediana):
- Sem controlador: 0,627 / 0,504.
- Controle privado: 0,652 / 0,572.
- Estatal: 0,373 / 0,353.
- Total: 0,632 / 0,537.

GIRO com ativo médio: 1.099/1.105 (sem controlador 221/222; controle privado 820/824; estatal 58/59). Faltam 6 empresas-ano sem ativo de t−1.

**Referências.** Ang, J. S., Cole, R. A., & Lin, J. W. (2000). The Journal of Finance, 55(1), 81–106. https://doi.org/10.1111/0022-1082.00201

Singh, M., & Davidson, W. N., III. (2003). Journal of Banking & Finance, 27(5), 793–816. https://doi.org/10.1016/S0378-4266(01)00260-6. A seção 3.2 foi conferida no PDF: "the ratio of annual sales to total assets, a measure of asset utilization".

McKnight, P. J., & Weir, C. (2009). Agency costs, corporate governance mechanisms and ownership structure in large UK publicly quoted companies: A panel data analysis. The Quarterly Review of Economics and Finance, 49(2), 139–158. https://doi.org/10.1016/j.qref.2007.09.008. O resumo, conferido, cita vendas/ativo total, a interação entre fluxo de caixa livre e crescimento, e o número de aquisições.

**Ressalvas.** (a) O giro depende muito da intensidade de capital. As estatais estão concentradas em energia e saneamento, então um giro baixo nelas é setor, não agência: comparar sempre dentro do setor-ano.
(b) A receita de construção das concessionárias (ICPC 01) infla o giro.
(c) O direito de uso (IFRS 16) e os ativos de contrato aumentam o ativo de varejo e utilities.
(d) Reorganizações societárias e aquisições no ano distorcem o ativo do fim de t; o ativo médio atenua isso.
(e) Padtec 2024 declara escala UNIDADE, mas os valores estão em milhares. Como numerador e denominador vêm da mesma DFP, a razão não é afetada.

**Verificação:** confirmado. Confere.
- GIRO: 1.105/1.105. Médias e medianas por grupo idênticas: 0,627/0,504; 0,652/0,572; 0,373/0,353; total 0,632/0,537.
- Ativo médio: 1.099, com 221/820/58.
- Padtec 2024 está mesmo declarada em UNIDADE com valores em milhares.
- Singh e Davidson, seção 3.2: a frase está literal no PDF.
- O resumo de McKnight e Weir no RePEc cita as três medidas.
- Os DOIs conferem.

Precisão: as 6 empresas-ano não ficam "sem ativo de t−1". Elas têm a coluna PENÚLTIMO zerada porque passaram a consolidar em t: Pet Center 2021, TIM 2022, Boa Safra 2022, CSU Digital 2023 e Sabesp 2023. A AES Brasil 2021 é caso de reorganização. O ativo de t−1 existe na DFP t−1 individual (na AES Brasil, uma casca de R$ 500 mil; nesse caso usar a predecessora). É o mesmo recurso que a função fonte_anterior de src/extracao.py já usa nos controles. Com ele, a cobertura chega a 1.105, com a ressalva de misturar individual e consolidada.

### Fluxo de caixa livre pela DFC: (caixa operacional + caixa de investimento) ÷ ativo, e (caixa operacional − capex) ÷ ativo

**Como medir.** Três versões:
- FCL_DFC = (6.01 + 6.02) ÷ ativo total de t. Usa só contas fixas.
- FCL_CAPEX = (6.01 − CAPEX) ÷ ativo, com CAPEX = −(soma das folhas da 6.02 que descrevem aquisição ou adição de imobilizado, intangível, ativo de contrato ou concessão, propriedade para investimento ou ativo biológico).
- FCL_CAPEX_ARR também subtrai os arrendamentos pagos (folhas da 6.03).
Sozinho, o FCL não mede custo de agência: pela hipótese de Jensen (1986), o problema está no FCL alto quando as oportunidades de investimento são fracas (ver o item seguinte).

**Fonte dos dados.** DFP DFC_MI (indireto: 1.094 empresas-ano) ou DFC_MD (direto: 11 empresas-ano, que são CEB 2020–24, AES Brasil 2021–22 e Allpark 2021–24).

Contas fixas nos dois métodos:
- 6.01 'Caixa Líquido Atividades Operacionais';
- 6.02 'Caixa Líquido Atividades de Investimento';
- 6.03 'Caixa Líquido Atividades de Financiamento'.

O capex não tem conta fixa: são subcontas livres (ST_CONTA_FIXA = N) da 6.02. Há 1.870 descrições distintas na 6.02. As regras de texto classificaram 259 descrições e 1.970 linhas como capex, 112 descrições e 553 linhas como venda de imobilizado, e 471 descrições e 1.939 linhas como aquisições. Os arrendamentos pagos são linhas da 6.03 (192 descrições, 1.001 linhas). Considerei só as folhas (contas sem subconta), para não contar o mesmo valor duas vezes. Auditoria em linhas_*.csv e nao_classif_602.csv: o que sobra na 6.02 é quase só aplicação financeira e TVM, e a mediana da parcela classificada é 76% do valor absoluto da 6.02.

**Cobertura.** FCL_DFC: 1.105/1.105 (100%) em todos os grupos (média winsorizada / mediana):
- Sem controlador: 0,008 / 0,018.
- Controle privado: 0,015 / 0,021.
- Estatal: 0,050 / 0,042.
- Total: 0,016 / 0,022.

FCL_CAPEX: 1.094/1.105 (99,0%). Por grupo: sem controlador 219/222 (98,6%), controle privado 816/824 (99,0%), estatal 59/59. Faltam 11 empresas-ano cuja DFC não abre a 6.02: Allpark 2021–24, Westwing 2021–24, Nutriplant 2023–24 e Mobly 2021. Média/mediana: sem controlador 0,015/0,026; controle privado 0,021/0,020; estatal 0,035/0,031.

FCL_CAPEX_ARR (média/mediana): sem controlador 0,003/0,014; controle privado 0,009/0,010; estatal 0,031/0,030.

FCL_DFC em t−1 (coluna PENÚLTIMO): 221/222, 820/824 e 58/59.

**Referências.** Jensen, M. C. (1986). Agency costs of free cash flow, corporate finance, and takeovers. American Economic Review, 76(2), 323–329. Metadados conferidos no RePEc: https://ideas.repec.org/a/aea/aecrev/v76y1986i2p323-29.html. O texto integral está no JSTOR, com acesso restrito.

Comitê de Pronunciamentos Contábeis. CPC 03 (R2), Demonstração dos Fluxos de Caixa, itens 31–34A. Conferido no PDF oficial (Rev. 14). Os itens 33–34 permitem classificar juros pagos e dividendos/JCP pagos como operacionais ou de financiamento.

**Ressalvas.** (a) Classificação não uniforme dos juros pagos (CPC 03 R2, itens 33–34): só na 6.01 em 561 empresas-ano, só na 6.03 em 344, nas duas em 17 e sem linha identificável em 183. A 6.01 não é comparável entre empresas sem antes reclassificar os juros pagos para fora dela.
(b) IFRS 16 / CPC 06 (R2): os arrendamentos pagos vão para a 6.03 (818 de 1.094 empresas-ano), o que infla o caixa operacional. A mediana de arrendamento pago ÷ 6.01 é 31% em Educação, 28% em Comércio e 24% em Têxtil. Use a versão FCL_CAPEX_ARR.
(c) Locadoras (Localiza, Unidas, Vamos, JSL, Mills) lançam a compra de frota na 6.01, não na 6.02. O caixa operacional e o capex ficam subestimados.
(d) Há 12 empresas-ano com capex líquido negativo (venda maior que compra em linha mista).
(e) Ligar o FCL ao Q exige cuidado com a defasagem: a medida é de t; para controle, usar t−1.

**Verificação: corrigido.** Os números se sustentam.
- FCL_DFC: 1.105, com 0,008/0,018; 0,015/0,021; 0,050/0,042; total 0,016/0,022.
- FCL_CAPEX: 1.094 (219/816/59), e as 11 faltas são exatamente as listadas.
- FCL_CAPEX_ARR e FCL_DFC de t−1 batem.
- DFC_MD: 11 empresas-ano, que são CEB, AES Brasil (CNPJ 37.663.076/0001-07, que a CVM hoje chama de Auren Participações) e Allpark.
- Classificação por texto: 259/1.970, 112/553, 471/1.939 e arrendamentos 192/1.001. A mediana da parcela classificada é 76%.
- Juros pagos: 561/344/17/183. Arrendamentos pagos em 818 empresas-ano.
- Capex negativo em 12 empresas-ano.
- CPC 03 (R2) Rev. 14, itens 31–34A: o texto confere.
- Jensen (1986): os metadados conferem no RePEc.

Erros:
(1) Na ressalva (c), a Unidas não está na amostra. A locadora que falta na lista é a Movida, que lança 'Compra de Ativo Imobilizado para Locação' na 6.01. A lista certa é Localiza, Movida, Vamos, JSL e Mills, conferida nas linhas da 6.01.
(2) As 1.870 são descrições normalizadas (minúsculas, sem acento). No texto bruto são 2.070.
(3) Ressalva (d): o capex negativo nem sempre vem de linha mista. Há sinal trocado em linhas de 'Aquisição de imobilizado' com valor positivo: Trisul 2024, Enauta 2020, Even 2024, Embpar 2024 e GetNinjas/Arandu 2023.
(4) Arrendamento ÷ 6.01: os valores 31%/28%/24% só se reproduzem contando todas as empresas-ano com 6.01 > 0, inclusive as sem arrendamento. Só entre as que pagam arrendamento, o resultado é Educação 31%, Comércio 30% e Têxtil 27%. Dizer qual base foi usada.

### Fluxo de caixa livre à la Lehn e Poulsen (1989), combinado com Q baixo ou crescimento baixo (Jensen, 1986; Lang, Stulz e Walkling, 1991)

**Como medir.** FCL_LP = (LAJIDA − IR/CS − despesas financeiras − dividendos e JCP) ÷ ativo total do início do ano (t−1).
- LAJIDA = 3.05 − 3.04.06 (tira a equivalência patrimonial) + |7.04.01| (D&A da DVA).
- IR/CS = 3.08.
- Despesas financeiras = 3.06.02.
- Dividendos e JCP vêm da DMPL (ver o item de payout).

Indicador de Jensen à la Lang, Stulz e Walkling: FCL_LP acima da mediana da amostra (0,032) e Q < 1. Alternativa: crescimento da receita (CRESC) abaixo da mediana (0,128). McKnight e Weir (2009) usam a interação entre FCL e oportunidades de crescimento.

Recomendo:
- trocar o corte Q < 1 por Q abaixo da mediana do setor-ano;
- usar a interação contínua FCL × (1 − posição de Q no setor).

**Fonte dos dados.** DFP:
- DRE 3.05 'Resultado Antes do Resultado Financeiro e dos Tributos', 3.04.06 'Resultado de Equivalência Patrimonial', 3.06.02 'Despesas Financeiras', 3.08 'Imposto de Renda e Contribuição Social sobre o Lucro' (variante: 3.08.01 'Corrente');
- DVA 7.04.01 'Depreciação, Amortização e Exaustão', rótulo padrão em 100%;
- DMPL 5.04.06 e 5.04.07 mais linhas livres (ver payout);
- BPA 1, coluna PENÚLTIMO.

Q e CRESC vêm de resultados/amostra_regressao.csv (Q_bruto e CRESC_bruto). D&A: a DVA traz o valor com sinal invertido na Technos (5 empresas-ano), por isso uso o valor absoluto. Na Biomm (5 empresas-ano) a D&A da DVA é zero, e uso as linhas de depreciação/amortização da 6.01 da DFC indireta.

**Cobertura.** FCL_LP: 1.099/1.105 (99,5%); faltam 6 empresas-ano sem ativo de t−1. Por grupo (média winsorizada / mediana):
- Sem controlador: 221/222; 0,019 / 0,030.
- Controle privado: 820/824; 0,025 / 0,033.
- Estatal: 58/59; 0,025 / 0,021.
- Total: 0,024 / 0,032.

Parcela de empresas-ano com FCL_LP alto e Q < 1: sem controlador 25,8%; controle privado 29,1%; estatal 32,8%; total 28,7%.

Com FCL_DFC no lugar de FCL_LP: 30,2%, 28,4% e 47,5%.

FCL_LP alto e crescimento baixo: 21,3%, 23,7% e 29,3%.

**Referências.** Lehn, K., & Poulsen, A. (1989). Free cash flow and stockholder gains in going private transactions. The Journal of Finance, 44(3), 771–787. https://doi.org/10.1111/j.1540-6261.1989.tb04390.x

Lang, L. H. P., Stulz, R. M., & Walkling, R. A. (1991). A test of the free cash flow hypothesis: The case of bidder returns. Journal of Financial Economics, 29(2), 315–335. https://doi.org/10.1016/0304-405X(91)90005-5. A Crossref registra o título sem o subtítulo.

Jensen, M. C. (1986). American Economic Review, 76(2), 323–329 (RePEc).

McKnight, P. J., & Weir, C. (2009). The Quarterly Review of Economics and Finance, 49(2), 139–158. https://doi.org/10.1016/j.qref.2007.09.008

Fonte secundária da fórmula: Habib, A. (2011). Growth opportunities, earnings permanence and the valuation of free cash flow. Australasian Accounting, Business and Finance Journal, 5(4), 101–122. Conferido no PDF da revista (uowoajournals.org); o apêndice reproduz RCF = (INC − TAX − INTEXP − PSDIV − CSDIV) ÷ TA_{t−1}.

**Ressalvas.** (a) Não abri o texto integral de Lehn e Poulsen nem o de Lang, Stulz e Walkling (acesso pago). A fórmula, o denominador (ativo do início do ano) e o critério 'FCL acima da mediana e q < 1' foram conferidos em fontes secundárias (Habib, 2011, e trabalhos que replicam Lang, Stulz e Walkling). Conferir no original via VPN USP/CAPES antes de citar a definição exata.
(b) A DVA não serve para os dividendos: em 194 empresas-ano (159 de controle privado, 29 sem controlador, 6 estatais) as contas 7.08.04.01 + 7.08.04.02 são zero, mas a DMPL mostra distribuição. Exemplo: Vale 2023, com DVA = 0 e DMPL com R$ 9,0 bi de dividendos e R$ 11,6 bi de JCP.
(c) A conta de juros da DVA (7.08.03.01) é zero em 122 empresas-ano, 100 delas com despesa financeira acima de 1% do ativo. Por isso usei a 3.06.02, que porém inclui variação cambial e derivativos.
(d) A medida é sensível à fonte. Mediana total: 0,032 na versão principal; 0,039 com os juros da DVA; 0,049 com juros e dividendos da DVA; 0,030 só com o IR corrente.
(e) Q < 1 em 65,3% da amostra: o corte de Lang, Stulz e Walkling quase não discrimina no Brasil.
(f) A 3.05 inclui outras receitas e despesas operacionais e impairment (3.04.03).

**Verificação:** confirmado. Confere.
- FCL_LP: 1.099, com 221/820/58; 0,019/0,030; 0,025/0,033; 0,025/0,021; total 0,024/0,032.
- Medianas de referência: FCL_LP 0,0322 e CRESC 0,1279.
- Indicadores: 25,8/29,1/32,8 (total 28,7); com FCL_DFC 30,2/28,4/47,5; com crescimento 21,3/23,7/29,3.
- Q < 1 em 65,3%. Medianas alternativas: 0,039, 0,049 e 0,030.
- D&A: Technos tem sinal invertido em 5 empresas-ano; Biomm tem DVA zerada em 5.
- DVA de dividendos zerada com DMPL > 0: 194 empresas-ano (159/29/6).
- Vale 2023: DMPL com −9.003 mi de dividendos e −11.572 mi de JCP.
- Juros da DVA zerados: 122 empresas-ano, 100 delas com despesa financeira acima de 1% do ativo.
- Habib (2011), AABFJ 5(4): o apêndice traz RCF = (INC − TAX − INTEXP − PSDIV − CSDIV) ÷ TA_{t−1}.
- Os DOIs conferem, e a Crossref registra o título de Lang, Stulz e Walkling sem o subtítulo.

Precisões:
(1) As 6 faltas são recuperáveis pela DFP t−1 individual (ver item 1).
(2) Falta uma ressalva sobre o IFRS 16. A D&A da DVA inclui a depreciação do direito de uso, e o aluguel deixou de reduzir o EBIT, mas o FCL_LP não desconta os arrendamentos pagos (6.03). Isso infla a medida no varejo e na educação. Criar uma variante que subtraia ARREND_PAGO.
(3) O denominador de Lehn e Poulsen continua não conferido no original. Fontes secundárias divergem, então mantenha a ressalva (a).

### Caixa e equivalentes ÷ ativo (excesso de caixa)

**Como medir.** Três versões:
- CAIXA_AT = (1.01.01 + 1.01.02) ÷ 1.
- Versão de Opler et al. (1999): caixa e títulos ÷ (ativo − caixa e títulos), o 'ativo líquido'.
- Versão ajustada: CAIXA_AT menos a mediana do setor-ano, só em setor-ano com pelo menos 5 empresas.
O 'excesso de caixa' propriamente dito é o resíduo de um modelo de determinantes do caixa (Opler et al., 1999; Dittmar et al., 2003), o que exige regressão: não rodei. Extensão de mercado: o valor de R$ 1 de caixa (Pinkowitz, Stulz e Williamson, 2006) também exige regressão.

**Fonte dos dados.** DFP BPA:
- 1.01.01 'Caixa e Equivalentes de Caixa';
- 1.01.02 'Aplicações Financeiras';
- 1 'Ativo Total'.
Contas fixas, com rótulo padrão em 100%. Variante com o longo prazo: 1.02.01.01 a 1.02.01.03 'Aplicações Financeiras Avaliadas a Valor Justo / ao Custo Amortizado'.

**Cobertura.** CAIXA_AT e CAIXA_LIQ: 1.105/1.105 (100%) em todos os grupos.

CAIXA_AT (média winsorizada / mediana): sem controlador 0,167 / 0,141; controle privado 0,150 / 0,127; estatal 0,125 / 0,072; total 0,152 / 0,127.

CAIXA_LIQ: sem controlador 0,246 / 0,164; controle privado 0,207 / 0,146; estatal 0,175 / 0,077.

Ajustada por setor-ano: 1.010/1.105 (91,4%). Por grupo: sem controlador 205/222, média 0,029, mediana 0,009; controle privado 751/824, média 0,010, mediana 0,000; estatal 54/59, média 0,032, mediana −0,009.

Em t−1: 221/222, 820/824 e 58/59.

**Referências.** Opler, T., Pinkowitz, L., Stulz, R., & Williamson, R. (1999). The determinants and implications of corporate cash holdings. Journal of Financial Economics, 52(1), 3–46. https://doi.org/10.1016/S0304-405X(99)00003-3. A definição de 'net assets' foi conferida no PDF, seção 3.1.

Dittmar, A., Mahrt-Smith, J., & Servaes, H. (2003). International corporate governance and corporate cash holdings. Journal of Financial and Quantitative Analysis, 38(1), 111–133. https://doi.org/10.2307/4126766. Páginas conferidas no RePEc.

Harford, J., Mansi, S. A., & Maxwell, W. F. (2008). Corporate governance and firm cash holdings in the US. Journal of Financial Economics, 87(3), 535–555. https://doi.org/10.1016/j.jfineco.2007.04.002

Pinkowitz, L., Stulz, R., & Williamson, R. (2006). Does the contribution of corporate cash holdings and dividends to firm value depend on governance? A cross-country analysis. The Journal of Finance, 61(6), 2725–2751. https://doi.org/10.1111/j.1540-6261.2006.01003.x

**Ressalvas.** (a) A medida é ambígua: caixa alto pode ser motivo precaucional, não agência. Opler et al. (1999) concluem que o excesso de caixa é perdido sobretudo cobrindo prejuízos, e não em projetos ou aquisições.
(b) Quase não se correlaciona com as outras proxies (|rho de Spearman| ≤ 0,07).
(c) Caixa restrito, caixa de holdings e aplicações de longo prazo (fora da medida principal) mudam o nível.
(d) O ajuste por setor-ano perde 8,6% da amostra (setores com menos de 5 empresas no ano).

**Verificação:** confirmado. Confere.
- CAIXA_AT: 1.105, com 0,167/0,141; 0,150/0,127; 0,125/0,072; total 0,152/0,127.
- CAIXA_LIQ e a versão ajustada por setor batem: 1.010 (205/751/54), perda de 8,6%.
- t−1: 221/820/58.
- Rótulos 1.01.01, 1.01.02 e 1.02.01.01–03 conferem.
- Opler et al. (1999): no PDF, a seção 3.1 define 'net assets' e o texto diz "Firms typically lose excess cash by covering losses".
- Dittmar et al. (2003), p. 111–133, conferido no RePEc.
- Harford, Mansi e Maxwell (2008) e Pinkowitz, Stulz e Williamson (2006): os DOIs conferem.

Precisão na ressalva (b): |rho| ≤ 0,07 só vale contra as versões principais (GA_REC 0,05; GIRO 0,02; FCL_DFC 0,07; FCL_LP −0,06; PAYOUT_DMPL 0,05; I_NOVO 0,00). Contra as variantes FCL_CAPEX (0,15) e DIV_AT (0,11) a correlação é maior.

### Payout de dividendos e JCP (com dividendos ÷ ativo e indicador de distribuição)

**Como medir.** Principal: PAYOUT_DMPL = (dividendos + JCP que saem do PL dos controladores na DMPL) ÷ lucro dos controladores, só com lucro > 0.

Variantes:
- só contas fixas (5.04.06 + 5.04.07);
- caixa (dividendos e JCP pagos na DFC) ÷ lucro;
- DVA;
- dividendos ÷ ativo (DIV_AT) e indicador 'distribui' (PAGA_DIV), que não dependem de lucro positivo.

La Porta et al. (2000) usam dividendos ÷ fluxo de caixa, ÷ lucro e ÷ vendas (conferido na versão NBER). Payout menor indica mais retenção de caixa pelos gestores (Jensen, 1986).

**Fonte dos dados.** DFP DMPL, coluna COLUNA_DF = 'Patrimônio Líquido' (atribuível aos controladores). Nessa coluna as transferências internas, como lucro para 'dividendo adicional proposto', se anulam; fica só o que sai do PL.
- Contas fixas: 5.04.06 'Dividendos' e 5.04.07 'Juros sobre Capital Próprio'.
- Folhas livres de 5.04 a 5.06 com 'dividend' ou 'juros sobre capital' no texto: 343 descrições e 3.382 linhas, por exemplo 'dividendos intermediários' e 'aprovação dos dividendos adicionais propostos'.

DFC 6.03: folhas livres de dividendos e JCP pagos (130 descrições, 1.248 linhas).

DVA: 7.08.04.01 'Juros sobre o Capital Próprio' e 7.08.04.02 'Dividendos'.

Denominador: DRE 3.11.01 'Atribuído a Sócios da Empresa Controladora' (consolidada) ou 3.11 (individual).

**Cobertura.** Payout (lucro > 0): 795/1.105 (71,9%), 231 empresas.
- Sem controlador: 137/222 (61,7%), 48 empresas. Média winsorizada 0,430; mediana 0,269.
- Controle privado: 607/824 (73,7%), 183 empresas. Média 0,461; mediana 0,325.
- Estatal: 51/59 (86,4%), 12 empresas. Média 0,612; mediana 0,526.

Outras versões (média/mediana):
- Só contas fixas: 0,292/0,238; 0,308/0,237; 0,417/0,293.
- Caixa (DFC): 0,547/0,319; 0,489/0,346; 0,660/0,512 (794 empresas-ano).

Sem a restrição de lucro (100% de cobertura):
- Parcela que distribui: sem controlador 56,3%; controle privado 74,3%; estatal 88,1%.
- DIV_AT (média/mediana): 0,015/0,003; 0,027/0,013; 0,044/0,027.

**Referências.** La Porta, R., Lopez-de-Silanes, F., Shleifer, A., & Vishny, R. W. (2000). Agency problems and dividend policies around the world. The Journal of Finance, 55(1), 1–33. https://doi.org/10.1111/0022-1082.00199. Versão de trabalho: NBER Working Paper 6594 (1998), metadados conferidos em nber.org/papers/w6594; a Tabela 1 exclui o Brasil entre os 'Mandatory Dividend Countries'.

Lei nº 6.404/1976, art. 202 (dividendo obrigatório; § 2º: mínimo de 25% do lucro líquido ajustado quando o estatuto, antes omisso, passa a regular a matéria) e art. 176, V (DVA obrigatória para companhia aberta, incluído pela Lei nº 11.638/2007). Texto conferido no Planalto.

Lei nº 9.249/1995, art. 9º (dedutibilidade do JCP). Conferido no Planalto.

CPC 03 (R2), item 34 (dividendos e JCP pagos podem ficar no financiamento ou no operacional).

**Ressalvas.** (a) O dividendo obrigatório ancora o payout: 92 dos 795 payouts (contas fixas) ficam entre 23% e 24,5%, que é 25% × 95% depois da reserva legal de 5%. A mediana geral é exatamente 0,238. O payout mede mais a regra legal ou estatutária do que a discrição dos gestores. Por isso La Porta et al. tiraram o Brasil da amostra.
(b) O JCP tem motivo fiscal (Lei 9.249, art. 9º).
(c) As contas fixas da DMPL perdem parte das distribuições, que estão em linhas livres: a mediana sobe de 0,238 para 0,325 com a busca por texto.
(d) Descasamento de prazo: em 79 empresas-ano a DFC mostra pagamento sem distribuição na DMPL, e em 54 o contrário. Há 8 empresas-ano com dividendos pagos dentro da 6.01.
(e) A DVA não é confiável para dividendos (194 empresas-ano com zero e DMPL > 0).
(f) Payout > 1 em 68 empresas-ano: winsorizar.
(g) Exigir lucro > 0 tira mais empresas-ano sem controlador (85 de 222) do que de controle privado (217 de 824) ou estatal (8 de 59), o que viesa a comparação. Prefira DIV_AT e PAGA_DIV.

**Verificação:** confirmado. Confere.
- PAYOUT_DMPL: 795 empresas-ano de 231 empresas; 137/607/51; 0,430/0,269; 0,461/0,325; 0,612/0,526.
- Versão só com contas fixas: 0,292/0,238, 0,308/0,237, 0,417/0,293.
- Versão pela DFC: 794 empresas-ano, 0,547/0,319, 0,489/0,346, 0,660/0,512.
- PAGA_DIV: 56,3/74,3/88,1%. DIV_AT bate.
- Linhas de texto: 343/3.382 na DMPL e 130/1.248 na DFC.
- 92 payouts entre 23% e 24,5%; mediana de 0,2375.
- Payout > 1 em 68 empresas-ano. Descasamentos: 79 e 54, e 8 com dividendos na 6.01.
- Rótulos 5.04.06, 5.04.07 e COLUNA_DF 'Patrimônio Líquido' conferem.
- La Porta et al. (NBER w6594): a Tabela 1 exclui o Brasil entre os 'Mandatory Dividend Countries', e o texto define dividendos sobre fluxo de caixa, lucro e vendas.
- Lei 6.404, art. 202 § 2º e art. 176, V, e Lei 9.249, art. 9º, conferem no Planalto.

Ressalva a acrescentar: a DMPL registra o dividendo no ano em que é declarado. O payout de t inclui os dividendos adicionais de t−1 aprovados em t (por exemplo, a linha 'aprovação dos dividendos adicionais propostos') e deixa de fora os adicionais propostos sobre o lucro de t, que só saem do PL no ano seguinte. Isso descasa numerador e denominador.

### Sobreinvestimento à la Richardson (2006): investimento novo não explicado pelas oportunidades

**Como medir.** Componentes, que calculei:
- I_TOTAL = capex + aquisições + P&D − venda de imobilizado;
- I_MANUT = depreciação e amortização;
- I_NOVO = I_TOTAL − I_MANUT;
todos escalados pelo ativo (aqui, ativo médio de t e t−1).

O que o método ainda exige e eu NÃO estimei:
1) Regressão de primeiro estágio de I_NOVO_t sobre variáveis de t−1, com efeitos fixos de setor e ano:
   - V/P;
   - alavancagem;
   - caixa ÷ ativo;
   - idade (log dos anos de listagem);
   - tamanho (log do ativo);
   - retorno da ação ou variação do valor de mercado;
   - I_NOVO_{t−1}.
2) O resíduo é o sobreinvestimento (se positivo) ou o subinvestimento (se negativo).
3) FCL = 6.01 − I_MANUT − I*_NOVO (o valor previsto), para testar se o sobreinvestimento se concentra onde há FCL positivo.

Richardson calcula V/P pelo valor de lucro residual: V = (1 − αr)·PL + α(1 + r)·lucro operacional − αr·dividendos, com r = 12% e ω = 0,62. Com os dados do TCC dá para fazer isso (PL 2.03, 3.05, DMPL, preço do COTAHIST) ou trocar por Q_{t−1}.

**Fonte dos dados.** DFC 6.02, em linhas livres classificadas por texto:
- capex (259 descrições);
- aquisições de controladas, combinações de negócios e aportes em investidas (471 descrições);
- venda de imobilizado (112 descrições).
D&A: DVA 7.04.01. Ativo: BPA 1 (ÚLTIMO e PENÚLTIMO). DFC 6.01.

Lags: I_NOVO_{t−1} vem da coluna PENÚLTIMO da DFP t, com DFC e DVA (os arquivos de DFP de 2018 a 2024 cobrem tudo).

Regressores:
- alavancagem: ALAV, já defasada na amostra;
- caixa t−1: BPA PENÚLTIMO;
- tamanho: TAM;
- idade: FCA, campos Data_Registro_CVM ou Data_Constituicao;
- retornos: COTAHIST t−1 (2019–2024 disponíveis);
- setor: setor_agr.

P&D: não há conta na DFP padrão da CVM (só nas notas explicativas).

**Cobertura.** I_TOTAL e I_NOVO: 1.088/1.105 (98,5%). Sem controlador 218/222 (98,2%), controle privado 812/824 (98,5%), estatal 58/59 (98,3%).
I_MANUT: 1.099/1.105.
I_NOVO_{t−1}: 1.087/1.105.

Média winsorizada / mediana:
- I_TOTAL: sem controlador 0,063/0,043; controle privado 0,057/0,043; estatal 0,051/0,053.
- I_MANUT: 0,041/0,037; 0,034/0,029; 0,030/0,025.
- I_NOVO: 0,022/0,004; 0,023/0,011; 0,021/0,018.

Q_{t−1} dentro da própria amostra (a empresa também está na amostra em t−1): 75,2% no total. Para t ≥ 2021: sem controlador 91,9%, controle privado 88,6%, estatal 97,9%. No resto é preciso recalcular o Q com a DFP de t−1 e o COTAHIST de t−1.

**Referências.** Richardson, S. (2006). Over-investment of free cash flow. Review of Accounting Studies, 11(2–3), 159–189. https://doi.org/10.1007/s11142-006-9012-1

Jensen, M. C. (1986). American Economic Review, 76(2), 323–329 (RePEc).

Fonte secundária usada para conferir a especificação: o manuscrito 'From performance to the horizon: Management's horizon and firms' investment efficiency' (abr. 2024), repositório da Universidade de Essex (https://repository.essex.ac.uk/38201/). Ele reproduz as equações de Richardson: I_TOTAL, I_MANUT, I_NOVO, V_AIP com r = 12% e ω = 0,62, a lista de regressores e o resíduo como sobreinvestimento.

**Ressalvas.** (a) Não abri o PDF original de Richardson (Springer, acesso pago). A especificação foi conferida em fonte secundária; conferir no original via CAPES.
(b) Falta P&D, o que subestima I_TOTAL em setores intensivos em pesquisa.
(c) IFRS 16: a D&A da DVA inclui a depreciação do direito de uso, mas os novos arrendamentos não entram no capex em caixa. Em 149 empresas-ano há uma linha separada de depreciação de direito de uso na DFC, com mediana de 38% da D&A. Isso infla I_MANUT e deprime I_NOVO no varejo e na educação. Tirar a depreciação do direito de uso quando ela for identificável.
(d) Locadoras lançam a frota na 6.01, e concessionárias lançam o ativo de contrato (ICPC 01) na 6.02.
(e) As aquisições incluem aportes em coligadas e joint ventures.
(f) O primeiro estágio, com cerca de 1.100 observações e 25 setores, é ruidoso.
(g) O retorno do COTAHIST não é ajustado por proventos nem por desdobramentos.
(h) Sem previsões de analistas, o V/P de Richardson precisa ser adaptado (lucro residual com dados contábeis, ou Q).

**Verificação: corrigido.** Os números se sustentam, recalculados com as mesmas regras:
- I_TOTAL/I_NOVO: 1.088 (218/812/58).
- I_MANUT: 1.099. I_NOVO_{t−1}: 1.087.
- Médias e medianas idênticas.
- Q_{t−1} na amostra: 75,2%, e para t ≥ 2021, 91,9/88,6/97,9%.
- Os campos Data_Registro_CVM e Data_Constituicao existem no FCA.
- DOI de Richardson e RePEc de Jensen conferem.

Erros:
(1) A fonte secundária está mal referenciada. É o manuscrito aceito de um artigo publicado: Tunyi, A. A., Areneke, G., Hussain, T., & Agyemang, J. (2024). From performance to horizon: Managements' horizon and firms' investment efficiency. Review of Accounting and Finance, 23(3), 419–446. https://doi.org/10.1108/RAF-11-2022-0319. Os metadados conferem no registro 38201 do repositório de Essex. Citar com autores e DOI.
(2) A ressalva (h) está errada e contradiz o próprio COMO. O V_AIP de Richardson não usa previsões de analistas: V = (1 − αr)PL + α(1 + r)X − αr·d, com α = ω/(1 + r − ω), X = lucro operacional após depreciação e d = dividendos (eq. 8 do manuscrito). Dá para calcular direto com DFP e COTAHIST. O que precisa de adaptação são r = 12% e ω = 0,62, estimados para os EUA.
(3) Precisão: no script, o I_NOVO_{t−1} é escalado pelo ativo de t−1 (fim do ano), não pelo ativo médio como o I_NOVO. Dizer isso.
(4) Sugestões:
- para a idade, o FCA valor_mobiliario traz Data_Inicio_Listagem, mais fiel a 'anos de listagem';
- as 6 faltas com ativo médio são recuperáveis (ver item 1);
- com uma regex mais ampla acho 170 empresas-ano com linha de depreciação do direito de uso (mediana de 37% da D&A), então o número de 149 é um piso.

