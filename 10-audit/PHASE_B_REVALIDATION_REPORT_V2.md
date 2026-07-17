# Requirements Review Report — Fase B — Revalidação v2

**Produto:** SaaS de Simulação, Edição e Análise Geoespacial Assistida por IA  
**Fonte primária preservada:** Roadmap Operacional v1.7  
**Data da revalidação:** 2026-07-15  
**Status:** `COMPLETE / REVALIDATED`  
**Parecer:** `APROVADA — TODOS OS ACHADOS DOCUMENTAIS RESOLVIDOS`  
**Gate seguinte:** `A0.1`  
**Implementação funcional:** `BLOQUEADA ATÉ A0.1–A0.4 PASS E AUTORIZAÇÃO DO OWNER`

## 1. Parecer executivo

A Fase B foi reaberta e integralmente revalidada. A revisão anterior havia resolvido 12 achados, mas ainda mantinha lacunas de rastreabilidade e consistência que impediam afirmar, com rigor, que cada sprint, issue, requisito funcional, critério de aceite e ADR havia sido conferido individualmente.

A revalidação identificou **7 pendências adicionais** e corrigiu todas elas. O resultado consolidado é:

- **19/19 achados resolvidos documentalmente**;
- **0 conflitos abertos**;
- **0 redundâncias sem delimitação de ownership**;
- **0 requisitos normativos truncados**;
- **0 requisitos logicamente impossíveis**;
- **6 requisitos condicionais**, todos protegidos por gates de licença, hardware, manifesto e benchmark;
- **0 ciclos no DAG de sprints**;
- **0 ciclos no grafo explícito de issues**;
- **0 inconsistências entre arquivos de sprint, arquivos de issue e matrizes**;
- **0 erros no validator ampliado da Fase B**.

A aprovação é documental. Ela aprova a definição, consistência, rastreabilidade e executabilidade dos requisitos; não declara código, modelos, fontes, desempenho ou operação como implementados.

## 2. Universo auditado

| Elemento | Quantidade | Resultado |
|---|---:|---|
| Sprints | 35 | revisados e consistentes |
| Issues únicas | 229 | revisadas e mapeadas |
| Ocorrências de issues em sprints | 243 | simetria validada |
| Issues `FOUND-*` | 56 | dependências explícitas auditadas |
| Issues `GEO-*` | 173 | escopo e gates auditados |
| ADRs aceitas | 40 | todas mapeadas a issues |
| Requisitos funcionais atômicos | 208 | todos com oráculo |
| Gates de aceite de issue | 1.201 | todos tratados como gates agregados |
| Gates de aceite de sprint | 179 | todos tratados como gates agregados |
| Linhas da matriz de aceite | 1.588 | 100% revisadas |
| Linhas da matriz de dependência de issues | 229 | 100% revisadas |
| Arestas explícitas entre issues | 76 | 0 ciclos |
| Arestas do DAG de sprints | 64 | 0 ciclos |

## 3. Método aplicado

A revisão percorreu a cadeia normativa completa:

`Sprint → Issue → requisito funcional/critério de aceite → ADR aplicável → dependências → evidência/oráculo`.

Para cada item foram verificados:

1. conflito com baseline, contrato, sprint, issue ou ADR;
2. redundância ou sobreposição de ownership;
3. requisito ausente, incompleto ou truncado;
4. impossibilidade lógica ou dependência externa não condicionada;
5. dependência inexistente, futura ou circular;
6. critério sem oráculo verificável;
7. divergência entre arquivo e matriz;
8. referência inexistente ou link quebrado.

## 4. Achados consolidados e resoluções

### 4.1 Achados da revisão anterior, mantidos resolvidos

