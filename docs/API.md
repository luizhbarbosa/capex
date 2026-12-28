# API (somente leitura)

Base local: `http://localhost:8000`. Valores dos exemplos são **fictícios**. Intensidade é fração (0.13 = 13%).

## GET /api/status
```json
{"ano_referencia": 2025, "ano_base": 2023, "atualizado_em": "2027-01-04T03:00:00Z", "fonte": "CVM - DFP"}
```
Sem coleta concluída: `503` com `{"detail": "Sem dados carregados"}`.

## GET /api/areas
```json
[{"id": 1, "nome": "Computação"}, {"id": 2, "nome": "Elétrica"}]
```

## GET /api/areas/{area_id}/ranking
```json
{"area": "Elétrica", "setores": [
  {"setor_id": 3, "setor": "Energia Elétrica", "capex": "130000000.00", "intensidade": 0.13,
   "variacao": 0.30, "tendencia": "crescendo", "empresas": 12, "empresas_fora": 2}
]}
```
Área inexistente: `404`.

## GET /api/setores/{setor_id}/empresas
```json
[{"cnpj": "00.000.000/0001-00", "nome": "Empresa Exemplo", "capex": "20000000.00",
  "intensidade": 0.10, "uf": "BA", "origem_uf": "sede", "situacao": "ok",
  "fonte": "dfp_cia_aberta_2025.zip"}]
```
Valores em dinheiro vão como texto para não perder precisão. Campo sem dado: `null`.
