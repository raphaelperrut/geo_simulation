# DAG normativo de dependências — Fase B

**Status:** `ACYCLIC / APPROVED`

A dependência é um gate mínimo; não impede paralelismo dentro de um sprint quando ownership e contratos permitirem.

| Sprint | Depende de | Observação |
|---|---|---|
| A0.1 | — | entrada |
| A0.2 | A0.1 | bloqueia início até predecessores PASS |
| A0.3 | A0.1 | bloqueia início até predecessores PASS |
| A0.4 | A0.2, A0.3 | bloqueia início até predecessores PASS |
| 0.1 | A0.4 | bloqueia início até predecessores PASS |
| 0.2 | 0.1 | bloqueia início até predecessores PASS |
| 0.3 | 0.2 | bloqueia início até predecessores PASS |
| 1.1 | 0.3 | bloqueia início até predecessores PASS |
| 1.2 | 1.1 | bloqueia início até predecessores PASS |
| 1.3 | 1.2 | bloqueia início até predecessores PASS |
| 1.4 | 1.2, 1.3 | bloqueia início até predecessores PASS |
| 1.5 | 1.1, 1.2 | bloqueia início até predecessores PASS |
| 1.6 | 1.3, 1.5 | bloqueia início até predecessores PASS |
| 1.7 | 1.3, 1.5 | bloqueia início até predecessores PASS |
| 1.8 | 1.2, A0.2 | bloqueia início até predecessores PASS |
| 1.9 | 1.5, 1.7, 1.8, A0.3 | bloqueia início até predecessores PASS |
| 1.10 | 1.6, 1.9 | bloqueia início até predecessores PASS |
| 1.11 | 1.4, 1.10 | bloqueia início até predecessores PASS |
| 1.12 | 1.11 | bloqueia início até predecessores PASS |
| 2.1 | 1.12 | bloqueia início até predecessores PASS |
| 2.2 | 1.12, A0.3 | bloqueia início até predecessores PASS |
| 2.3 | 1.7, 1.8, A0.3 | bloqueia início até predecessores PASS |
| 2.4 | 1.9, 1.10 | bloqueia início até predecessores PASS |
| 2.5 | 2.1, 1.9 | bloqueia início até predecessores PASS |
| 2.6 | 1.9, 1.10 | bloqueia início até predecessores PASS |
| 2.7 | 2.3, 1.11 | bloqueia início até predecessores PASS |
| 2.8 | 1.11, 2.7 | bloqueia início até predecessores PASS |
| 2.9 | 1.12, 2.2 | bloqueia início até predecessores PASS |
| 2.10 | 2.8, 2.9 | bloqueia início até predecessores PASS |
| 2.11 | 2.3, 2.4, 2.5, 2.7, 2.8, 2.9, 2.10 | bloqueia início até predecessores PASS |
| 3.1 | 2.11 | bloqueia início até predecessores PASS |
| 3.2 | 2.11, 1.5 | bloqueia início até predecessores PASS |
| 3.3 | 3.2, 2.7 | bloqueia início até predecessores PASS |
| 3.4 | 2.11 | bloqueia início até predecessores PASS |
| 3.5 | 2.11, 3.4 | bloqueia início até predecessores PASS |

## Regra para issues

Cada issue herda as dependências do sprint e adiciona dependências explícitas do próprio arquivo. A matriz normativa `10-audit/PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv` registra as 230 issues canônicas e 80 arestas diretas explícitas, além dos gates herdados por sprint. Ocorrências repetidas seguem a alocação da Fase B; uma ocorrência adicional nunca cria novo owner de implementação. O validator verifica referências inexistentes e ciclos tanto no DAG de sprints quanto no grafo explícito de issues.

## Dependency requirements por ocorrência

A relação direta conserva sua proveniência: PHASE_B_NORMATIVE (fonte em
PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv) ou PHASE_F_DERIVED_EXECUTION (fonte em
PHASE_F_ISSUE_REVIEW_MATRIX.csv). Uma relação pode ter vários bindings e não
é recontada por occurrence. Fase F projeta, não promove, relações derivadas.

Cada binding JSON registra blocked Canonical ID pela coluna issue_id;
depends_on (blocker); blocked_occurrence; required_blocker_occurrence;
dependency_mode; required_capability; required_artifact (lista de paths);
satisfaction_evidence (lista de paths) e native_projectable (YES/NO).
As occurrences usam IDs canônicos issue@sprint legado. Seu sprint_gate contém
somente o gate do próprio Sprint; sprint_gates na Issue agregada preserva o
catálogo das suas occurrences sem bloquear retroativamente a primeira.

