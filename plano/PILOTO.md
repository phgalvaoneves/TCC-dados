# Piloto: 20 empresas × 2 anos (t = 2023 e 2024)

**Versão 2**, de 29/09/2026, refeita depois da auditoria independente. As regras mudaram; o veredito de cada correção está em `plano/DECISOES_REGRAS.md`.

**Resultado:** 40 empresas-ano extraídas em ≈18 segundos. O piloto serve para testar a **extração**, não as hipóteses; com 40 observações escolhidas a dedo, não se roda regressão.

---

## 1. Como rodar e onde estão os resultados

```
python src/piloto.py
```

| Arquivo | Conteúdo |
|---|---|
| `dados/processed/piloto_firma_ano.csv` | Uma linha por empresa-ano: todas as variáveis, os tickers e preços usados, a regra aplicada no bloco e a coluna **`alertas`** |
| `dados/processed/piloto_bloco.csv` | Todos os acionistas diretos de cada empresa-ano, com a explicação de cada decisão: quem entrou no bloco (flag "S", cadeia, ente público, acordo verificado), quem é a referência nas empresas sem controlador e a fração do capital que chega ao controlador final |

Os dois abrem direto no Excel: separador `;`, vírgula decimal, UTF-8.

**Código:**
- `src/extracao.py`: todas as regras.
- `src/piloto.py`: a lista das 20 empresas.
- `src/exemplo_uma_empresa.py`: exemplo didático da Petrobras, que usa a mesma regra de bloco.

**As 20 empresas:**

| Perfil | Empresas |
|---|---|
| Estatais | Petrobras, Cemig |
| Privatizadas no período | Sabesp, Copel, Eletrobras |
| Sem controlador | Vale, Embraer, Lojas Renner, Localiza, Ultrapar |
| Controle familiar | WEG, Magalu, Suzano, JBS, Gerdau, Klabin |
| Controle compartilhado por acordo | Taesa, Usiminas, Braskem |
| Controlador estrangeiro em cadeia | Ambev |

Também cobrem ações ON e PN, várias classes de PN, units e os segmentos Básico, N1, N2 e Novo Mercado. **Bovespa Mais não está coberto.**

---

## 2. Resultados de 2024 (t = 2024; propriedade e governança do início de 2024)

| Empresa | Q | VOT % | CFR direto % | Wedge direto | CFR cadeia % | Wedge cadeia | IGOV | Estatal | Estatal ind. | Sem controlador |
|---|---|---|---|---|---|---|---|---|---|---|
| Petrobras | 1,026 | 50,26 | 36,61 | 13,65 | 36,61 | 13,65 | 0,978 | 1 | 0 | 0 |
| Cemig | 0,925 | 50,97 | 17,04 | 33,93 | 17,04 | 33,93 | 0,856 | 1 | 0 | 0 |
| Sabesp | 1,160 | 50,26 | 50,26 | 0,00 | 50,26 | 0,00 | 0,888 | 1 | 0 | 0 |
| Copel | 0,783 | 10,00 ᵗ | 15,91 | 0,00 | 15,91 | 0,00 | 0,969 | 0 | 0 | 1 |
| Eletrobras | 0,626 | 10,00 ᵗ | 38,94 | 0,00 | 38,94 | 0,00 | 0,969 | 0 | 0 | 1 |
| Vale | 0,928 | 8,68 | 8,68 | 0,00 | 8,68 | 0,00 | 1,000 | 0 | 0 | 1 |
| Embraer | 0,978 | 5,00 ᵗ | 14,97 | 0,00 | 14,97 | 0,00 | 0,969 | 0 | 0 | 1 |
| Lojas Renner | 0,587 | 15,03 | 15,03 | 0,00 | 15,03 | 0,00 | 0,979 | 0 | 0 | 1 |
| Localiza | 0,849 | 19,20 ᵃ | 19,20 | 0,00 | 19,20 | 0,00 | 0,990 | 0 | 0 | 1 |
| WEG | 5,361 | 64,62 | 64,62 | 0,00 | 64,35 | 0,27 | 0,979 | 0 | 0 | 0 |
| Magazine Luiza | 0,505 | 51,40 | 51,40 | 0,00 | 51,40 | 0,00 | 0,958 | 0 | 0 | 0 |
| Suzano | 1,060 | 45,23 | 45,23 | 0,00 | 37,31 | 7,92 | 0,948 | 0 | 0 | 0 |
| JBS | 0,822 | 48,48 | 48,48 | 0,00 | 47,52 | 0,97 | 0,837 | 0 | 0 | 0 |
| Gerdau | 0,561 | 97,55 | 33,60 | 63,95 | 9,68 | 87,87 | 0,856 | 0 | 0 | 0 |
| Klabin | 1,160 | 52,23 | 19,36 | 32,88 | 19,28 | 32,95 | 0,756 | 0 | 0 | 0 |
| Taesa | 1,068 | 63,00 | 36,55 | 26,44 | 11,33 | 51,66 | 0,598 | 0 | 1 | 0 |
| Usiminas | 0,245 | 76,81 | 44,26 | 32,55 | 36,07 | 40,74 | 0,778 | 0 | 0 | 0 |
| Braskem | 0,905 | 97,14 | 74,47 | 22,67 | 46,23 | 50,91 | 0,889 | 0 | 0 | 0 |
| Ambev | 1,262 | 71,96 | 71,96 | 0,00 | 64,95 | 7,01 | 0,867 | 0 | 0 | 0 |
| Ultrapar | 0,733 | 32,75 ᵃ | 32,75 | 0,00 | 32,75 | 0,00 | 0,938 | 0 | 0 | 1 |

