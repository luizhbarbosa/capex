# Regras de dados

Itens marcados **(proposta)** precisam do OK do grupo. Colunas e nomes devem ser confirmados na tarefa T03.

## Fontes
| Dado | Endereço |
|---|---|
| Demonstrações (DFP) | `https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_{ano}.zip` |
| Cadastro | `https://dados.cvm.gov.br/dados/CIA_ABERTA/CAD/DADOS/cad_cia_aberta.csv` |
| IPCA mensal | `https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados?formato=json&dataInicial=01/01/AAAA&dataFinal=31/12/AAAA` |

CSVs da CVM: separador `;`, codificação `latin-1`.
Dentro do ZIP: `dfp_cia_aberta_{DFC_MI|DFC_MD|DRE}_{con|ind}_{ano}.csv`.

### Conferência dos arquivos reais (T03)

Consulta feita em **29/12/2026**, usando o ZIP DFP 2025 e o cadastro disponibilizados
no [Portal de Dados Abertos da CVM](https://dados.cvm.gov.br/dados/CIA_ABERTA/).
O ZIP `dfp_cia_aberta_2025.zip` contém:

`dfp_cia_aberta_2025.csv`, `dfp_cia_aberta_BPA_con_2025.csv`,
`dfp_cia_aberta_BPA_ind_2025.csv`, `dfp_cia_aberta_BPP_con_2025.csv`,
`dfp_cia_aberta_BPP_ind_2025.csv`, `dfp_cia_aberta_composicao_capital_2025.csv`,
`dfp_cia_aberta_DFC_MD_con_2025.csv`, `dfp_cia_aberta_DFC_MD_ind_2025.csv`,
`dfp_cia_aberta_DFC_MI_con_2025.csv`, `dfp_cia_aberta_DFC_MI_ind_2025.csv`,
`dfp_cia_aberta_DMPL_con_2025.csv`, `dfp_cia_aberta_DMPL_ind_2025.csv`,
`dfp_cia_aberta_DRA_con_2025.csv`, `dfp_cia_aberta_DRA_ind_2025.csv`,
`dfp_cia_aberta_DRE_con_2025.csv`, `dfp_cia_aberta_DRE_ind_2025.csv`,
`dfp_cia_aberta_DVA_con_2025.csv`, `dfp_cia_aberta_DVA_ind_2025.csv` e
`dfp_cia_aberta_parecer_2025.csv`.

Os seis CSVs de demonstrações usados para esta conferência (`DFC_MD_con`, `DFC_MD_ind`,
`DFC_MI_con`, `DFC_MI_ind`, `DRE_con` e `DRE_ind`, todos com sufixo `_2025.csv`)
têm as colunas, nesta ordem: `CNPJ_CIA`, `DT_REFER`, `VERSAO`, `DENOM_CIA`, `CD_CVM`,
`GRUPO_DFP`, `MOEDA`, `ESCALA_MOEDA`, `ORDEM_EXERC`, `DT_INI_EXERC`, `DT_FIM_EXERC`,
`CD_CONTA`, `DS_CONTA`, `VL_CONTA`, `ST_CONTA_FIXA`.

O arquivo real `cad_cia_aberta.csv` tem as colunas: `CNPJ_CIA`, `DENOM_SOCIAL`,
`DENOM_COMERC`, `DT_REG`, `DT_CONST`, `DT_CANCEL`, `MOTIVO_CANCEL`, `SIT`, `DT_INI_SIT`,
`CD_CVM`, `SETOR_ATIV`, `TP_MERC`, `CATEG_REG`, `DT_INI_CATEG`, `SIT_EMISSOR`,
`DT_INI_SIT_EMISSOR`, `CONTROLE_ACIONARIO`, `TP_ENDER`, `LOGRADOURO`, `COMPL`, `BAIRRO`,
`MUN`, `UF`, `PAIS`, `CEP`, `DDD_TEL`, `TEL`, `DDD_FAX`, `FAX`, `EMAIL`, `TP_RESP`,
`RESP`, `DT_INI_RESP`, `LOGRADOURO_RESP`, `COMPL_RESP`, `BAIRRO_RESP`, `MUN_RESP`,
`UF_RESP`, `PAIS_RESP`, `CEP_RESP`, `DDD_TEL_RESP`, `TEL_RESP`, `DDD_FAX_RESP`,
`FAX_RESP`, `EMAIL_RESP`, `CNPJ_AUDITOR`, `AUDITOR`.

Valores distintos encontrados nos quatro CSVs `DFC_MI`/`DFC_MD` (`con` e `ind`) e nos
dois CSVs `DRE`: `ORDEM_EXERC` = `PENÚLTIMO`, `ÚLTIMO`; `ESCALA_MOEDA` = `MIL`, `UNIDADE`.
No cadastro, `SETOR_ATIV` contém estas grafias ligadas ao MVP:
`Comunicação e Informática`, `Emp. Adm. Part. - Comunicação e Informática`,
`Energia Elétrica`, `Emp. Adm. Part. - Energia Elétrica`, `Telecomunicações` e
`Emp. Adm. Part. - Telecomunicações`. As três grafias sem prefixo já usadas no seed
correspondem exatamente às grafias encontradas; manter essas grafias no seed.

Conferência manual de uma companhia de energia: `AFLUENTE TRANSMISSÃO DE ENERGIA ELETRICA S/A`,
no `dfp_cia_aberta_DFC_MI_ind_2025.csv`, tem a conta `6.02.01` com a descrição exata
`Aquisição de imobilizado e intangível` e valor `-110.0000000000`.

## Seleção das linhas
1. `ORDEM_EXERC = ÚLTIMO`.
2. Por empresa e demonstração, só a maior `VERSAO`.
3. Usar a consolidada (`con`); se a empresa não tiver, usar a individual (`ind`). Nunca somar as duas.
4. `ESCALA_MOEDA`: `MIL` multiplica por 1000; `UNIDADE` por 1; outro valor gera erro.

## CAPEX
- Fluxo de caixa (MI ou MD), contas que começam com `6.02.`.
- `DS_CONTA` (sem acento, minúscula) contém `imobilizad`, `intangiv`, `ativo de contrato` ou `ativo contratual`.
- Só valores negativos (saída de caixa), gravados como positivos.
- Se uma conta e sua subconta forem selecionadas, conta só a de cima.
- Nenhuma linha encontrada: `capex` vazio e `situacao = conferir` (não é zero).
- Transmissão e distribuição de energia podem registrar obra como ativo de contrato, até fora das contas `6.02`.
  Conferir à mão; se não bater, marcar `conferir` **(proposta)**.

## Receita
DRE, conta `3.01`.

## Setor
- `SETOR_ATIV` do cadastro. Se houver mais de um registro por CNPJ, preferir `SIT = ATIVO`.
- Remover o prefixo de holding `Emp. Adm. Part.` e o hífen. Comparar sem acento e sem diferenciar maiúsculas.
- `Sem Setor Principal` fica fora.

## Ano de referência **(proposta)**
N é o ano mais recente cujo arquivo tem pelo menos 80% do número de empresas do ano anterior.
A coleta usa N e N-2.

## Inflação
Valores de N-2 são levados a preços de N: `valor × (1 + ipca(N-1)) × (1 + ipca(N))`,
em que `ipca(ano)` é o acumulado de janeiro a dezembro (produto das variações mensais).

## Agregação
- CAPEX do setor: soma das empresas com CAPEX e `situacao = ok`.
- Intensidade: soma do CAPEX / soma da receita, só de empresas com as duas e receita maior que zero.
- Tendência: só empresas com CAPEX em N e N-2. Variação ≥ +10% `crescendo`; ≤ −10% `caindo`;
  entre os dois `estavel`; base zero ou ausente `sem_base` **(proposta)**.
- Ranking ordenado por CAPEX de N.

## Local do investimento
1. Se `local_investimento` tiver valores por UF com fonte, usar esses valores; o restante fica na sede.
2. Se tiver uma única UF sem valor, o total vai para ela.
3. Nos demais casos, o total vai para a UF da sede, e a tela indica "sede".
