# ADR-052 — Serviço dinâmico de tiles e previews

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** Raster
- **Classe:** Delivery adapter
- **Issues:** GEO-0604, GEO-0605, GEO-1603, GEO-2201, GEO-2902
- **Depende de:** ADR-001, ADR-003, ADR-022, ADR-058
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline citava TiTiler/rio-tiler, mas faltava uma decisão sobre tiles dinâmicos, cache, autorização, previews e relação com o artefato canônico.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- Tiles dinâmicos de COG com cache por hash
- Pré-gerar pirâmides para todos os rasters
- Servir GeoTIFF integral ao browser
- Guardar preview como produto canônico

## Decisão

- Usar rio-tiler/TiTiler atrás de adapter/API para tiles e previews dinâmicos de COG/rasters autorizados.
- URLs/requests são tenant e policy scoped; acesso direto ao bucket não substitui autorização. Signed URLs, quando usadas, são curtas e limitadas.
- Cache usa Artifact hash + parâmetros de renderização + tile address; artefato imutável permite cache agressivo. Mudança de style/palette cria chave diferente.
- Preview é representação derivada e descartável; export/publicação canônica continua sendo Artifact validado. Pirâmides pré-geradas só por evidência de custo/latência.

## Consequências

- Boa latência e menor duplicação de storage.
- Dependência operacional do tile service.
- Cache precisa respeitar tenant/policy.
- Previews podem ser regenerados.

## Invariantes e restrições

- Tile não contorna policy gate.
- Cache de um tenant não é endereçável por outro.
- Preview não substitui resultado de quality gate.
- No-data/alpha e CRS são preservados.

## Migração e rollback

Fallback permitido é leitura/polling de preview gerado explicitamente, sem mudar o Artifact canônico. Pré-geração generalizada exige ADR sucessor.

## Evidências e validação

- E2E MapLibre/TiTiler
- teste de cache isolation
- p95 warm conforme NFR
- teste de signed URL expirado
- comparação visual/alpha

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
