# AGENTS.md: Monitoramento de CAPEX

Sistema web que mostra quanto as companhias abertas investem (CAPEX), por área de engenharia, em valor e em
proporção à receita. MVP: Computação e Elétrica. Público inicial: a faculdade (UFRB).
Código, documentação e interface em português do Brasil.

## Antes de qualquer tarefa
1. Leia `docs/ESCOPO.md`, `docs/MEMORIA.md` e o arquivo da tarefa em `docs/tarefas/`.
2. Mexeu em dados ou cálculo: leia `docs/REGRAS_DE_DADOS.md`.
3. Mexeu em banco: `docs/BANCO.md`. Em API: `docs/API.md`. Em tela: `docs/TELAS.md`.
4. Mostre um plano curto e os arquivos que vai alterar. Espere o OK da pessoa.

## Stack
Python 3.11+ (pandas, SQLAlchemy, FastAPI, pytest) · MySQL 8 · React + Vite em JavaScript (Vitest).

## Regras invioláveis
- Nunca invente número, empresa, fonte ou nome de coluna. Se o arquivo real for diferente do documentado,
  pare, avise e atualize a documentação.
- Todo valor exibido tem fonte e ano.
- Dinheiro em reais, `DECIMAL(20,2)` no banco e `Decimal` ou inteiro nos cálculos. Não use float para somar dinheiro no banco.
- Intensidade do setor = soma do CAPEX / soma da receita. Nunca média de porcentagens.
- Não some valores de áreas diferentes: um setor pode pertencer a mais de uma.
- Nenhum nome de área ou setor fixo no código: vêm do banco.
- Carregar os mesmos dados duas vezes não duplica registros.
- Senhas e chaves só em `.env`. Nunca leia nem versione o `.env`.
- O React fala apenas com a API, nunca com o banco.
- Migration já aplicada em banco compartilhado não se edita: crie outra.
- Testes usam dados fictícios em `pipeline/tests/fixtures`.

## Forma de trabalhar
Uma tarefa por vez, só nos arquivos listados nela, teste junto, diff pequeno.
Precisa mexer em outro arquivo ou adicionar dependência? Pergunte antes.

## Ao terminar
1. Rode os testes da tarefa.
2. Marque a tarefa em `docs/TAREFAS.md` e acrescente uma linha em `docs/MEMORIA.md`.
3. Diga o que não foi testado.