ᵗ Teto estatutário de voto: VOT = teto (voto nominal: Copel 27,57; Eletrobras 42,50 somando os entes federais; Embraer 14,97).
ᵃ Empresa sem controlador: VOT é o do maior bloco de voto, aqui os signatários do acordo de voto.

**Convenção:** nas 7 empresas sem controlador, o wedge é 0 mesmo quando VOT ≠ CFR, porque ninguém controla e não há separação entre controle e capital a medir. Somando essas 7 com as 6 controladas que só têm ações ON, são **13 empresas com wedge direto 0**.

**O que mudou em relação à versão 1:**
- **JBS:** 69,30 → 48,48. O BNDESPar saiu, porque o acordo terminou em 2019.
- **Eletrobras:** entes federais agregados (CFR 38,94) e voto limitado a 10%.
- **Localiza:** 3,90 → 19,20; **Ultrapar:** 25,07 → 32,75 (maior bloco de voto).
- **Embraer:** teto de 5%.
- **Taesa:** agora é estatal indireta.
- **Klabin 2023:** 55,01 → 52,23. A Monteiro Aranha saiu, porque o acordo não está verificado como de controle.
- **Colunas novas:** CFR e wedge pela cadeia.

**Checagens que batem com fontes independentes:**
- **Valor de mercado** em 30/12/2024 igual ao do Stock Analysis: Copel 26,11; Embraer 41,28; Taesa 11,32; Usiminas 6,55; Braskem 9,46; Petrobras 490,41; Vale 232,88 (R$ bi).
- **Braskem:** Novonor 50,11% + Petrobras 47,03% das ON, o controle compartilhado conhecido.
- **Units:**
  - TAEE11 fechou a R$ 32,86; 1 ON + 2 PN = 10,91 + 2 × 11,07 = 33,05.
  - KLBN11 fechou a R$ 23,20; 1 ON + 4 PN = 4,97 + 4 × 4,59 = 23,33.
- **Não são checagens independentes:** Cemig 50,97 e Copel 69,66 batem com a planilha antiga, mas a planilha tirou os números da mesma fonte (o FRE).

---

## 3. Problemas encontrados e corrigidos no código