- ISSUE_CLOSURE: required_blocker_occurrence é a única closure_authority=YES;
  a evidência de closure inclui validação das ocorrências anteriores e o
  encerramento factual da canonical Issue. Uma enabling slice não é closure.
- OCCURRENCE_EVIDENCE: evidence aceita da ocorrência e capability/artifacts
  específicos satisfazem a prerequisite mesmo com a Issue produtora OPEN.
  Não se exige closure posterior. Caminho planejado não comprova satisfação.
- CONTRACT_GATE_NO_FULL_CLOSURE (derivado, FOUND-0057): contrato estável do
  produtor é pré-requisito, mas não implica capacidade aprovada nem closure.
- CONTRACT_AND_EVIDENCE_GATE (derivado, FOUND-0057): contrato estável mais
  evidência específica e verificável da ocorrência produtora.
- CONTRACT_AND_INTEGRATION_GATE (derivado, FOUND-0057): contrato estável mais
  integração real executada, nunca mock/fake/fixture.
  Os três modos são native_projectable=NO e não são PASS funcional; contrato,
  schema ou artefato planejado não os satisfaz. OCCURRENCE_EVIDENCE conserva
  o significado anterior.
- Não há modalidade implícita: todos os pares declaram seus bindings. Uma
  prerequisite tardia não se aplica retroativamente a ocorrências iniciais.
- Evidence aceita requer identidade, resultado/oráculo, hashes e lineage
  reconciliados com artifact e escopo; o checker de satisfação recebe somente
  o mapa de evidências previamente verificadas, nunca apenas filenames.
- native_projectable é calculado para o par inteiro: YES somente se todos os
  bindings exigem closure e cobrem todas as ocorrências consumidoras. OE e
  pares de aplicabilidade somente tardia são NO. Isso não remove a obrigação
  documental/operacional de um binding derivado.
- O grafo composto inclui occurrence → producer occurrence, closure →
  occurrences anteriores, occurrence → início do Sprint e início → conclusão
  de predecessores. A conclusão do Sprint requer todas as suas occurrences.
  Ciclos em qualquer nível ou producer posterior incompatível são inválidos.

FOUND-0057 reconciliou 17 pares / 18 bindings derivados: 6
CONTRACT_GATE_NO_FULL_CLOSURE, 2 CONTRACT_AND_EVIDENCE_GATE e 10
CONTRACT_AND_INTEGRATION_GATE (antes ISSUE_CLOSURE; closure 403 → 385 bindings,
native-projectable derivados 294 → 277). Os 81 pares B e os demais 368 pares
permanecem idênticos.

Contagens correntes (pós-FOUND-0057): 81 normativas (80 ISSUE_CLOSURE, 1 OCCURRENCE_EVIDENCE,
80 native-projectable); 304 derivadas; 385 pares B/F; 409 bindings (385 closure,
6 occurrence-evidence, 18 dos novos modos; antes da mudança: 403 closure). 230 identidades e closure authorities; 245 occurrences.

GEO-3205 é movida de 2.11 para 3.2, após GEO-2002 e seu band mapping GEO-2001,
sem alterar a ordem dos Sprints. O RC 2.11 não exige o E2E espectral posterior.
GEO-1003@1.9 usa a evidence habilitadora GEO-0801@1.9; closure @2.3 é separada.

## Ready não é sinônimo de dependency-unblocked

Dependency satisfied significa que todas as prerequisites aplicáveis têm
closure/evidence correspondente. Ready exige também Issue OPEN, occurrence
no Sprint atualmente autorizado, gates satisfeitos, ausência de condição
explícita Blocked/In Review e autorização operacional. Uma Issue futura sem
blockers continua Backlog. Gates de Sprint não viram blockers artificiais.

## Identidade dos file plans

Nome exato FOUND-NNNN.md ou GEO-NNNN.md e H1 correspondente identificam
o único plano canônico de cada Issue. Suplementos usam nome ID-sufixo.md e
frontmatter plan_kind: SUPPLEMENTAL / canonical_owner_issue: ID, sem H1
canônico duplicado. Há 231 arquivos físicos, 230 planos canônicos e 1
suplementar. O glob físico não define a contagem de Issues.
