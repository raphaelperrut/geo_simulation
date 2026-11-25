# Fase F — Revisão Sprint por Sprint — Revalidação V2

- **Produto:** GeoSaaS de edição, simulação e análise geoespacial assistida por IA
- **Data:** 2026-07-15
- **Escopo corrente:** 35 sprints; 230 issues únicas; 245 ocorrências de issue
- **Parecer:** APROVADA DOCUMENTALMENTE APÓS CORREÇÕES
- **Implementação funcional:** NÃO INICIADA; bloqueada até Gate A0 PASS e autorização do Owner

## 1. Parecer executivo

A versão anterior passava em validação estrutural, porém ainda continha lacunas semânticas incompatíveis com uma revisão realmente sprint por sprint. A revalidação não aceitou presença de campos como prova de correção. Ela separou ocorrência de issue, ownership, modo de impacto técnico, arquivo planejado, critério canônico, teste, evidência e autoridade de encerramento.

A cadeia normativa agora é:

`Sprint → Ocorrência da Issue → Dependências normativas/derivadas → Plano de arquivos → API → Banco → Frontend → Geo → IA → Plano de testes → Artefatos/evidências → Critérios canônicos → Review → Autoridade de encerramento`.

## 2. Cobertura corrigida

| Item | Resultado |
|---|---:|
| Sprints revisados | 35/35 |
| Issues únicas revisadas | 230/230 |
| Ocorrências sprint×issue | 245/245 |
| Issues multi-sprint | 13 |
| Dossiês de sprint | 35 |
| Planos canônicos de arquivos | 230 |
| Arquivos físicos de file plan | 231 |
| Planos suplementares | 1 |
| Planos de testes | 230 |
| Linhas de plano de arquivo | 2029 |
| Itens `DELIVERY` específicos | 955 |
| Ocorrências sem `DELIVERY` | 0 |
| Critérios canônicos totais | 1611 |
| Critérios de issue | 1432 |
| Requisitos funcionais atômicos | 222 |
| Requisitos não funcionais atômicos | 4 |
| Gates agregados de issue | 1206 |
| Gates de sprint | 179 |
| Dependências normativas Fase B | 81 |
| Normativas ISSUE_CLOSURE / OCCURRENCE_EVIDENCE | 80 / 1 |
| Normativas native-projectable | 80 |
| Pares B/F totais | 385 |
| Bindings closure / occurrence-evidence | 385 / 6 |
| Bindings CONTRACT_GATE_NO_FULL_CLOSURE / CONTRACT_AND_EVIDENCE_GATE / CONTRACT_AND_INTEGRATION_GATE (FOUND-0057) | 6 / 2 / 10 |
| Dependências de execução derivadas Fase F | 304 |
| Issues com classificação binária amendada | 107 |
| Células de superfície amendadas | 162 |

## 3. Correções materiais

1. **Ocorrência, não apenas issue:** as 13 issues multi-sprint foram desagregadas em papéis como scaffold, validação, baseline MVP/RC, extensão compatível e escala.
2. **Autoridade única de encerramento:** cada issue possui exatamente uma ocorrência com `closure_authority=YES`.
3. **Superfícies semânticas:** `DIRECT`, `CONTRACT`, `TEST_ONLY`, `CONSUMER` e `N/A` substituem a classificação binária ambígua.
4. **Arquivos verificáveis:** cada ocorrência possui operação, caminho concreto planejado, owner e estado `EXISTS` ou `PLANNED_NOT_CREATED`.
5. **Critérios canônicos:** a Fase F usa os 1611 registros aprovados na matriz da Fase B; 13 registros pertencem à emenda GEO-1003/ADR-081 e 10 à emenda GEO-2304/ADR-082.
6. **Teste por critério:** cada `criterion_id` aponta para oráculo canônico, tipo de teste e evidência planejada, sem declarar execução.
7. **Dependências em camadas:** as 81 arestas diretas da Fase B permanecem separadas das dependências técnicas derivadas da Fase F.
8. **Review especializado:** reviewers são derivados do modo de impacto e incluem API, dados, frontend/acessibilidade, Geo, IA, segurança/legal e SRE quando aplicável.
9. **Entrega transversal obrigatória:** issue fora das cinco superfícies deve apontar para artefato concreto de plataforma, governança, CI, observabilidade, segurança, deploy ou suporte.
10. **Regressão atestada:** validators A–E são executados separadamente e seus scripts/resultados são protegidos por SHA-256 na atestação da Fase F.

