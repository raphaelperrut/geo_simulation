# Relatório completo — Fase C: Domain-Driven Design

> **Documento histórico:** substituído pela revalidação `PHASE_C_REVALIDATION_REPORT_V2.md`. As conclusões estratégicas permanecem válidas, mas os status `RESOLVED_DOCUMENTALLY` foram superados por correções materializadas no repositório.

- **Data:** 2026-07-15
- **Produto:** SaaS geoespacial de edição, simulação, segmentação e análise assistida por IA
- **Fonte revisada:** repositório aprovado e revalidado na Fase B
- **Escopo:** 35 sprints, 229 issues, critérios relacionados, 41 ADRs após esta fase e documentação arquitetural
- **Parecer:** `APROVADA DOCUMENTALMENTE, COM IMPLEMENTAÇÃO SUJEITA AO GATE A0`

## 1. Parecer executivo

A arquitetura de domínio passa a separar regras e dados por linguagem de negócio, em vez de por tecnologia. Foram definidos dez Bounded Contexts: Identity, Projects, Catalog, Raster, Editing, Segmentation, AI, Storage, Processing e Analysis. A organização histórica por UI/backend/IA/Geo/Storage/Jobs permanece apenas como visão de especialidade e implantação.

A Fase C não declara código implementado. Ela aprova o desenho e torna sua materialização obrigatória no A0.1–A0.4. Próxima revisão: Fase D; próxima etapa de implementação: A0.1.

## 2. Escopo e método

Foram inspecionados documentos de arquitetura, ADRs, contratos, roadmap, sprints e todas as issues. Cada issue recebeu contexto primário, colaboradores, classificação, aggregates/conceitos e regra de ownership. Foram verificadas sobreposição de dados, linguagem ambígua, pseudo-contextos técnicos, fluxos cross-context, integração externa e enforceability em CI.

## 3. Resultado por Bounded Context

| Contexto | Issues primárias | Papel |
|---|---:|---|
| Identity | 4 | generic |
| Projects | 6 | supporting |
| Catalog | 31 | supporting |
| Raster | 22 | core |
| Editing | 27 | core |
| Segmentation | 13 | core |
| AI | 25 | supporting |
| Storage | 8 | generic |
| Processing | 32 | supporting |
| Analysis | 10 | core |
| Fundação/plataforma transversal | 51 | adapters, CI, segurança, release e governança; sem dados de negócio |

## 4. Achados e resolução

| ID | Achado | Severidade | Resolução |
|---|---|---|---|
| C-01 | Layout horizontal de domínio/aplicação | BLOCKER | Substituído por layout context-first; ADR-041 altera ADR-011/012. |
| C-02 | Lista de 19 contextos incluía capabilities técnicas e etapas de processo | HIGH | Consolidada em dez Bounded Contexts canônicos. |
| C-03 | EditJob/EditOperation misturavam Editing e Processing | BLOCKER | EditOperation fica em Editing; WorkflowRun/Job em Processing; integração por snapshot/evento. |
| C-04 | Raster Asset e Artifact tinham ownership sobreposto | BLOCKER | RasterDataset/GridSpec ficam em Raster; bytes/hash/lineage/retention ficam em Storage. |
| C-05 | Source, provider policy, licença, templates e edit cases estavam fragmentados | HIGH | Consolidados em Catalog; capability/model routing permanece em AI. |
| C-06 | Publishing, Export e Quotas tratados como contextos autônomos | HIGH | Modelados como processos/aggregates de Processing; outputs registrados em Storage. |
| C-07 | Audit/Provenance e Operations/Diagnostics eram pseudo-contextos universais | HIGH | Transformados em eventos, projeções e capacidades de plataforma sem write ownership universal. |
| C-08 | Ausência de linguagem ubíqua e termos ambíguos | HIGH | Criado glossário normativo e termos banidos sem qualificador. |
| C-09 | Ausência de catálogo de aggregates e invariantes | HIGH | Criado catálogo tático por contexto. |
| C-10 | Eventos sem catálogo de producer/consumer/versionamento | HIGH | Criado catálogo de eventos e envelope obrigatório. |
| C-11 | Issues e sprints sem owner DDD verificável | BLOCKER | 229 issues e 35 sprints mapeados e anotados. |
| C-12 | ADRs sem enquadramento por contexto | MEDIUM | 41 ADRs mapeados; ADR-013 superseded; ADR-041 aceito. |
| C-13 | Integrações externas sem ACL explícita por contexto | HIGH | ACLs obrigatórias documentadas para IdP, fontes, geo, IA, fila e storage. |
| C-14 | Shared Kernel sem limite formal | HIGH | Kernel reduzido a IDs/envelope/primitives estáveis; regras de negócio proibidas. |
| C-15 | Sem gate automatizado de conformance DDD | BLOCKER | Criado `validate_phase_c.py` e matrizes normativas. |

