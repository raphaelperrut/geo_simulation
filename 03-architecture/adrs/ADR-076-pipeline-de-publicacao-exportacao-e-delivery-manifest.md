# ADR-076 — Pipeline de publicação, exportação e Delivery Manifest

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo / revalidação v2
- **Escopo:** Processing
- **Classe:** Publishing and export
- **Issues:** GEO-1903, GEO-2301, GEO-2302, GEO-2303, GEO-2304, GEO-2305, GEO-2802, GEO-3206
- **Depende de:** ADR-015, ADR-020, ADR-022, ADR-049, ADR-053, ADR-062, ADR-065, ADR-071, ADR-075
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

Exportação e publicação estavam distribuídas entre Artifact, COG, vetor, auditoria e policy gates. Faltava decidir como uma solicitação se torna entrega imutável, quais validações ocorrem, como perdas de formato são declaradas e como o destinatário verifica conteúdo, lineage e autorização.

## Drivers

- explicitar decisão material que permanecia apenas na baseline/issues;
- preservar boundaries, contratos, segurança e referência geoespacial;
- permitir testes de conformidade, evolução e rollback;
- evitar implementações ad hoc por cliente, formato ou equipe.

## Opções avaliadas

- ExportRun/PublicationRun coordenado por Processing com DeliveryManifest
- Endpoints síncronos gerando arquivos ad hoc
- Expor diretamente object keys internas
- Cada contexto implementar sua própria publicação

## Decisão

- Processing coordena `ExportRun`/`PublicationRun`; o contexto owner produz os dados e Storage registra os Artifacts. Publicação não transfere ownership do dado-fonte.
- Toda entrega materializa `DeliveryManifest` versionado e imutável contendo artifacts/sha256/size/media type, formatos e CRS, input lineage, versões de algoritmo/template/modelo/policy, classificação observed/synthetic/derived, warnings/degradações e timestamps/actor.
- Antes da entrega são reavaliados autorização, ProviderPolicy/licença, classificação, quality gates, validade geoespacial, limites de tamanho e regras do formato. Falha bloqueante impede publicação; exportação degradada requer warning explícito e policy que a permita.
- Downloads usam referências/URLs assinadas curtas e auditadas; object keys internas não são contrato público. Regenerar export com parâmetros ou versão diferente cria novo ExportRun/Artifacts/manifest.

## Consequências

- entregas verificáveis e reproduzíveis
- maior custo de manifest/policy/quality checks
- separação clara entre gerar, exportar e publicar
- clientes GIS recebem formatos e limitações explícitos

## Invariantes e restrições

- Nenhuma publicação contorna policy gate ou quality gate.
- DeliveryManifest e artifacts publicados não são alterados in-place.
- Checksum do manifest e de cada item é verificável.
- Expiração do link não altera retenção nem identidade do Artifact.

## Migração e rollback

Exports legados podem ser encapsulados por manifest de migração se hashes e lineage forem verificáveis; caso contrário permanecem históricos não publicáveis. Rollback despublica referências sem apagar artifacts/evidência sujeitos a retenção.

## Evidências e validação

- E2E export PNG/GeoTIFF/COG/vetor
- manifest schema + valid/invalid fixtures
- policy/license/quality negative tests
- download assinado, expiração e checksum verification

## Rastreabilidade

- issues: `GEO-1903, GEO-2301, GEO-2302, GEO-2303, GEO-2304, GEO-2305, GEO-2802, GEO-3206`;
- DDD: `03-architecture/ddd/`;
- matriz: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- mudança material exige ADR sucessor, contratos/migrations compatíveis e evidência.
