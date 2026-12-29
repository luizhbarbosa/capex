# Fixtures fictícias da CVM

Os CSVs foram montados com as colunas reais de DFC MI e DRE observadas na T03,
separador `;` e codificação `latin-1`. Os CNPJs, nomes e dados são fictícios.
As pastas usam os anos de referência; cada arquivo mantém o nome real da
demonstração correspondente. `zip_dfp(ano)` empacota todos os CSVs daquela pasta.

## Resultados esperados em 2025

| CNPJ fictício | Empresa | Setor / UF | Cobertura no DFP | Resultado esperado |
|---|---|---|---|---|
| `00.000.000/0001-01` | Alfa Energia | Energia Elétrica / BA | Consolidada, escala MIL | CAPEX R$ 150.000; receita R$ 1.000.000 |
| `00.000.000/0001-02` | Beta Telecom | Telecomunicações / SP | Só individual, escala UNIDADE | CAPEX R$ 200.000; receita R$ 2.000.000 |
| `00.000.000/0001-03` | Gama Transmissão | Emp. Adm. Part. - Energia Elétrica / MG | Consolidada, escala MIL | CAPEX R$ 80.000; receita R$ 400.000 |
| `00.000.000/0001-04` | Delta Sistemas | Comunicação e Informática / SC | Consolidada, escala UNIDADE | CAPEX vazio e `situacao = conferir` (só aplicação financeira) |
| `00.000.000/0001-05` | Épsilon Dados | Comunicação e Informática / PR | Consolidada, escala MIL | CAPEX R$ 10.000; receita R$ 0 |
| `00.000.000/0001-06` | Zeta Alimentos | Alimentos / SP | Consolidada, escala UNIDADE | Descartada por setor fora da cobertura |

Alfa tem duas versões: deve valer a v2. Nela, a conta `6.02.01` tem saída de
R$ 120.000 e a subconta `6.02.01.01` tem saída de R$ 50.000; conta-se só a
superior. A conta `6.02.02` é uma venda positiva e fica fora; `6.02.03` é
intangível com saída de R$ 30.000. A conta `6.01.01` não entra por não começar
com `6.02.`. A linha `PENÚLTIMO` de R$ 999.000 também fica fora. Assim, o CAPEX
é R$ 120.000 + R$ 30.000 = R$ 150.000.

## Resultados esperados em 2023

| CNPJ fictício | Empresa | Resultado esperado |
|---|---|---|
| `00.000.000/0001-01` | Alfa Energia | CAPEX R$ 100.000; receita R$ 800.000 |
| `00.000.000/0001-02` | Beta Telecom | CAPEX R$ 200.000; receita R$ 1.500.000 |

Os CSVs contêm apenas demonstrações DFP; setor e UF da tabela são metadados
fictícios para orientar os cenários dos testes posteriores.
