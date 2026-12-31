# Tarefas

Faça na ordem das dependências. Detalhes de cada uma em `docs/tarefas/`.

| Feita | Tarefa | Depende de | Responsável |
|---|---|---|---|
| [x ] | [T01. Criar o repositório e o ambiente Python](tarefas/T01.md) (código pronto; validação da instalação pendente de Python 3.11+) | nada | |
| [ x] | [T02. Subir o MySQL local](tarefas/T02.md) | T01 | |
| [x ] | [T03. Explorar os arquivos reais da CVM](tarefas/T03.md) (conferência feita; revisão por outra pessoa pendente) | T01 | |
| [x] | [T04. Criar os dados fictícios de teste](tarefas/T04.md) | T03 | |
| [x] | [T05. Baixar o ZIP das demonstrações](tarefas/T05.md) | T01 | |
| [x] | [T06. Baixar o cadastro e o IPCA](tarefas/T06.md) | T01 | |
| [x] | [T07. Ler e selecionar as linhas](tarefas/T07.md) | T04, T05 | |
| [x] | [T08. Extrair o CAPEX](tarefas/T08.md) | T07 | |
| [x] | [T09. Extrair a receita](tarefas/T09.md) | T07 | |
| [x] | [T10. Classificar empresas por setor](tarefas/T10.md) | T03, T04, T06 | |
| [x] | [T11. Montar a tabela final por empresa e ano](tarefas/T11.md) | T08, T09, T10 | |
| [x] | [T12. Calcular o IPCA anual](tarefas/T12.md) | T06 | |
| [x] | [T13. Descobrir o ano de referência](tarefas/T13.md) | T05, T10 | |
| [x] | [T14. Conectar o pipeline ao banco](tarefas/T14.md) | T02 | |
| [x] | [T15. Gravar empresas e valores sem duplicar](tarefas/T15.md) | T11, T14 | |
| [x] | [T16. Gravar IPCA e histórico de execução](tarefas/T16.md) | T12, T14 | |
| [x] | [T17. Criar o comando da coleta completa](tarefas/T17.md) (aprovada; coleta com fontes reais pendente) | T13, T15, T16 | |
| [x] | [T18. Criar o projeto da API](tarefas/T18.md) (aplicação e testes aprovados pelo usuário) | T02 | |
| [x] | [T19. Escrever as consultas](tarefas/T19.md) (consultas e testes aprovados pelo usuário) | T18 | |
| [x] | [T20. Calcular ranking, intensidade e tendência](tarefas/T20.md) (cálculos e testes aprovados pelo usuário) | T18 | |
| [x] | [T21. Criar as rotas de status e áreas](tarefas/T21.md) (rotas e testes aprovados pelo usuário) | T19 | |
| [x] | [T22. Criar as rotas de ranking e empresas](tarefas/T22.md) | T19, T20, T21 | |
| [x] | [T23. Criar o projeto React](tarefas/T23.md) (estrutura, teste e build aprovados pelo usuário) | T01 | |
| [x] | [T24. Chamar a API e formatar valores](tarefas/T24.md) | T23 | |
| [x] | [T25. Tela com seletor de área e ranking](tarefas/T25.md) | T24 | |
| [x] | [T26. Gráfico e lista de empresas](tarefas/T26.md) | T25 | |
| [x] | [T27. Cabeçalho, avisos e fonte](tarefas/T27.md) (componentes e testes aprovados pelo usuário) | T26 | |
| [x] | [T28. Conferir os números à mão](tarefas/T28.md) (conferência contra CSVs da CVM feita; revisão PDF e `002_locais.sql` pendentes) | T17 | |
| [x] | [T29. Testar o sistema de ponta a ponta](tarefas/T29.md) (coleta, testes e conferência headless concluídos; revisão por outra pessoa pendente) | T17, T22, T27 | |
| [ ] | [T30. Publicar banco, API e site](tarefas/T30.md) | T29 | |
| [ ] | [T31. Agendar a coleta semanal](tarefas/T31.md) | T30 | |
| [ ] | [T32. Preparar a demonstração ao professor](tarefas/T32.md) | T29 | |
| [x] | [T33. Aviso de dupla contagem](tarefas/t33) | T27 | |
| [x] | [T34. Gráfico legível](tarefas/T34) (aprovada pelo usuário) | T33 | |
| [x] | [T35. Padrão visual e botões de área](tarefas/T35.md) (paleta, botões acessíveis e responsividade conferidos; 21 testes e build passaram) | T34 | |
| [x] | [T36. Cartões de resumo](tarefas/T36.md) (três cartões preliminares; 23 testes e build passaram; desktop e 360 px conferidos) | T35 | |
| [ ] | [T37. Setores e lista de empresas](tarefas/T37.md) | T35 | |


