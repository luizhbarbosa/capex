# Escopo do MVP

## Objetivo
Mostrar onde o investimento das companhias abertas está mais aquecido, por área de engenharia,
em valor (R$) e em proporção à receita, com atualização automática.

## Dentro
| ID | Funcionalidade |
|---|---|
| F01 | Coletar CAPEX, receita, setor e UF nos dados abertos da CVM |
| F02 | Tratar e padronizar os dados |
| F03 | Escolher a área (Computação ou Elétrica) e ver o ranking de setores |
| F04 | Ver CAPEX, intensidade e as empresas de cada setor, com a UF |
| F05 | Comparar o ano mais recente (N) com N-2, corrigido pelo IPCA |
| F06 | Atualizar toda semana sem duplicar |
| F07 | Mostrar fonte, ano e data da última atualização |

Cobertura: **todas as companhias abertas** dos setores ligados às duas áreas, incluindo holdings.

## Fora
Demais engenharias, filtro por região, investimentos anunciados, login, previsões, vagas e salários,
empresas fechadas, dados trimestrais.

## Requisitos não funcionais
- Rastreável, fácil de ler por quem não é do grupo, sem custo na fase inicial.
- Funciona no navegador do computador e do celular.
- Nova área entra só com dados no banco, sem mudar código.

## Pronto quando
- [ ] A coleta grava as empresas dos setores e lista as que falharam.
- [ ] Empresas de cada setor conferidas à mão, incluindo uma de transmissão ou distribuição de energia.
- [ ] Rodar de novo não duplica registros.
- [ ] O usuário escolhe a área e vê o ranking com fonte e ano.
- [ ] A tela avisa que só há companhias abertas e que o local pode ser a sede.
- [ ] Uma área de teste inserida no banco aparece na tela sem mudar código.