## 5. Fronteiras aprovadas

- **Identity:** organizações, memberships, papéis e autorização contextual.
- **Projects:** projetos, cenas e referências de camadas/ativos.
- **Catalog:** fontes, provider policy, licença, edit cases e templates.
- **Raster:** GridSpec, raster datasets/versions, patches, COG, tiling e composição.
- **Editing:** sessão, AOI, máscara, guidance, operações, revisões, aceite e undo/redo.
- **Segmentation:** seleção inteligente, classificação e vetorização derivada.
- **AI:** model manifests, capabilities, prompts, routing e invocações normalizadas.
- **Storage:** artifacts, object refs, hashes, lineage, retenção e publicação física.
- **Processing:** workflows, plans, jobs, attempts, quotas, quality gates, export e publicação.
- **Analysis:** índices, estatísticas, medidas, comparação e relatórios.

## 6. Decisões críticas de ownership

1. `EditOperation` não é `Processing Operation`.
2. `EditSession` não é `WorkflowRun`.
3. `RasterDataset` não é `Artifact`.
4. `DataSource` não é `RasterDataset`.
5. `ModelInvocation` não é `Job`.
6. Exportar/publicar não cria novo Bounded Context.
7. Audit trail não pode escrever ou corrigir aggregates de outros contextos.

## 7. Context Map e integração

Integrações síncronas usam APIs/ports publicados; assíncronas usam eventos versionados e transactional outbox. Processing hospeda process managers para fluxos cross-context. Cada integração externa possui Anti-Corruption Layer no contexto responsável. Transações e foreign keys físicas não atravessam schemas de contextos sem ADR específico.

## 8. Impacto em sprints e issues

- 229/229 issues mapeadas e anotadas;
- 35/35 sprints classificados por contexto e issues cross-context;
- 41/41 ADRs enquadrados;
- issues históricas continuam com o mesmo requisito funcional; a Fase C altera ownership e forma de integração, não inventa feature;
- GEO-0104 e GEO-0206 receberam split semântico explícito para eliminar aggregate compartilhado.

## 9. Impacto no monorepo

O layout `packages/domain` e `packages/application` foi substituído por `contexts/<context>/{domain,application,adapters,contracts-public,tests}`. Apps, workers e infraestrutura são composition roots/adapters. O Shared Kernel é mínimo.

## 10. Gates de implementação

- proibir imports de domain/application entre contextos;
- proibir cross-schema writes e migrations sem owner;
- validar owner único de aggregate/evento;
- exigir contrato/evento versionado para integração;
- exigir ACL para fornecedores/runtimes externos;
- executar `10-audit/validate_phase_c.py` no doctor/CI.

## 11. Pendências

Não há pendência documental bloqueante da Fase C. Permanecem pendências de implementação: materializar módulos, schemas, contracts e testes no A0; nenhuma delas autoriza afirmar que o produto está implementado.

## 12. Riscos residuais

- excesso de eventos síncronos/assíncronos pode elevar complexidade operacional;
- read models podem virar fonte de verdade informal se não houver disciplina;
- Catalog concentra dois catálogos correlatos (fontes e casos/templates) e deve ser reavaliado se linguagens/cadências divergirem materialmente;
- Processing pode se tornar “god context” se passar a conter regras de Editing/Raster/AI; gates impedem isso;
- Shared Kernel pode crescer por conveniência; qualquer ampliação exige review.

## 13. Trade-offs

- mais contratos, adapters e consistência eventual em troca de menor acoplamento;
- maior disciplina de migrations e ownership em troca de evolução paralela segura;
- process managers explícitos em troca de não usar transações distribuídas;
- contexto Catalog consolidado agora, com opção futura de split por ADR quando houver evidência.

## 14. Evidências produzidas

- `03-architecture/ddd/` — desenho estratégico/tático;
- ADR-041 e ADR-013 superseded;
- matrizes `PHASE_C_*`, incluindo ownership dos contratos;
- anotações em 229 issues e 35 sprints;
- `05-contracts/CONTEXT_OWNERSHIP.md` e `PHASE_C_CONTRACT_CONTEXT_MATRIX.csv`;
- validator automatizado e checksums regenerados.

## 15. Conclusão

**Fase C — Domain-Driven Design: APROVADA.** O repositório agora possui fronteiras canônicas, linguagem ubíqua, aggregates, eventos, ownership e regras de integração suficientes para orientar implementação sem misturar UI, IA, backend, Geo, storage e jobs como se fossem o domínio.