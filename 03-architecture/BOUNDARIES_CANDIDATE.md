# Bounded Contexts canônicos

**Status:** `APPROVED`  
**Data:** 2026-07-15  
**Decisão:** ADR-041  
**Documento detalhado:** `ddd/BOUNDED_CONTEXTS.md`

Os contextos canônicos são:

1. Identity;
2. Projects;
3. Catalog;
4. Raster;
5. Editing;
6. Segmentation;
7. AI;
8. Storage;
9. Processing;
10. Analysis.

A lista anterior de 19 candidatos foi consolidada na Fase C. Organizations foi incorporado a Identity; Source Catalog, Provider Policy e Templates foram consolidados em Catalog; Vectorization foi incorporado a Segmentation; Workflow & Jobs, Publishing, Export e Quotas foram consolidados em Processing; Artifacts e retenção foram consolidados em Storage. Audit/Provenance e Operations/Diagnostics tornaram-se capacidades transversais e read models, sem ownership universal de dados de negócio.

## Regras de fronteira

1. Cada aggregate, tabela, evento e contrato possui um único owner.
2. Um contexto não escreve diretamente em tabela ou aggregate de outro contexto.
3. Integração síncrona usa API/port publicado; integração assíncrona usa evento versionado e outbox.
4. Read models compostos podem existir, mas não se tornam fonte de verdade.
5. UI, API, workers, bibliotecas e infraestrutura são adapters ou plataforma, não Bounded Contexts.
6. Nomes e responsabilidades só mudam por ADR sucessor.
