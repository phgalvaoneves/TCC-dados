# TCC — Estrutura de controle, excesso de votos e governança (2020–2024)

Pedro Henrique Galvão Neves e Pedro Pinheiro Oliveira Alves — FEA-USP, Administração. Orientador: Prof. Dr. Roy Martelanc.

Dados e código da análise do TCC. O texto do trabalho não fica neste repositório.

## Onde está cada coisa

| Pasta / arquivo | Conteúdo |
|---|---|
| `resultados/` | Tabelas, figuras e relatórios: `RESULTADOS.md` (H1 a H4, `src/analise.py`), `TIPOS_CONTROLE.md` (H5 a H7, `src/tipos_controle.py`), `AGENCIA_TIPO1.md` (H8, `src/agencia_tipo1.py`) e `EXPLORATORIAS.md` (`src/exploratorias.py`) |
| `plano/PLANO_PRE_ANALISE.md` | Plano de pré-análise, registrado antes de qualquer regressão |
| `plano/AGENCIA_TIPO1.md` | Levantamento das medidas do conflito entre gestores e acionistas (base de H8) |
| `plano/DECISOES_REGRAS.md` | As 68 regras de extração e revisão dos dados |
| `plano/BASE_COMPLETA.md` | Funil, retrato da base e status da revisão |
| `plano/EXEMPLO_PETROBRAS.md` | Exemplo completo de extração, número por número, com a Petrobras em 2024 |
| `plano/PILOTO.md` | Piloto da extração: 20 empresas em 2023 e 2024 |
| `plano/VERIFICACAO_H8.md` | Conferência das medidas e do Modelo 6 de H8 |
| `plano/REVISAO_COMPLETA_2.md` | Segunda revisão (20/10/2026): reprodução da base e erros de código corrigidos |
| `dados/` | **Todos os dados**; o mapa da pasta está em `dados/LEIA-ME.md` |
| `dados/raw/` | Arquivos brutos da CVM (FRE, DFP, FCA, CGVN, VLMO, ITR) e da B3 (COTAHIST), exatamente como baixados |
| `dados/processed/` | Painel, bloco de controle (sem CPF), medidas de H8 (sem nome nem CPF), checagens e validação externa |
| `dados/fontes_revisao/` | Cópia das fontes de cada decisão manual e da validação externa, com índice |
| `dados/log_revisao_manual.csv` | Cada decisão manual, com fonte |
| `dados/manifesto_raw.csv` | Arquivos brutos usados, com SHA-256 |
| `dados/manifesto_raw_complementar.csv` | Brutos baixados depois do congelamento (VLMO, FRE 2018, ITR 2024), com SHA-256 |

## Como conferir os dados

```
python src/conferir_dados.py      # SHA-256 de cada arquivo contra o manifesto, o índice e o congelamento
```

## Como refazer tudo

```
pip install -r requirements.txt
python src/rodar_painel.py        # monta a base a partir de dados/raw/ (≈5 min; só baixa o que faltar)
python src/checagens.py           # checagens de consistência
python src/validacao_externa.py   # compara o valor de mercado com fonte externa
python src/analise.py             # H1 a H4: tabelas, figuras e decisão sobre as hipóteses
python src/tipos_controle.py      # H5 a H7, com o bootstrap para poucos grupos
python src/agencia_tipo1.py       # H8: medidas de Tipo I (VLMO, FRE, DFP) e Modelo 6 (≈1 min)
python src/exploratorias.py       # análises exploratórias e números citados no texto
```

Nenhum script usa e-mail ou credencial pessoal.
