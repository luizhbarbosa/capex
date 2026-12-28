# Arquitetura

Um só repositório, três módulos independentes (monólito modular).

```
CVM (ZIP/CSV) ──┐
                ├─> pipeline (Python) ──> MySQL <── api (FastAPI) <── frontend (React)
Banco Central ──┘     coleta → limpeza → cálculo de apoio → carga
```

## Pastas e responsabilidades
| Pasta | Faz | Pode importar |
|---|---|---|
| `pipeline/src/capex/coleta` | baixar arquivos | `config` |
| `pipeline/src/capex/limpeza` | transformar tabelas (funções puras) | `config` |
| `pipeline/src/capex/calculo` | IPCA e ano de referência (puras) | nada do app |
| `pipeline/src/capex/carga` | gravar no MySQL | `config` |
| `api/app/rotas` | receber requisições | `servicos`, `schemas` |
| `api/app/servicos` | regras de ranking (puras) | `schemas` |
| `api/app/repositorios` | consultas SQL | `banco` |
| `frontend/src/telas` | páginas | `componentes`, `servicos`, `utils` |
| `frontend/src/componentes` | peças visuais | `utils` |
| `frontend/src/servicos` | chamar a API | nada do app |

## Onde cada conta é feita
- **Pipeline:** grava valores **nominais** (como vieram) e o IPCA.
- **API (`servicos`):** corrige pela inflação, soma, calcula intensidade e tendência.

## Como expandir
Nova área: linhas em `area`, `setor` e `area_setor`. Nova fonte: novo arquivo em `coleta` e, se preciso, nova tabela.

## Hospedagem inicial (proposta, confirmar antes de usar)
GitHub Pages (site), Render gratuito (API, dorme quando parada), GitHub Actions (coleta semanal).
Banco hospedado: **em aberto**. A coleta automática só funciona depois dessa escolha.
