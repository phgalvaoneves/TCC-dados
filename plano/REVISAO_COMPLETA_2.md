# Segunda revisão completa (20/10/2026): reprodução e código

## 1. Reprodução

Todo o processo foi refeito a partir de `dados/raw/`, numa cópia separada do repositório (`rodar_painel`, `checagens`,
`validacao_externa`, `analise`, `tipos_controle`, `agencia_tipo1`, `exploratorias` e `conferir_dados`). Todas as
tabelas e resultados saíram idênticos. A única diferença foi o manifesto dos brutos, que o `rodar_painel.py` reescrevia
com os arquivos do manifesto complementar e com a data do checkout; o script foi corrigido.

## 2. Erros que mudaram números (nenhuma decisão mudou)

| Onde | Problema | Correção |
|---|---|---|
| Robustez (d), efeitos fixos de firma | `check_rank=False` no `PanelOLS` fazia o pacote tratar ESTATAL_IND como constante e somar de volta as médias: a regressão deixava de ser *within* | Opção retirada; o resultado bate com a regressão com uma *dummy* por empresa. VOT² −0,339 → 0,411 (p = 0,581); WEDGE 0,570 → 0,317 (p = 0,597); ESTATAL −0,920 → −0,599 (p = 0,004) |
| Tabela 6 (Modelo 3) | Efeito marginal das binárias calculado como derivada, enquanto a Tabela 10 e o texto usam a mudança de 0 para 1 | `dummy=True`; NM 0,143 → 0,158; N2 0,095 → 0,083; N1 0,060 → 0,055; SEMCTRL 0,036 → 0,035 (p = 0,082). O WEDGE, que decide H3, não muda |
| Figuras 1 a 4 | Eixos com ponto decimal | Vírgula decimal |

## 3. Para os autores decidirem

- **TPI 2023–2024:** corrigir ou não a base congelada (`plano/BASE_COMPLETA.md`, seção 5). Se corrigirem, todos os
  modelos mudam e a limitação da Seção 6.3 vira declaração de correção posterior ao congelamento.
- **Nomes de acionistas pessoas físicas** em `dados/processed/painel_bloco.csv` e nas colunas `controlador`,
  `c1_nome` e `bloco` do painel e da amostra: manter (como diz a Seção 3.8) ou retirar dos arquivos publicados.