## 4. Exemplos de problemas corrigidos

- `GEO-0201 — Configurar FastAPI`: API `DIRECT`; banco deixou de ser falsamente obrigatório.
- `GEO-0203 — Implementar repositórios`: banco `DIRECT`; frontend removido.
- `GEO-0304 — WMS/WMTS/XYZ customizado`: API, frontend e Geo `DIRECT`; banco `CONSUMER`.
- `GEO-0901 — Redis + worker`: API `DIRECT`; Redis/fila permanece fora do banco relacional.
- `GEO-0904 — Progresso em tempo real`: API e frontend `DIRECT`.
- `GEO-1801 — Modelo semântico inicial`: Geo e IA `DIRECT`.
- `GEO-2502/GEO-2503`: API, banco e frontend corretamente tratados para organizações, permissões e quotas.
- `GEO-2602 — Métricas`: IA passou a `CONSUMER`, não implementação de modelo.
- `GEO-2603 — Tracing`: banco deixou de ser classificado como migration/persistência obrigatória.
- `GEO-3304 — Plano de suporte`: banco não é mais falsamente `REQUIRED`.
- `GEO-3305 — Cliente GIS`: API `CONTRACT`, Geo `TEST_ONLY`; banco e frontend web `N/A`.

## 5. Findings

| ID | Severidade | Finding | Status |
|---|---|---|---|
| F2-01 | BLOCKER | Validator V1 conferia presença de tokens e contagens, mas não validava correção semântica das superfícies. | RESOLVED |
| F2-02 | BLOCKER | 12 issues multi-sprint estavam agregadas em 229 linhas, embora existam 243 ocorrências com responsabilidades distintas. | RESOLVED |
| F2-03 | HIGH | 4204 checkboxes foram reportados como critérios, misturando critérios, DoD, verificações e artefatos. | RESOLVED |
| F2-04 | HIGH | 229/229 issues tinham apenas diretórios genéricos no campo Arquivos, sem operação, owner ou existência. | RESOLVED |
| F2-05 | HIGH | Testes eram listas genéricas por superfície e não estavam vinculados a criterion_id/oráculo/evidência. | RESOLVED |
| F2-06 | HIGH | Dependências de execução óbvias dentro e entre sprints não estavam separadas das 76 dependências normativas da Fase B. | RESOLVED |
| F2-07 | HIGH | Classificações binárias REQUIRED/N/A confundiam ownership direto, contrato, teste e consumo. | RESOLVED |
| F2-08 | HIGH | Issues documentais/operacionais apareciam com banco/frontend/Geo/IA obrigatórios por heurística de diretório. | RESOLVED |
| F2-09 | HIGH | Issues subdimensionadas não marcavam superfícies indispensáveis, como progresso em tempo real, modelo semântico e multi-tenancy. | RESOLVED |
| F2-10 | MEDIUM | Planos documentais podiam soar como arquivos/testes já existentes. | RESOLVED |
| F2-11 | HIGH | O encerramento de issue multi-sprint não possuía autoridade única. | RESOLVED |
| F2-12 | MEDIUM | Não havia rastreabilidade direta Sprint→ocorrência→arquivo→teste→critério→review. | RESOLVED |
| F2-13 | BLOCKER | 40 issues transversais/operacionais possuíam plano sem entrega específica: apenas documentos administrativos da própria Fase F e evidência futura. | RESOLVED |
| F2-14 | HIGH | O validator aceitava qualquer plano com quatro linhas administrativas, permitindo falsos positivos de completude no campo Arquivos. | RESOLVED |
| F2-15 | HIGH | Manifesto e audit-summary mantinham contagem de arquivos antiga e phase_f_validation=PENDING_RUN mesmo após a validação. | RESOLVED |
| F2-16 | MEDIUM | A regressão A–E executada recursivamente dentro do validator F podia não finalizar de forma determinística em alguns ambientes com subprocessos aninhados. | RESOLVED |


## 6. Gate de execução

A aprovação continua estritamente documental. Nenhum plano de arquivo, comando,
teste ou evidência futura é apresentado como implementação existente. O status
das 230 issues e 245 ocorrências permanece `NOT_STARTED`. A execução deve seguir
a ocorrência correta, especialmente nas 13 issues multi-sprint. As linhas de
finding acima preservam as contagens históricas da revalidação original.

