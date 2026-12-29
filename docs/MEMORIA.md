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