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
T08: `extrair_capex` normaliza acentos, filtra contas 6.02 com palavras-chave e saídas negativas, descarta subcontas quando a conta superior também foi selecionada e soma em `Decimal`. Sem conta válida retorna `None`; também preserva `versao` e `demonstracao` da DFC para a montagem final. Os quatro testes passaram e a tarefa foi revisada.
T09: `extrair_receita` seleciona apenas `cd_conta == "3.01"` e retorna valores como `Decimal`; receita zero permanece presente e empresas sem essa conta não entram no resultado. Também preserva `versao` e `demonstracao` da DRE. Os três testes passaram e a tarefa foi revisada.
T10: `normalizar_setor` remove prefixo de holding, acentos e diferenças de caixa; `classificar` usa a lista de setores recebida, prioriza registros `ATIVO` por CNPJ e devolve UF da sede. Os quatro testes com dados fictícios passaram e a tarefa foi revisada.
T11: `montar` faz left join por CNPJ partindo das empresas classificadas, converte ausências em `None`, marca CAPEX ausente como `conferir` e gera falhas com motivo. A versão e a demonstração vêm da DFC, com fallback para metadados da DRE. Quatro testes de montagem e sete testes de regressão de CAPEX/receita passaram; a tarefa foi revisada.
T12: `acumular` compõe variações mensais com `Decimal`, arredonda percentuais anuais para quatro casas e omite anos sem os 12 meses distintos. Os três testes passaram e a tarefa foi revisada.
T13: `ano_referencia` procura do ano atual para trás, compara a cobertura com 80% do ano anterior por aritmética inteira, ignora contagens `None` e memoriza resultados para não repetir chamadas. Os quatro testes passaram e a tarefa foi revisada.
T14: `criar_engine` usa `url_banco` e habilita CA do `certifi` quando `DB_SSL=true`; `setores_ativos` consulta setores ligados a áreas ativas. Testes de integração usam transação revertida; os dois testes passaram. `certifi` e `cryptography` foram adicionados para TLS e autenticação PyMySQL/MySQL; a tarefa foi revisada.
T15: `gravar` faz upsert de empresa e dado anual na transação do chamador, resolve setor pelo nome quando não há `setor_id` e impede que versão menor substitua dado anual mais novo. Cinco testes de integração passaram, incluindo idempotência e rollback em savepoint; a tarefa foi revisada.
T16: `gravar_ipca` faz upsert do acumulado anual; `abrir_execucao` e `fechar_execucao` registram início, fim, status, ano, contagens e mensagem sem confirmar a transação do chamador. Os dois testes de integração passaram e a tarefa foi revisada.
T17: `python -m capex` agora coordena seleção do ano, downloads, limpeza de N e N-2, IPCA e carga transacional; recusa cobertura abaixo da metade da última coleta bem-sucedida, registra resumo e exporta falhas para `pipeline/dados/falhas.csv`. Os quatro testes passaram no banco isolado `capex_teste`; tarefa aprovada pelo usuário. Execução com fontes reais ainda pendente.
T18: criada a aplicação FastAPI com CORS limitado a `API_ORIGENS`, dependência `get_conn`, rota `/saude` e versões fixas dos pacotes. `pytest tests/test_saude.py -v` passou nos dois casos; Uvicorn serviu `/docs` (200) e `/saude` retornou `ok`. A tarefa foi aprovada pelo usuário. A dependência Starlette emite aviso de depreciação no TestClient usando `httpx`; conexão real ao MySQL ainda não testada.
T19: criado o repositório somente leitura com consultas parametrizadas para áreas, setores, dados de N e N-2, IPCA, locais e última execução bem-sucedida. Os três testes especificados passaram contra `capex_teste`; a fixture reverte os registros criados. Tarefa aprovada pelo usuário.
T20: criado o serviço puro de ranking com fatores IPCA em `Decimal`, agregação de CAPEX/intensidade, tendência com limites inclusivos de ±10%, ordenação por CAPEX e distribuição por UF com saldo na sede. Os sete testes passaram, incluindo base zero/ausente e as regras de local com valor, UF única e fallback à sede. Tarefa aprovada pelo usuário.
T21: criados os schemas `Status` e `Area` e as rotas `GET /api/status` (503 com `"Sem dados carregados"` sem execução concluída) e `GET /api/areas`, registradas em `app/main.py`. Os três testes de `tests/test_geral.py` passaram com `monkeypatch` e `get_conn` sobrescrito; integração com MySQL real ainda não testada. Tarefa aprovada pelo usuário.
T22: criados os schemas `SetorRanking`, `RankingArea` e `EmpresaSetor` e as rotas `GET /api/areas/{area_id}/ranking` (404 para área inexistente, 503 sem coleta) e `GET /api/setores/{setor_id}/empresas`, registradas em `app/main.py`, com valores monetários formatados como texto com 2 casas decimais. Os três testes de `tests/test_rotas_ranking.py` passaram; integração com MySQL real e revisão por outra pessoa pendentes.
T23: criado o projeto React + Vite (JavaScript) em `frontend/` preservando as subpastas existentes, com Vitest (`jsdom`), Testing Library, `envDir: '..'` para ler `VITE_API_URL` da raiz e scripts `dev`, `build` e `test`. `npm test` (1 teste: título) e `npm run build` passaram; `npm run dev` ainda não testado. Tarefa aprovada pelo usuário.
T24: criados `src/servicos/api.js` (`getStatus`, `getAreas`, `getRanking`, `getEmpresas` com erro quando `!res.ok`) e `src/utils/formatar.js` (`dinheiro` em mil/mi/bi e `percentual` em pt-BR, com `"sem dado"` para ausência e suporte a negativos). `npm test` passou nos 10 testes (3 arquivos); chamadas reais à API e revisão por outra pessoa pendentes.
T25: criados `SeletorArea`, `TabelaRanking` (tendência com símbolo e texto, rolagem própria e nomes de área/setor vindos da API) e `Painel` (estados carregando, erro com botão `"tentar de novo"` e vazio), integrados ao `App.jsx`. `npm test` passou nos 14 testes (4 arquivos); teste com API real, layout em 360 px e revisão por outra pessoa pendentes.
