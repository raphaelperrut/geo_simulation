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
| Linhas de plano de arquivo | 2007 |
| Itens `DELIVERY` específicos | 955 |
| Ocorrências sem `DELIVERY` | 0 |
| Critérios canônicos totais | 1611 |
| Critérios de issue | 1432 |
| Requisitos funcionais atômicos | 222 |
| Requisitos não funcionais atômicos | 4 |
| Gates agregados de issue | 1206 |
| Gates de sprint | 179 |
| Dependências normativas Fase B | 80 |
| Normativas ISSUE_CLOSURE / OCCURRENCE_EVIDENCE | 79 / 1 |
| Normativas native-projectable | 79 |
| Pares B/F totais | 384 |
| Bindings closure / occurrence-evidence | 402 / 6 |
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
7. **Dependências em camadas:** as 80 arestas diretas da Fase B permanecem separadas das dependências técnicas derivadas da Fase F.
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
