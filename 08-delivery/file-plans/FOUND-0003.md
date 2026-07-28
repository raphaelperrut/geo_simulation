# Plano de arquivos — FOUND-0003

- **Issue:** Materializar bounded contexts e owners
- **Owner primário:** `PLATFORM`
- **Status:** `IN_PROGRESS` — segunda remediação writer em execução; terceiro review e merge pendentes
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.1 | `IMPLEMENTATION_OWNER` | YES | Mapear módulos, tabelas, eventos e responsáveis por contexto. |

## Arquivos por ocorrência

### FOUND-0003@A0.1

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0003.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0003.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0003.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | QA/Platform | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | QA/Platform | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0003/A0.1/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/03-architecture/MONOREPO_LAYOUT.md` | Architect | `EXISTS` | DOCUMENT_ONLY |
| `DELIVERY` | `MODIFY_EXISTING` | `/03-architecture/ddd/CONTEXT_OWNERSHIP_MATRIX.csv` | Architect | `EXISTS` | DOCUMENT_ONLY |
| `DELIVERY` | `MODIFY_EXISTING` | `/03-architecture/ddd/CONTEXT_DATA_OWNERSHIP.md` | Architect | `EXISTS` | DOCUMENT_ONLY |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Decisão complementar do Owner

O Owner autorizou a continuação após o bloqueio
`FOUND_0003_IMPLEMENTATION_BLOCKED_FILE_PLAN` e determinou:

- evidência consolidada exclusivamente em
  `/10-audit/evidence/FOUND-0003/A0.1/review.json`;
- nenhuma criação em `/10-audit/evidence/FOUND-0003/gates/`;
- atualização somente das linhas da FOUND-0003 na matriz de critérios;
- reconciliação factual do bundle para `EXISTS` na matriz de arquivos;
- projeções atualizadas apenas pelos writers canônicos e mantidas no diff
  somente quando não forem byte-idênticas.

Esta ampliação preserva owners e classificações canônicos, não autoriza outro
path e não amplia o escopo para código funcional, enforcement, skeleton,
reorganização de testes ou harness.

## Segunda decisão complementar do Owner

Para remediar o segundo review da PR #38, o Owner ampliou o conjunto de dez
para onze paths e autorizou `MODIFY_EXISTING` em
`/03-architecture/MONOREPO_LAYOUT.md`, com owner canônico `Architect` e
finalidade exclusiva de reconciliar o layout normativo com o estado factual.
Não há autorização para criar `/tests/system/`, alterar o collision register,
reorganizar o monorepo ou antecipar FOUND-0009/0010.

## Rollback

Antes da integração, reverter somente os commits desta branch ou fechar a PR,
sem alterar `main` e sem reescrever histórico. Após eventual integração, usar
branch dedicada e `git revert` revisado; restaurar apenas as linhas da
FOUND-0003 nas matrizes, regenerar as projeções pelos writers canônicos e
preservar a evidência integrada ou supersedê-la por registro corretivo.
