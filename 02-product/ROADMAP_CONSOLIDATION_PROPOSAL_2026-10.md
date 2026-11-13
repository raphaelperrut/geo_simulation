# Proposta de consolidação do roadmap — revisão para aprovação

> Atualização 2026-11-13: o Project v2 remoto já reflete a consolidação; estado observado e decisões do Owner em [PROJECT_V2_CUTOVER_STATE_RECORD_2026-11-13.md](../10-audit/PROJECT_V2_CUTOVER_STATE_RECORD_2026-11-13.md). Este documento permanece como registro histórico da proposta.

> Status: PROPOSTA / NÃO NORMATIVO. Este documento não altera os 35 sprints, os marcos históricos, as issues, o GitHub Project nem a autoridade das matrizes Phase B/F.

## Motivação e baseline
O índice atual define 35 sprints (A0.1–A0.4 e 31 de produto), 230 IDs canônicos (56 FOUND e 174 GEO, incluída GEO-1003), e 245 ocorrências de IDs. Há 35 issues de épico semântico usadas como tracking por sprint. É necessário distinguir sprint temporal, épico de resultado, issue implementável e ocorrência parcial.

## Macro-sprints candidatos

| Novo | Legados | Incremento demonstrável |
|---|---|---|
| 001 | A0.1–A0.4; 0.1–0.3 | Fundação, ambientes e conformidade; A0 é histórico, sem reabrir |
| 002 | 1.1–1.2 | Domínio, identidades, persistência e API |
| 003 | 1.3–1.4 | Mapas, fontes e governança de acesso |
| 004 | 1.5–1.7 | GeoRaster, tiles, canvas e seleção AOI |
| 005 | 1.8–1.9 | Jobs e primeira edição planejada Kimi/Qwen |
| 006 | 1.10–1.12 | Composição, histórico, exportação e beta |
| 007 | 2.1–2.6 | Edição guiada, templates, segmentação e backends |
| 008 | 2.7 | Classificação e vetorização |
| 009 | 2.8–2.9 | Comparação, export avançado e experiência SaaS |
| 010 | 2.10–2.11 | Qualidade, observabilidade, performance e E2E |
| 011 | 3.1–3.3 | Experimentos IA e análises geoespaciais |
| 012 | 3.4–3.5 | Escala, recuperação e operação de produção |

## Épicos funcionais candidatos (30)

| Sprint | Resultados funcionais (cada entrada é épico candidato) |
|---|---|
| 001 | Fundação modular e governança; Tenancy, transações e artefatos; Contratos geoespaciais e IA; Qualidade, segurança e A0_EXIT; Ambiente de desenvolvimento e prontidão |
| 002 | Domínio/identidades/projetos; API/persistência transacional |
| 003 | Visualização de mapas e camadas; Governança de fontes e auditoria |
| 004 | GeoRaster e serviços de tiles; Canvas, AOI e máscaras manuais |
| 005 | Execução assíncrona; Planejamento semântico, roteamento e Qwen |
| 006 | Composição e histórico; Exportação e testes MVP; Beta sem mocks críticos |
| 007 | Guidance e templates; Segmentação inteligente; Edição guiada multi-backend |
| 008 | Classificação assistida; Extração vetorial |
| 009 | Comparação, relatórios e proveniência; UX SaaS/quotas |
| 010 | Telemetria, testes e governança; Performance e E2E |
| 011 | Modelos experimentais e benchmarks; Índices/estatísticas; Operações espaciais |
| 012 | Tiling/mosaicagem em escala; Operação de produção e resiliência |

> A decomposição ainda exige associação por issue, inclusive em sprints com múltiplos épicos. Não criar 30 issues novas automaticamente.

## Migração segura
1. Preservar todos os IDs GEO/FOUND, identificadores de ocorrência, autoridade de fechamento, estado dos itens e evidências históricas.
2. Manter a rastreabilidade de GEO-0801@1.9 (habilitação por evidência) versus GEO-0801@2.3 (encerramento da issue); a consolidação não converte OCCURRENCE_EVIDENCE em ISSUE_CLOSURE.
3. Preservar as participações inter-macro-sprint: GEO-0201, GEO-0202, GEO-2705, GEO-0801, GEO-2304, GEO-2406, GEO-2902, GEO-2903, GEO-2905, GEO-2906, GEO-2907.
4. Conciliar campos e milestones reais do GitHub Project, sincronizadores, matrizes e importadores antes do cutover.
5. Reprojetar o DAG de dependências no nível das ocorrências e verificar que gates internos continuam executáveis; ordenação dentro de um mesmo macro-sprint continua obrigatória.
6. Guardar a fonte histórica em 99-source/, aliases antigos→novos e snapshots pré-migração; nunca excluir épicos de tracking ou milestones até aprovação do plano de rollback.
7. Executar somente validação sentinela atingida por arquivos alterados; nenhum A–G completo sem mudança de seus validadores.

## Gates de aprovação
- Matriz individual dos 230 IDs e 245 ocorrências, com associação a épico funcional, estado remoto, GitHub issue URL, milestone, fechamento e todos os gates.
- Verificador sem órfãos, duplicações indevidas, mudanças de ownership ou novos ciclos.
- Evidências de compatibilidade com scripts de sincronização e contratos.
- Aprovação expressa do Owner para migração dos metadados do GitHub Projects e milestones.

Este PR apresenta a proposta documental para revisão; não autoriza migração remota.

## Simulador offline integrado

O planejador e simulador sem rede estão versionados em `tools/roadmap_cutover/build_and_simulate.py`, com testes em `tools/roadmap_cutover/test_simulator.py`. Dados reais de Project e snapshots não são versionados; parâmetros locais opcionais `GEO_PROJECT_INVENTORY` e `GEO_SEMANTIC_MAPPING` habilitam teste de integração. Sem API GitHub, tokens ou caminho de escrita.

O mapeamento candidato de 230 IDs em `10-audit/ROADMAP_CONSOLIDATION_ISSUE_MAPPING_PROPOSAL_2026-10.csv` contém 30 épicos identificáveis e permanece sujeito a revisão por AC.