| ID | Achado | Resolução vigente |
|---|---|---|
| RR-B01 | Estados de job divergentes | estados canônicos de Job/TaskAttempt; fase, lease e disposição separados |
| RR-B02 | Google Satellite interpretável como editável | baseline `VIEW_ONLY`; attestation nunca eleva `DENY` |
| RR-B03 | Taxonomia de papéis divergente | papéis canônicos de plataforma, organização e projeto |
| RR-B04 | Issues repetidas em vários sprints | ownership separado entre implementação, extensão e validação |
| RR-B05 | GEO-3103 e GEO-3105 duplicavam anti-mock | Beta implementa; gate operacional revalida e endurece |
| RR-B06 | RPO/RTO ausentes | piloto 24 h/8 h; produção 1 h/4 h; restore trimestral |
| RR-B07 | Quotas, ROI, patch, timeout, retenção e SLO ausentes | baseline quantitativa aprovada |
| RR-B08 | Critérios vagos sem oráculo comum | padrão de aceite e NFR quantitativa |
| RR-B09 | RC podia exigir backend experimental | RC exige apenas capability aprovada; experimental isolado |
| RR-B10 | Riscos sem owner/residual | owners e risco residual definidos |
| RR-B11 | Dependências de sprints implícitas | DAG normativo criado |
| RR-B12 | ADRs sem mapeamento completo | matriz issue–ADR criada |

### 4.2 Pendências adicionais encontradas nesta revalidação

| ID | Problema encontrado | Correção aplicada | Estado |
|---|---|---|---|
| RR-B13 | 12 issues ainda possuíam escopo funcional truncado, apesar do parecer anterior indicar ausência de truncamentos normativos | objetivos normativos e critérios completos adicionados às 12 issues; fonte histórica preservada | `RESOLVED` |
| RR-B14 | não existia matriz critério por critério; checklists agregados eram tratados como se fossem atômicos | criada matriz com 1.588 linhas, distinção entre requisito atômico, gate de issue e gate de sprint, com oráculo e ADR | `RESOLVED` |
| RR-B15 | o validator verificava somente ciclos entre sprints, não o grafo explícito das issues | criada matriz de dependências das 229 issues e validação de 76 arestas explícitas | `RESOLVED` |
| RR-B16 | prioridade `MUST-PROD` era usada por 5 issues, mas não existia na taxonomia normativa | `MUST-PROD` incorporada à baseline e reservada ao Sprint 3.5 | `RESOLVED` |
| RR-B17 | o plano mestre exigia A0 integralmente sequencial, enquanto o DAG permitia A0.2 e A0.3 em paralelo; documentos ainda diziam que a próxima fase era B | plano e status sincronizados: A0.1 primeiro, A0.2/A0.3 paralelos sob controle, A0.4 após ambos | `RESOLVED` |
| RR-B18 | três ocorrências estavam incorretamente atribuídas na matriz: GEO-1604, GEO-3103 e GEO-3105; isso inflava os Sprints 1.12, 2.9 e 2.10 | sprints das issues e contagens corrigidos; simetria arquivo↔matriz validada automaticamente | `RESOLVED` |
| RR-B19 | sobreposições entre issues fundacionais `FOUND-*` e issues de produto `GEO-*` não tinham regra transversal de ownership | A0 passou a ser explicitamente definição/conformance; GEO é implementação/integração posterior | `RESOLVED` |

## 5. Truncamentos históricos

O roadmap preservado contém **23 reticências** já existentes na fonte:

- 12 estavam ligadas diretamente a escopo de issue e eram materialmente relevantes;
- 11 aparecem somente em história de usuário, contexto ou caso de uso.

As 12 issues corrigidas foram:

`GEO-0001`, `GEO-0003`, `GEO-0005`, `GEO-0106`, `GEO-0107`, `GEO-0208`, `GEO-0506`, `GEO-1006`, `GEO-1607`, `GEO-2305`, `GEO-2409` e `GEO-2805`.

Cada uma recebeu objetivo normativo completo, requisito funcional verificável e resolução explícita. O roadmap original não foi alterado e conserva o SHA-256:

`878ae722f3ce66a617d58ac94bbc5aa86db0545faaee0b8867086b06a50fe1e2`

