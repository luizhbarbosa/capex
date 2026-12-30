# Conferência dos números (T28)

Coleta real executada em **30/12/2026** com `python -m capex` (`ano_referencia = 2025`; 252 empresas sem falha; 52 com falha; 304 registros gravados no MySQL local).

A comparação abaixo foi feita entre os valores gravados em `dado_anual` e os CSVs oficiais dentro de `pipeline/dados/dfp_cia_aberta_2025.zip` (`ORDEM_EXERC = ÚLTIMO`, `ESCALA_MOEDA = MIL`, maior `VERSAO`, consolidada com fallback para individual). A coluna `página` fica pendente de conferência manual no PDF publicado pela empresa.

| empresa | ano | campo | sistema | documento | página | diferença | causa | quem |
|---|---|---|---|---|---|---|---|---|
| MELIUZ S.A. (`14.110.585/0001-07`) — Comunicação e Informática | 2025 | CAPEX | R$ 360.159.000,00 | DFC_MI con v1: `6.02.01` (−23.000) + `6.02.03` (−360.136) mil | pendente (PDF) | R$ 0,00 | Igual ao CSV. Atenção: intangível muito alto frente à receita; conferir nota explicativa da DFP publicada. | Conferência automatizada (CSVs CVM) |
| MELIUZ S.A. (`14.110.585/0001-07`) — Comunicação e Informática | 2025 | Receita | R$ 460.204.000,00 | DRE con v1: `3.01` (460.204) mil | pendente (PDF) | R$ 0,00 | Igual ao CSV. | Conferência automatizada (CSVs CVM) |
| TOTVS S.A (`53.113.791/0001-22`) — Comunicação e Informática | 2025 | CAPEX | R$ 257.628.000,00 | DFC_MI con v1: `6.02.03` (−159.804) + `6.02.04` (−97.824) mil | pendente (PDF) | R$ 0,00 | Igual ao CSV. | Conferência automatizada (CSVs CVM) |
| TOTVS S.A (`53.113.791/0001-22`) — Comunicação e Informática | 2025 | Receita | R$ 5.771.867.000,00 | DRE con v1: `3.01` (5.771.867) mil | pendente (PDF) | R$ 0,00 | Igual ao CSV. | Conferência automatizada (CSVs CVM) |
| TELEFÔNICA BRASIL S.A. (`02.558.157/0001-62`) — Telecomunicações | 2025 | CAPEX | R$ 9.457.557.000,00 | DFC_MI con v1: `6.02.01` (−9.457.557) mil | pendente (PDF) | R$ 0,00 | Igual ao CSV. | Conferência automatizada (CSVs CVM) |
| TELEFÔNICA BRASIL S.A. (`02.558.157/0001-62`) — Telecomunicações | 2025 | Receita | R$ 59.595.000.000,00 | DRE con v1: `3.01` (59.595.000) mil | pendente (PDF) | R$ 0,00 | Igual ao CSV. | Conferência automatizada (CSVs CVM) |
| CLARO S.A. (`40.432.544/0001-47`) — Telecomunicações | 2025 | CAPEX | R$ 9.224.950.000,00 | DFC_MD con v1: `6.02.01` (−9.224.950) mil | pendente (PDF) | R$ 0,00 | Igual ao CSV. Atenção: holding CLARO TELECOM PARTICIPAÇÕES S.A. também consta no setor com consolidado semelhante. | Conferência automatizada (CSVs CVM) |
| CLARO S.A. (`40.432.544/0001-47`) — Telecomunicações | 2025 | Receita | R$ 51.691.091.000,00 | DRE con v1: `3.01` (51.691.091) mil | pendente (PDF) | R$ 0,00 | Igual ao CSV. | Conferência automatizada (CSVs CVM) |
| EQUATORIAL S.A. (`03.220.438/0001-73`) — Energia Elétrica | 2025 | CAPEX | R$ 8.095.382.000,00 | DFC_MI con v2: `6.02.01` (−8.095.382) mil | pendente (PDF) | R$ 0,00 | Igual ao CSV. | Conferência automatizada (CSVs CVM) |
| EQUATORIAL S.A. (`03.220.438/0001-73`) — Energia Elétrica | 2025 | Receita | R$ 52.073.804.000,00 | DRE con v2: `3.01` (52.073.804) mil | pendente (PDF) | R$ 0,00 | Igual ao CSV. | Conferência automatizada (CSVs CVM) |
| NEOENERGIA S.A (`01.083.200/0001-18`) — Energia Elétrica | 2025 | CAPEX | R$ 7.510.000.000,00 | DFC_MI con v1: `6.02.01` (−339.000) + `6.02.02` (−7.171.000) mil | pendente (PDF) | R$ 0,00 | Igual ao CSV. Soma imobilizado/intangível + ativo contratual de distribuição. | Conferência automatizada (CSVs CVM) |
| NEOENERGIA S.A (`01.083.200/0001-18`) — Energia Elétrica | 2025 | Receita | R$ 52.633.000.000,00 | DRE con v1: `3.01` (52.633.000) mil | pendente (PDF) | R$ 0,00 | Igual ao CSV. | Conferência automatizada (CSVs CVM) |
| EQUATORIAL PARÁ DISTRIBUIDORA DE ENERGIA S.A. (`04.895.728/0001-80`) — Energia Elétrica (distribuição) | 2025 | CAPEX | R$ 3.249.116.000,00 | DFC_MI ind v2: `6.02.01` (−3.249.116) mil | pendente (PDF) | R$ 0,00 | Igual ao CSV. Empresa distribuidora sem consolidada; usada demonstração individual v2. | Conferência automatizada (CSVs CVM) |
| EQUATORIAL PARÁ DISTRIBUIDORA DE ENERGIA S.A. (`04.895.728/0001-80`) — Energia Elétrica (distribuição) | 2025 | Receita | R$ 12.223.744.000,00 | DRE ind v2: `3.01` (12.223.744) mil | pendente (PDF) | R$ 0,00 | Igual ao CSV. | Conferência automatizada (CSVs CVM) |

## Pontos para atenção na revisão humana
1. **Conferência no PDF publicado**: validar página/nota explicativa da DFP 2025 de cada empresa acima.
2. **Holdings + controladas no mesmo setor**: `CLARO S.A.` e `CLARO TELECOM PARTICIPAÇÕES S.A.` aparecem ambas em `Telecomunicações` com números consolidados praticamente iguais; avaliar regra de negócio futura (e casos semelhantes em `Energia Elétrica`, como `EQUATORIAL S.A.` e `EQUATORIAL PARÁ DISTRIBUIDORA`).
3. **MELIUZ S.A. (`6.02.03`)**: o valor de adições do intangível (R$ 360,1 mi) é muito alto em relação à receita (R$ 460,2 mi); confirmar na nota explicativa da DFP se corresponde a ativos operacionais ou criptoativos.
4. **Locais de investimento (`db/seeds/002_locais.sql`)**: não preenchido automaticamente porque exige fonte documental por UF (ex.: relatório de RI/DFP com abertura geográfica). Sem esse registro, o sistema atribui o total à UF da sede e indica `"sede"`.