## 7. Evidências normativas

- `PHASE_F_SPRINT_REVIEW_MATRIX.csv`;
- `PHASE_F_ISSUE_REVIEW_MATRIX.csv`;
- `PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv`;
- `PHASE_F_TECHNICAL_SURFACE_MATRIX.csv`;
- `PHASE_F_FILE_PLAN_MATRIX.csv`;
- `PHASE_F_CRITERIA_TEST_MATRIX.csv`;
- `PHASE_F_DEPENDENCY_MATRIX.csv`;
- `PHASE_F_REVALIDATION_FINDINGS.csv`;
- `08-delivery/file-plans/*.md`;
- `08-delivery/test-plans/*.md`;
- `phase-f-reviews/*.md`;
- `validate_phase_f.py`;
- `PHASE_F_LEGACY_VALIDATION_ATTESTATION.json`;
- `phase-f-validation.json`.

## Emenda occurrence-aware

GEO-3205 é movida de 2.11 para 3.2 após GEO-2002. GEO-1003 usa evidence de GEO-0801@1.9 sem closure @2.3. Quatro pares derivados indevidos são removidos e GEO-2805 é ligado à evidence do export gate GEO-2304@1.11; os demais bindings são aplicados somente às occurrences consumidoras declaradas. O checker compartilhado verifica validade, closure, native-projectability e ciclos compostos. Satisfação documental não é evidence runtime nem Ready. A atualização de atestação desta emenda se limita à execução B; A/C/D/E históricos são preservados.

## Correção beta e benchmark — 2026-09-04

GEO-2702@1.11 fornece o runner real mínimo para executar backends comparáveis, persistir outputs e registrar métricas para o relatório no harness de GEO-1403@2.6. Os adapters e o fluxo Replace não fornecem esse runner; não há cobertura transitiva equivalente.

Nenhuma capability incluída no escopo funcional declarado do beta pode ser falsamente satisfeita por mock, fake ou fixture em substituição à implementação real. Capabilities futuras fora desse escopo não bloqueiam o beta, não recebem implementação falsa nem PASS e permanecem explicitamente futuras.

F-02 = RESOLVED_BY_OWNER_PRODUCT_SCOPE: C2 em GEO-3002 e GEO-3102, occurrences 1.12 preservadas, sem enabling slice ou dependency adicional. Ownership futuro preservado: GEO-0805@2.3 (máscara georreferenciada/GeoJSON), GEO-1901/GEO-1903@2.7 (pipeline de vetorização), GEO-2202@2.8 (Analysis concreta), GEO-2203@2.8 (relatório), GEO-2002/GEO-2004@3.2 e GEO-2101/GEO-2102/GEO-2103@3.3 (evoluções de Analysis). Sem antecipação, enabling slice ou nova dependência beta.

31 paths MODIFY; CREATE=0; DELETE=0. Linhas: 2029, PHASE_F_ADMIN=797, DELIVERY=955, EVIDENCE=277. Os 22 itens administrativos são autorizados no file plan canônico GEO-3002.

A classificação semântica anterior de 176 clean, F-01=1 e F-02=2 é preservada conforme baseline auditada do Owner. O delta fecha os três casos; remaining ambiguity=0; FULL_REAUDIT_REQUIRED=NO; DELTA_ONLY_REVIEW_SUFFICIENT=YES. A recomputação global dos grafos é estrutural, sem nova auditoria semântica das 230 issues.

### Resultado factual da correção

Validado em 2026-09-04T07:33:15+00:00: 30 testes focados PASS; Phase B/F PASS; occurrence checker e cinco grafos PASS; identidade 231/230/1 PASS; Final Readiness --update e --check PASS; diff check PASS. Normativas=81 (80 ISSUE_CLOSURE, 1 OCCURRENCE_EVIDENCE), native-projectable=80, derived=304, pares=385, bindings=409 (403/6). Todos os ciclos e producer-later=0; source_projection_drift=0.

F-01 RESOLVED_IN_REPOSITORY; F-02 RESOLVED_BY_OWNER_PRODUCT_SCOPE / IMPLEMENTED_DOCUMENTALLY para ambas as issues. BLOCKER/HIGH/MEDIUM/LOW abertos=0. Os comandos, limitações, preflight e hashes portáteis do cutoff estão registrados no Decision Log, seção de 2026-09-04. A evidência é documental; não declara PASS de capability futura nem implementação funcional.