Resultado: **0 truncamentos normativos abertos**.

## 6. Revisão critério por critério

A nova matriz `PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv` contém:

- 208 `FUNCTIONAL_REQUIREMENT`, atômicos e com oráculo específico;
- 1.201 `ISSUE_GATE`, classificados como gates agregados;
- 179 `SPRINT_GATE`, aplicados após integração.

“Código passa”, “Issues atendidas”, “Docs atualizados” e expressões semelhantes não são mais interpretadas como requisitos atômicos. São gates que dependem de evidências específicas: testes, contracts, fixtures, benchmark, inspeção de Artifact/hash/lineage, revisão humana, rollback ou restore.

Nenhum critério permanece sem:

- texto identificável;
- owner/nível;
- oráculo;
- rastreabilidade;
- ADRs aplicáveis;
- estado da revisão.

## 7. Conflitos

Foram mantidos como resolvidos 10 conflitos em issues e 3 em ADRs. Os principais domínios de conflito foram:

- estados de workflow;
- política de fonte e attestation;
- papéis e menor privilégio;
- backends condicionais;
- RPO/RTO.

A matriz final possui:

- 219 issues com `conflict=NONE`;
- 10 issues com `conflict=RESOLVED`;
- 37 ADRs `COMPATIBLE`;
- 3 ADRs `COMPATIBLE_WITH_AMENDMENT`.

Não há conflito aberto.

## 8. Redundâncias e ownership

Foram registradas 18 issues com redundância/sobreposição resolvida. A regra final é:

- repetição da mesma issue entre sprints não cria segundo owner;
- sprint posterior valida, estende ou endurece o que foi implementado antes;
- issue `FOUND-*` define contrato, policy, boundary ou gate;
- issue `GEO-*` implementa e integra a capacidade após A0.

Casos corrigidos nesta revalidação:

- `GEO-1604` pertence somente ao Sprint 1.10; sua relação com `GEO-2404` é conceitual, não nova ocorrência;
- `GEO-3103` pertence somente ao Sprint 1.12;
- `GEO-3105` pertence somente ao Sprint 2.10.

Não há duplicidade de implementação autorizada.

## 9. Requisitos faltantes

A matriz final registra:

- 214 issues sem requisito faltante;
- 12 issues corrigidas por clarificação normativa de truncamento;
- 3 issues corrigidas por baseline quantitativa.

Também foram incorporados ou normalizados:

- prioridade `MUST-PROD`;
- matriz de critérios e oráculos;
- matriz de dependências por issue;
- regra transversal A0 × produto;
- sequência operacional A0 coerente.

Não há requisito faltante aberto.

## 10. Requisitos impossíveis ou condicionais

Nenhum requisito é logicamente impossível.

Seis issues permanecem `CONDITIONAL_GATE`. Elas dependem de fatores externos ou experimentais, tais como checkpoint, licença, VRAM, compatibilidade CUDA/PyTorch e benchmark. A regra é:

- capability não aprovada não pode ser anunciada como disponível;
- indisponibilidade retorna erro/fallback explícito;
- backend experimental não bloqueia o núcleo ou RC, salvo alteração normativa futura;
- mock ou stub não pode ser apresentado como integração real.

Google Satellite permanece possível somente como referência visual na baseline; captura, persistência, inferência, derivação e exportação de pixels-fonte continuam negadas.

## 11. Dependências e ciclos

### DAG de sprints

- 35 nós;
- 64 arestas;
- 0 referências desconhecidas;
- 0 ciclos.

Sequência A0 aprovada:

`A0.1 → {A0.2, A0.3} → A0.4 → Sprint 0.1`.

A0.2 e A0.3 só podem executar em paralelo quando contratos, migrations e ownership não se sobrepuserem.

### Grafo de issues

- 229 nós;
- 76 arestas explícitas;
- 0 referências desconhecidas;
- 0 ciclos.

