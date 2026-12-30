# Teste final ponta a ponta

- **Data:** 30/12/2026
- **Quem testou:** Codex

| Passo | Esperado | Obtido |
|---|---|---|
| Banco do zero (`docker compose down -v` e `docker compose up -d`) | MySQL inicia com esquema e áreas/setores iniciais | Passou. Volume `capex_dados_mysql` recriado; MySQL 8.4 iniciou na porta local 3308. |
| Preparar banco de integração e rodar `pytest` do pipeline | Testes de integração e unitários passam | Passou após criar `capex_teste` e aplicar a migration e o seed existentes: 52 testes passaram. |
| Rodar `pytest` da API | Testes passam | Passou: 18 testes. Aviso de depreciação Starlette/httpx. |
| Rodar `npm test` | Testes da tela passam | Passou: 19 testes em 6 arquivos. Recharts emite aviso de dimensões zero nos testes de JSDOM. |
| Coleta real no banco vazio (`python -m capex`) | Coleta termina com sucesso e persiste dados | Passou com acesso às fontes: referência 2025, 252 empresas sem falha, 52 com falha e 304 registros gravados. |
| Consultar status, áreas, ranking e empresas pela API | API retorna dados com anos, fonte e empresas | Passou: status 2025/2023; áreas Computação e Elétrica; ranking de Elétrica com 2 setores; 107 empresas no primeiro setor e fonte `DFP da CVM 2025`. |
| Inserir “Área Teste” ligada a Telecomunicações, recarregar e remover | Nova área aparece sem alterar código e deixa de aparecer após remoção | Passou: API listou a área e o ranking retornou Telecomunicações; Chrome headless renderizou a área no seletor. Após remover, API listou apenas Computação e Elétrica. |
| API fora do ar | Tela mostra erro com opção de tentar novamente | Passou em Chrome headless com a API parada: erro `Failed to fetch` e botão “tentar de novo” visíveis. |

## Critérios de `docs/ESCOPO.md`

- [x] Coleta grava empresas e registra falhas: 252 sem falha, 52 com falha; coleta terminou com 304 registros.
- [x] Empresas conferidas à mão, incluindo transmissão/distribuição: conferência anterior em `docs/CONFERENCIA.md`.
- [x] Repetição sem duplicação: `test_repetir` passou no pipeline.
- [x] Área, ranking, fonte e ano: API consultada com sucesso; testes automatizados e renderização no Chrome headless passaram.
- [x] Avisos de companhias abertas e local na sede: presentes no DOM renderizado; testes automatizados passaram.
- [x] Área adicionada ao banco aparece na tela sem mudança de código: confirmada pela API e no seletor/ranking renderizados; área removida ao final.

## Pendências

- Outra pessoa deve revisar o resultado.
- O reset recria apenas o banco `capex`; para os testes de integração, foi necessário criar `capex_teste`, conceder acesso ao usuário local e aplicar nele `db/migrations/001_esquema.sql` e `db/seeds/001_areas_setores.sql`.
