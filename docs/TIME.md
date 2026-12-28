# Trabalho em time com agentes de IA

## Frentes sugeridas
| Frente | Tarefas | Quem |
|---|---|---|
| Base e integração | T01–T04, T28–T32 | |
| Coleta e limpeza | T05–T13 | |
| Carga no banco | T14–T17 | |
| API | T18–T22 | |
| Tela | T23–T27 | |

## Git
- Uma branch por tarefa: `tarefa/T05-download-cvm`. Commit: `T05: baixa o ZIP da DFP`.
- Ninguém envia direto para `main`. Outra pessoa revisa o pull request.
- Antes de começar, atualize a branch. Arquivo compartilhado (`docs/TAREFAS.md`, `docs/MEMORIA.md`,
  `config.py`): altere só a sua linha.

## Agentes
- Um agente por pasta de trabalho por vez.
- Sempre passe o arquivo da tarefa e exija o plano antes do código.
- Quem pediu é responsável: leia o diff e rode os testes. Não aceite número que você não conferiu.
- Não cole senhas nem o `.env` no chat do agente.
