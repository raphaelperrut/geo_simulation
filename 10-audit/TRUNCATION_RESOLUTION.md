# Resolução de truncamentos da fonte histórica — Revalidação Fase B

O arquivo `99-source/roadmap_final_saas_geo_edit_google_satellite_v1_7_objetivo.md` permanece preservado byte a byte e contém 23 reticências/truncamentos históricos. Nenhum deles é fonte normativa executável.

## Resultado da revalidação

- 12 fragmentos ligados diretamente ao escopo de issues foram completados normativamente nas respectivas issues e na matriz da Fase B;
- 11 fragmentos de história de usuário, contexto ou caso de uso permanecem como narrativa histórica não executável;
- 0 truncamentos normativos permanecem;
- o hash do roadmap preservado continua `878ae722f3ce66a617d58ac94bbc5aa86db0545faaee0b8867086b06a50fe1e2`.

## Escopos completados

| Issue | Fragmento histórico | Resolução normativa |
|---|---|---|
| `GEO-0001` | testes bás… | testes básicos de bootstrap configurados, descobertos pela suíte e executáveis por `make test`. |
| `GEO-0003` | ADR para bac… | ADR para backend/model serving de IA, atendido pela ADR-010 e pelos contratos ADR-028 a ADR-033. |
| `GEO-0005` | **Sprint 0.1:** cliente GIS é opcion… | **Sprint 0.1:** cliente GIS é opcional, desacoplado e consumidor somente da API pública versionada. |
| `GEO-0106` | versionamento sem sobrescrev… | versionamento cria nova versão imutável e não sobrescreve versão publicada; lineage e status permanecem auditáveis. |
| `GEO-0107` | contrato padronizado com `user_prompt`, `internal_prompt`, `negative_prompt`, `router_hints`, `postprocess_hints`, `quality_checks`, `audit… | contrato padronizado e reproduzível inclui prompts compilados, `routing_hints`, quality gates, `created_by`, `created_at`, `policy_snapshot_ids` e `content_hash`, conforme Prompt Bundle Specification v1. |
| `GEO-0208` | auditoria de publi… | auditoria registra publicação, aprovação, revogação, ator, timestamp e versão afetada. |
| `GEO-0506` | bloqueia CRS inválido, EPSG ausente quando exigido, mapa rotacionado, antimeridiano, latitude polar, ROI grande demais e ROI sem área válid… | bloqueia CRS inválido, EPSG ausente quando exigido, mapa rotacionado não suportado, antimeridiano ou latitude polar sem estratégia explícita, ROI acima do limite e ROI sem área válida. |
| `GEO-1006` | decisão regist… | decisão de roteamento, fallback e parâmetros efetivos é registrada no `ExecutionPlan` imutável e no audit trail. |
| `GEO-1607` | output r… | output reprovado é bloqueado ou encaminhado à revisão humana configurada; não é publicado automaticamente como aprovado. |
| `GEO-2305` | arquivos exportados incluem tags de IA, prompt/template, request_id, bbox, CRS, resolução, hash e indicador de cenário sintético quando apl… | arquivos exportados incluem tags de IA, prompt/template permitido, request_id, bbox, CRS, resolução, hash e indicador de cenário sintético quando aplicável, sem expor segredo ou conteúdo classificado. |
| `GEO-2409` | permite dup… | permite duplicar template como novo draft ou nova versão, preservando a versão publicada e seu lineage. |
| `GEO-2805` | templates sensíveis exigem rótulo sintético, revisão humana configurável, política de uso permitido/bloqueado, bloqueio de export sem metad… | templates sensíveis exigem rótulo sintético, revisão humana configurável, política de uso permitido/bloqueado e bloqueio de exportação sem metadados obrigatórios ou aprovação exigida. |

## Fragmentos narrativos

Os 11 fragmentos restantes aparecem somente em histórias de usuário, contexto ou caso de uso dos sprints 0.1, 0.2, 0.3, 1.1, 2.2 e 2.6. Eles não criam critérios, prioridade, dependência ou comportamento. O objetivo/escopo normativo completo da issue e as matrizes prevalecem.

## Regra de implementação

- usar sempre o objetivo normativo e o escopo funcional completo da issue;
- nunca completar o roadmap histórico por inferência;
- divergência entre fragmento histórico e texto normativo é resolvida a favor da baseline/issue revalidada;
- mudança futura exige controle de mudança e ADR quando aplicável.
