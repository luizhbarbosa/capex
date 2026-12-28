# Banco de dados

MySQL 8. Esquema em `db/migrations/001_esquema.sql`; áreas e setores em `db/seeds/001_areas_setores.sql`.

```
area ─< area_setor >─ setor ─< empresa ─< dado_anual
                                     └──< local_investimento
indice_ipca      execucao_coleta
```

| Tabela | Chave | Para quê |
|---|---|---|
| `area` | id | engenharias |
| `setor` | id | setores da CVM |
| `area_setor` | area_id + setor_id | um setor pode servir a várias áreas |
| `empresa` | cnpj | nome, UF da sede e setor |
| `dado_anual` | cnpj + ano | valores nominais, versão e fonte |
| `local_investimento` | cnpj + ano + uf | local informado à mão, com fonte |
| `indice_ipca` | ano | inflação acumulada no ano |
| `execucao_coleta` | id | histórico; a tela usa a última com sucesso |

Sem gatilhos nem procedimentos armazenados, para facilitar a troca de hospedagem.