Issues `GEO-*` sem dependência explícita individual herdam os gates do sprint. Isso é registrado na matriz de dependências e não é interpretado como ausência de governança.

## 12. Revisão das ADRs

Todas as 40 ADRs estão `Accepted` e mapeadas a pelo menos 3 issues.

- 37: `COMPATIBLE`;
- ADR-009, ADR-019 e ADR-039: `COMPATIBLE_WITH_AMENDMENT`;
- 0 ADR revogada;
- 0 ADR órfã;
- 0 referência a ADR inexistente.

A contagem de issues por ADR foi recalculada e validada contra a matriz de issues.

## 13. Validação automatizada ampliada

O novo `validate_phase_b.py` verifica:

- contagem e identidade de sprints, issues e ADRs;
- status das ADRs;
- prioridades e estados de revisão;
- simetria de ocorrências entre arquivos e matrizes;
- contagens de issues e emendas por sprint;
- mapeamento e contagem issue–ADR;
- 1.588 linhas de requisitos/aceite;
- 229 linhas de dependência;
- ciclos em sprints e issues;
- truncamentos normativos;
- estados canônicos de workflow;
- hash da fonte histórica;
- links Markdown relativos;
- conflitos de status e sequência operacional.

Resultado final:

```text
PHASE_A_VALIDATION: PASS
PHASE_B_REQUIREMENTS_REVALIDATION_V2: PASS
ERRORS: 0
```

## 14. Artefatos criados ou atualizados

### Novos

- `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`;
- `10-audit/PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv`;
- `10-audit/PHASE_B_REVALIDATION_REPORT_V2.md`.

### Atualizados

- 12 arquivos de issue com truncamento material;
- 8 arquivos de sprint afetados pela fonte truncada;
- `02-product/REQUIREMENTS_BASELINE.md`;
- `03-architecture/REQUIREMENT_DEPENDENCY_DAG.md`;
- `06-quality/ACCEPTANCE_CRITERIA_STANDARD.md`;
- `10-audit/PHASE_B_ISSUE_MATRIX.csv`;
- `10-audit/PHASE_B_SPRINT_MATRIX.csv`;
- `10-audit/PHASE_B_ADR_MATRIX.csv`;
- `10-audit/PHASE_B_OVERLAP_RESOLUTION.md`;
- `10-audit/TRUNCATION_RESOLUTION.md`;
- governança, plano mestre, README, status, decision log, changelog, manifest e validator.

## 15. Riscos residuais

Permanecem riscos de implementação, não de definição de requisito:

- licenças e termos de fontes/modelos;
- qualidade semântica e geoespacial real;
- capacidade GPU e custos;
- operação de storage/fila;
- comportamento sob carga;
- segurança e DR comprovados em ambiente real.

Esses riscos possuem owners, gates e evidências exigidas. Eles não podem ser encerrados apenas por documentação.

## 16. Gate final

- `REQUIREMENTS_REVIEW: COMPLETE / REVALIDATED / APPROVED`
- `REQUIREMENT_FINDINGS: 19/19 RESOLVED_DOCUMENTALLY`
- `OPEN_REQUIREMENT_BLOCKERS: 0`
- `NORMATIVE_TRUNCATIONS: 0`
- `SPRINT_DEPENDENCY_CYCLES: 0`
- `ISSUE_DEPENDENCY_CYCLES: 0`
- `IMPOSSIBLE_REQUIREMENTS: 0`
- `VALIDATION_ERRORS: 0`
- `NEXT_STAGE: A0.1`
- `PRODUCT_IMPLEMENTATION: BLOCKED UNTIL A0 PASS`

## 17. Parecer final

**A Fase B está integralmente revalidada e aprovada.** Todos os problemas identificados na revisão anterior e nesta nova auditoria foram corrigidos no ZIP. O repositório está apto a iniciar o planejamento controlado de A0.1, sem autorização para começar sprints funcionais antes do fechamento de A0.1–A0.4.
