# Pasta de dados

Tudo o que o trabalho usou está aqui: os arquivos brutos que montaram a base, a base pronta, os registros de cada decisão manual e uma cópia das fontes consultadas nessas decisões. Para conferir se a pasta está completa e íntegra:

```
python src/conferir_dados.py
```

O script compara o SHA-256 de cada arquivo com o registro correspondente e termina com "Tudo confere" ou com a lista do que falta.

## 1. `raw/`: arquivos brutos (CVM e B3)

São os arquivos baixados dos portais públicos, sem nenhuma alteração. O tamanho, a data do download e o SHA-256 dos 34 que montaram a base estão em `manifesto_raw.csv`; os dos baixados depois do congelamento da base (VLMO, FRE 2018 e ITR 2024), em `manifesto_raw_complementar.csv`.

| Arquivos | Fonte | Uso |
|---|---|---|
| `fre_cia_aberta_2019.zip` a `2025` | CVM, Formulário de Referência | Acionistas, bloco de controle, capital social |
| `fre_cia_aberta_2018.zip` | CVM, Formulário de Referência | Conselho em exercício no início de 2020 (robustez R20 de H8) |
| `dfp_cia_aberta_2018.zip` a `2024` | CVM, Demonstrações Financeiras Padronizadas | Balanço, resultado, número de ações |
| `fca_cia_aberta_2018.zip` a `2025` | CVM, Formulário Cadastral | Setor, códigos de negociação, espécie de controle |
| `cgvn_cia_aberta_2020.zip` a `2024` | CVM, Informe do Código de Governança | IGOV |
| `COTAHIST_A2019.ZIP` a `A2025` | B3, Cotações Históricas | Preços, dias de negociação, segmento |
| `itr_cia_aberta_2024.zip` | CVM, Informações Trimestrais | Só a validação externa do valor de mercado |
| `vlmo_cia_aberta_2019.zip` a `2024` | CVM, Valores Mobiliários Negociados e Detidos (art. 11 da RCVM 44) | Ações detidas pelos conselheiros e diretores, por mês (H8) |
| `meta_vlmo_cia_aberta.zip` | CVM, dicionário do VLMO | Significado de cada coluna do VLMO |

**Atenção:** a CVM atualiza esses arquivos quando as companhias reapresentam formulários, e o COTAHIST do ano corrente muda todo dia. Um download novo não é igual a estes, por isso os arquivos ficam guardados. O `itr_cia_aberta_2024.zip` foi baixado de novo em 01/10/2026, um dia depois da validação, e por isso não está no manifesto original; o SHA-256 dele está em `manifesto_raw_complementar.csv` e em `fontes_revisao/indice.csv`. O VLMO e o FRE 2018 foram baixados em 03/10/2026 para H8, registrada no plano no mesmo dia (seção 9 de `plano/PLANO_PRE_ANALISE.md`).

## 2. `processed/`: a base

| Arquivo | Conteúdo |
|---|---|
| `painel_2020_2024.csv` | **A base congelada**: uma linha por empresa-ano, todas as variáveis e os alertas |
| `painel_bloco.csv` | Acionistas diretos de cada empresa-ano e as decisões do bloco de controle (sem CPF) |
| `universo_funil.csv` | Quantas empresas saem em cada filtro, por ano |
| `checagens.csv`, `alertas_por_tipo.csv`, `fila_revisao.csv` | Checagens de consistência e fila da revisão manual |
| `validacao_externa.csv` | Valor de mercado do painel × fonte externa |
| `piloto_firma_ano.csv`, `piloto_bloco.csv` | Piloto de 20 empresas, auditado antes da base completa |

O SHA-256 da base congelada está em `plano/BASE_COMPLETA.md`, seção 6. A amostra de regressão e as tabelas ficam em `resultados/`.

Os CSV usam ponto e vírgula como separador e vírgula decimal. Para abrir no Excel: Dados > De Texto/CSV, codificação UTF-8.

## 3. Registros das decisões

| Arquivo | Conteúdo |
|---|---|
| `log_revisao_manual.csv` | Cada decisão manual (acordos de acionistas, marcações de controle, casos de escala), com a fonte |
| `verificacao_valor_mercado.csv` | As 72 empresas-ano conferidas em fonte externa, com o link de cada conferência |
| `manifesto_raw.csv` | Os arquivos brutos que montaram a base, com tamanho, data do download e SHA-256 |
| `manifesto_raw_complementar.csv` | Os brutos baixados depois do congelamento (VLMO, FRE 2018, ITR 2024), com o uso de cada um |

## 4. `fontes_revisao/`: cópia das fontes consultadas

Uma cópia de cada documento citado nos dois registros acima, baixada em 01/10/2026 por `src/baixar_fontes_revisao.py`. O `indice.csv` liga cada URL ao arquivo local e às linhas dos registros que a citam.

- **PDFs e zips do RAD da CVM:** acordos de acionistas, fatos relevantes, atas e itens do Formulário de Referência.
- **`fre_completos/`:** o pacote completo de cada Formulário de Referência citado inteiro, na versão exata usada (o número do documento está no nome do arquivo).
- **Páginas e JSON:** as páginas da validação externa (Stock Analysis, Yahoo Finance, InfoMoney, Sabbius) e as de relações com investidores. São a página no dia do download e podem mostrar números atualizados depois da conferência; o valor conferido está em `verificacao_valor_mercado.csv`.

## Proteção de dados

Nenhum arquivo processado traz CPF ou nome de pessoa física. As medidas de H8 que dependem de identificar a mesma pessoa em dois cargos (diretor-presidente no conselho, dualidade) fazem esse cruzamento só na memória, durante a execução do script. Os brutos da CVM são públicos e estão como a CVM os publica; o VLMO já vem agregado por tipo de cargo, sem identificar pessoas.
