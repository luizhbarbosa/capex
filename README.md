# Monitoramento de CAPEX

Onde as empresas estão investindo? Projeto da ACE III (UFRB).

> Este pacote é o **esqueleto**: documentação, pastas e banco. O código é construído pelas tarefas.

## Por onde começar
1. `docs/ESCOPO.md`: o que entra e o que não entra.
2. `docs/ARQUITETURA.md`: como as partes se ligam.
3. `docs/TIME.md`: como dividir o trabalho e usar os agentes.
4. `docs/TAREFAS.md`: a lista, em ordem. Comece pela T01.

## Pré-requisitos
Git, Python 3.11+, Node.js 22+ e Docker (para o MySQL local).

## Banco local
```bash
cp .env.example .env      # troque as senhas
docker compose up -d
```
Na primeira subida, o MySQL executa os arquivos de `db/migrations` e `db/seeds`.
Para recriar do zero: `docker compose down -v && docker compose up -d`.
