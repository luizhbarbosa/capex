# Memória do projeto

## Estado atual
Esqueleto criado: documentação, pastas, esquema do banco e áreas iniciais. Não há código da aplicação.

## Decisões
| Decisão | Motivo |
|---|---|
| React (JavaScript), Python e MySQL | escolha do time |
| FastAPI entre React e MySQL (proposta) | o navegador não acessa o banco |
| CAPEX realizado pelo caixa pago | dá para automatizar; o relatório da ACE usou adições |
| Sem local da obra, conta na sede | decisão do time |

## Em aberto
- Hospedagem do banco.
- Itens marcados (proposta) em REGRAS_DE_DADOS.md.
- Aprovação do professor.

## Registro (uma linha por tarefa)
- T01: configurado o pacote Python, as dependências fixadas e o módulo de configuração; o teste passa via `PYTHONPATH`, mas a instalação editável aguarda Python 3.11+ (o ambiente disponível tem Python 3.10.7).
T02: MySQL 8.4 local conferido via Docker (8 tabelas, 4 linhas em area_setor, acentos corretos). Nesta máquina, DB_PORT=3308 porque a 3306 estava ocupada.
T03: ZIP DFP 2025 e cadastro da CVM conferidos em 29/12/2026; colunas, valores distintos e grafias de setor registrados em REGRAS_DE_DADOS.md. A conta `6.02.01` de imobilizado e intangível foi conferida na DFC de uma companhia de energia. Grafias do seed já correspondiam às fontes; revisão por outra pessoa pendente.
T04: fixtures fictícias DFP de 2023 e 2025 criadas com colunas, nomes, separador e codificação da CVM; `zip_dfp(ano)` monta o ZIP em `tmp_path`; `test_fixtures_abrem` passou e a tarefa foi revisada.
T05: `baixar_dfp(ano, pasta, get)` baixa o ZIP com timeout, até três tentativas para falhas de rede, validação antes de `os.replace` e preservação do arquivo existente em caso de ZIP inválido; os quatro testes com rede simulada passaram e a tarefa foi revisada.
T06: `baixar_cadastro` salva o CSV da CVM temporariamente e substitui o destino após sucesso; `baixar_ipca` retorna tuplas (ano, mês, Decimal) e rejeita resposta vazia. Cinco testes com rede simulada passaram, incluindo três tentativas após timeout em ambos os downloads; a tarefa foi revisada.
T07: `ler_demonstracao` lê DFC MI/MD e DRE do ZIP, filtra `ÚLTIMO`, escolhe consolidada com fallback individual, aplica maior versão e escala em `Decimal`. Se um arquivo MI/MD não estiver presente no ZIP, ele é ignorado. Seis testes passaram e a tarefa foi revisada.