| # | Problema | Onde apareceu | Correção |
|---|---|---|---|
| 1 | Nº de ações da DFP em milhares, sem aviso | 14 das 40 empresas-ano (Cemig, Eletrobras, Vale, Embraer, Renner, Taesa, Ambev) | Comparar com o FRE; se não der, comparar com as ações implícitas no lucro por ação. Corrige também Eternit, Wetzel, Manguinhos e Recrusul |
| 2 | FRE sem a linha "Capital Integralizado", ou com a linha zerada | Vale; Recrusul | Usar "Capital Emitido"; ignorar linhas zeradas |
| 3 | Coluna do ano anterior zerada na DFP | Sabesp (só consolida desde 2023) | DFP de t−1, consolidada ou individual |
| 4 | Classe da ação errada no cadastro | MGLU3 cadastrada como PNA | Classe vem da B3 (ESPECI) |
| 5 | Cadastro sem os tickers das ações | Klabin (só KLBN11) | Buscar na B3 pela raiz do código |
| 6 | Várias classes de PN | Copel, Eletrobras, Usiminas, Braskem | Dividir pelas proporções do FRE |
| 7 | Recibos, bônus e direitos misturados com ações | RENT9, MGLU9 | Só finais 3–8, ou 11 quando a B3 diz UNT |
| 8 | Golden share | Sabesp, Vale | Ignorar PN abaixo de 0,1% do total de ações em circulação |
| 9 | Entes do mesmo governo separados | Petrobras (pela cadeia), Eletrobras (sem cadeia) | Agregação de entes públicos por nome/CNPJ |
| 10 | Acordo vencido com flag "S" no FRE | JBS/BNDESPar | Só acordos de controle verificados entram no bloco |
| 11 | Acordo de voto ignorado em empresa sem controlador | Localiza, Ultrapar | Maior bloco de voto |
| 12 | Teto de voto ignorado no VOT | Eletrobras, Copel, Embraer | VOT = teto |
| 13 | Mudança de controle no ano não detectada | Copel 2023 | Comparação FRE t−1 × FRE t |
| 14 | Tangibilidade errada em concessionárias | Taesa, Cemig, Sabesp | Tangibilidade saiu dos controles |

---

## 4. Alertas que continuam (e o que fazer)

| Caso | Situação | Ação |
|---|---|---|
| JBS | BNDESPar assina acordo (flag do FRE), mas o acordo acabou em 2019 | Nada: fica fora do bloco, e o alerta documenta |
| Braskem 2024 | PL negativo | Sai da especificação principal |
| Copel 2023, Sabesp 2024 | Mudança de controle no próprio ano | Sai na robustez (e) |
| Eletrobras, Copel 2024, Embraer | Teto de voto | Sai na robustez (f) |
| Pirâmides (Gerdau, Taesa, Braskem, Usiminas, Suzano, Ambev, JBS…) | Wedge pela cadeia diferente do direto | Só na robustez (h), revisando à mão as cadeias com 3 ou mais níveis |
| Magazine Luiza 2024 | Nº de ações 10× menor que no FRE | Grupamento 10:1 de 27/05/2024; o preço também é pós-grupamento, então está certo |
| Lojas Renner 2024 | BlackRock 15,03% | É a posição do início de 2024 (passou de 15% em 23/01/2024). Pela nossa definição de data, está certo |

---

## 5. Achados para o método

1. **H2 e H4 dependem de poucas empresas.** Em 2024 há 206 empresas com controlador no universo. Só 55 têm wedge direto acima de 1 p.p. (≈47 com PL positivo). Em 5 anos, são ≈240 empresas-ano.
2. **Wedge pela cadeia × direto.** Pela cadeia, 88 empresas têm wedge positivo, mas o valor depende muito da regra usada para subir a cadeia (Ambev: 32 ou 7, conforme a regra). Por isso o direto é a medida principal (ver `DECISOES_REGRAS.md`, 2.2).
3. **"No Novo Mercado o wedge é zero"** vale só para a medida direta. Pela cadeia, a Suzano tem 7,9. E há PN no Novo Mercado em forma de golden share (Vale).

---

## 6. Para vocês conferirem à mão

| Empresa | Ano | O que conferir | Onde |
|---|---|---|---|
| Petrobras | 2024 | Tudo | `plano/EXEMPLO_PETROBRAS.md` |
| Eletrobras | 2024 | Soma dos entes federais = 42,50% das ON / 38,94% do capital | FRE 2023, quadro 6.1/2 |
| Localiza | 2024 | 8 fundadores do acordo = 19,20% | FRE 2023, quadro 6.1/2 |
| Taesa | 2024 | Cemig com 36,97% das ON; Estado de MG controla a Cemig | FRE 2023, quadro 6.1/2 (cadeia) |
| Gerdau | 2024 | CFR pela cadeia 9,68% (família → Metalúrgica Gerdau → Gerdau) | FRE 2023, quadro 6.1/2 (cadeia) |

---

## 7. Próximo passo

Montar o **universo** com as regras da seção 4 de `DECISOES_REGRAS.md` (código → CNPJ por FCA de todos os anos, base ISIN da B3 e tabela manual), rodar 2020–2024 e revisar os alertas por tipo, registrando as decisões manuais num log.
