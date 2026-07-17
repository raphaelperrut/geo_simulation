# Princípios arquiteturais aprovados

1. API-first e clientes independentes.
2. Direção de dependência `presentation/adapters → application → domain`.
3. Ports and adapters para persistência, storage, filas, fontes remotas e IA.
4. Bounded contexts com ownership único de dados e contratos.
5. Multi-tenancy desde a primeira migration.
6. Base raster imutável; overlays e artefatos derivados versionados e reversíveis.
7. Referência geoespacial explícita e validada em toda borda.
8. Execução por `WorkflowRun/Operation/Job/TaskAttempt`, idempotente e cancelável.
9. Unit of Work + Transactional Outbox para mudanças e eventos.
10. Modelos de IA acessados por adapters, capabilities, routing e manifests fixos.
11. Contratos públicos versionados, testados e compatíveis.
12. Falhas explícitas; fallback e degradação nunca silenciosos.
13. Observabilidade, proveniência, segurança e rollback são requisitos estruturais.
14. Arquivos gigantes, funções redundantes, dependências circulares e módulos genéricos sem owner são bloqueadores de revisão.

15. Context-first: cada Bounded Context possui domínio, aplicação, contratos e migrations próprios; tecnologia não define contexto.
16. Process managers coordenam sem assumir invariantes nem write ownership de outros contextos.

17. Decisões implícitas em baseline, contrato ou issue devem ser promovidas a ADR quando houver escolha material, ownership, compatibilidade, segurança, consistência ou custo de reversão.
18. IDs de ADR são permanentes; alteração semântica usa sucessor.
19. API, eventos, artifacts e bundles carregam versões explícitas e permanecem reproduzíveis.
20. O cliente web consome apenas contratos públicos gerados; regras de negócio e autorização não existem exclusivamente na UI.
21. Toolchain, runtimes e lockfiles são fixos, reproduzíveis e verificados em CI.
22. Geometria vetorial possui CRS, precisão, topologia e política de reparo explícitos e auditáveis.
23. Toda publicação/exportação materializa entrega imutável com manifest, hashes, lineage, políticas, qualidade e degradações.
