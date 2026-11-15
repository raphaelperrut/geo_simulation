# Plano de arquivos — FOUND-0001

- **Issue:** Materializar o layout normativo do monorepo
- **Owner primário:** `PLATFORM`
- **Status:** `DONE`
- **Regra:** o estado `EXISTS` abaixo registra a materialização integrada da FOUND-0001; não declara runtime ou funcionalidade de produto.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.1 | `IMPLEMENTATION_OWNER` | YES | Criar diretórios, manifests e ownership sem implementar funcionalidades de produto. |

## Arquivos por ocorrência

### FOUND-0001@A0.1

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0001.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0001.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0001.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0001/A0.1/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/pyproject.toml` | Platform | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/package.json` | Platform | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/pnpm-workspace.yaml` | Platform | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/Makefile` | Platform | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/CODEOWNERS` | Platform | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/turbo.json` | Platform | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/.gitignore` | Platform | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/.editorconfig` | Platform | `EXISTS` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

Os diretórios declarados pelos workspaces serão materializados pelas issues owners quando contiverem arquivos autorizados. FOUND-0001 não cria diretórios vazios, `.gitkeep`, READMEs ou placeholders.

## Expansão administrativa executada após CHANGES_REQUESTED

| Arquivo | Finalidade administrativa | Owner | Justificativa | Análise de colisão | Rollback | Novo review |
|---|---|---|---|---|---|---|
| `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | reconciliar somente o estado de existência dos oito artefatos de `FOUND-0001@A0.1` | PLATFORM | a matriz central ainda declarava `PLANNED_NOT_CREATED` após a materialização autorizada | arquivo central compartilhado; alteração restrita às linhas da ocorrência FOUND-0001, sem tocar FOUND-0008, FOUND-0011 ou outra issue | restaurar as oito células de `EXISTS` para `PLANNED_NOT_CREATED` junto com a remoção dos artefatos | concluído antes do merge |

A expansão não autorizava, por si só, mudança de critérios, gates, review documental, dependências, arquivos de outras ocorrências ou promoção operacional. O encerramento em `DONE` decorre da integração revisada pela PR `#25`, CI `GREEN`, commit `c63ca81ea86e2473b839db930e170fcaa533f60e`, Owner review `COMPLETED / APPROVED_FOR_CI` e deferred Owner re-review `COMPLETED / APPROVED_FOR_MERGE`. `PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv` e `PHASE_F_ISSUE_REVIEW_MATRIX.csv` permanecem snapshots normativos históricos, inspecionados em modo somente leitura e preservados em `NOT_STARTED`.

## Evidência de encerramento

- GitHub Issue `#8`: `CLOSED`;
- Pull Request `#25`: `MERGED`;
- commit/push/merge: executados; commit integrado `c63ca81ea86e2473b839db930e170fcaa533f60e`;
- CI: `GREEN`;
- evidência agregada: `/10-audit/evidence/FOUND-0001/A0.1/review.json`;
- nenhuma autorização de `A0_EXIT`, piloto ou produção foi emitida.

## Correção documental #27 — autorização restrita

Fonte: Issue #27 e seção “Correção documental” da issue local. Writer único: agente vmpipe desta tarefa; operação `MODIFY_EXISTING` somente nos quatro paths abaixo, já existentes:

| Caminho | Owner |
|---|---|
| `/08-delivery/issues/FOUND-0001.md` | PLATFORM |
| `/08-delivery/file-plans/FOUND-0001.md` | PLATFORM |
| `/08-delivery/test-plans/FOUND-0001.md` | QA |
| `/10-audit/evidence/FOUND-0001/A0.1/review.json` | QA |

Rollback da finalização documental: `git revert <commit-da-finalizacao-documental>` em branch dedicada e PR revisado, após confirmar o diff restrito a esses quatro paths; sem reescrever histórico, reverter automaticamente a implementação ou restaurar file-state da Fase F. Preservar evidência integrada por registro corretivo.

Rollback da implementação original: operação independente conforme `review.json#/rollback/post_merge`, incluindo restauração de file-state da Fase F e todas as validações obrigatórias. A expansão administrativa histórica acima pertence somente a esse segundo escopo; não autoriza alterar matrizes ou manifests nesta correção. `DONE` / `CLOSED`, governança A0.1 e gates de promoção permanecem preservados.
