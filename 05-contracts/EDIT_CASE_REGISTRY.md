# Edit Case Registry Specification v2

- **Status:** `APPROVED — PHASE E`
- **Versão normativa:** `2.0.0`
- **Owner semântico:** Bounded Context `Catalog`
- **JSON Schema:** [`schemas/edit-case-registry.schema.json`](schemas/edit-case-registry.schema.json)
- **ADRs:** ADR-026, ADR-027, ADR-048 e ADR-062
- **Issues:** FOUND-0035, GEO-0106, GEO-0208, GEO-2409, GEO-2410 e GEO-2707

## 1. Propósito

O Edit Case Registry é o catálogo versionado de casos de edição e análise disponibilizados pelo produto. Ele define a semântica de cada caso, seus estados, workflow, operações, inputs, outputs, templates elegíveis, políticas, perfis de validação, artefatos de evidência e regras de rollback. O Registry não executa IA; ele determina o que é publicável, compilável e selecionável.

Cada versão de `EditCaseDefinition` é imutável. O estado de lifecycle é atualizado por transições auditadas, sem reescrever o conteúdo publicado. Consumidores recebem snapshots publicados por contrato ou evento; não acessam tabelas internas do Catalog.

## 2. Unidade de registro

A unidade normativa é uma versão de caso:

- `edit_case_id`: identidade estável da família;
- `edit_case_version`: SemVer da definição;
- `family_id`: agrupamento de variantes relacionadas;
- `slug`: nome humano estável, não usado como chave de integridade;
- `name`, `description`, `category`, `tags`;
- `owner` e `approvers`;
- `lifecycle`;
- `workflow`;
- `supported_operations`;
- `input_profile` e `output_profile`;
- `template_refs`;
- `validation_profile`;
- `publication_policy`;
- `artifact_requirements`;
- `rollback_policy`;
- `lineage`, `compatibility` e `integrity`.

## 3. Estados

Estados normativos:

`DRAFT → EXPERIMENTAL → REVIEW → APPROVED → DEPRECATED → RETIRED`

`BLOCKED` é um estado de interrupção que pode ser alcançado a partir de qualquer estado ativo. A retomada exige transição explícita para o estado anterior autorizado ou para `REVIEW`.

### 3.1 Semântica

- `DRAFT`: criação interna; não aparece para usuários finais.
- `EXPERIMENTAL`: uso limitado, rotulado e submetido a quotas/políticas experimentais.
- `REVIEW`: congelado para avaliação; novas alterações criam nova versão ou retornam a draft antes de publicação.
- `APPROVED`: disponível conforme audience e policy.
- `DEPRECATED`: continua resolvível para projetos existentes, mas não é padrão para novos usos; deve indicar substituto quando houver.
- `RETIRED`: não pode originar novos PromptBundles; histórico e replay condicionado permanecem.
- `BLOCKED`: indisponível por risco, licença, regressão, segurança, política ou incidente.

### 3.2 Transições permitidas

| Origem | Destino | Gate mínimo |
|---|---|---|
| DRAFT | EXPERIMENTAL | schema, owner, fixtures e policy preliminar |
| EXPERIMENTAL | REVIEW | benchmark mínimo, outputs e riscos documentados |
| REVIEW | APPROVED | aprovações, license attestation, quality profile e rollback |
| APPROVED | DEPRECATED | razão, prazo e substituto opcional |
| DEPRECATED | RETIRED | janela de migração concluída |
| qualquer ativo | BLOCKED | razão e autoridade |
| BLOCKED | REVIEW | causa corrigida e evidência |
| APPROVED | REVIEW | revalidação sem alterar versão publicada; novas mudanças exigem nova versão |

Saltos não listados são inválidos. `RETIRED` é terminal para novas execuções; reativação exige nova versão, não reversão do registro antigo.

## 4. Workflow de governança

O workflow de publicação é separado do workflow funcional do caso. Ele possui:

1. `authoring` — criação e validação estrutural;
2. `technical_review` — contrato, templates, outputs e integração;
3. `policy_review` — licença, sensibilidade, segurança e exportação;
4. `benchmark_review` — fixtures, métricas e regressão;
5. `approval` — decisão de owner/approvers;
6. `publication` — snapshot e evento;
7. `monitoring` — métricas, incidentes e regressões;
8. `deprecation` — comunicação e migração;
9. `retirement` — bloqueio de novos bundles e retenção histórica.

Cada etapa produz `evidence_artifact_ids`. Aprovação baseada apenas em checkbox sem evidência é inválida.

## 5. Schema funcional

### 5.1 Operações

`supported_operations` usa vocabulário estável, por exemplo:

- `INPAINT`;
- `OUTPAINT`;
- `REPLACE_REGION`;
- `REMOVE_OBJECT`;
- `ADD_OBJECT`;
- `SEGMENT`;
- `CLASSIFY`;
- `VECTORIZE`;
- `ANALYZE`;
- `GENERATE_MASK`.

Um caso pode suportar mais de uma operação somente quando seu template e quality profile deixam claro o comportamento. Operações genéricas `EDIT` ou `AI` são proibidas por não serem testáveis.

### 5.2 Input profile

Define:

- roles obrigatórios e opcionais;
- artifact types e media types aceitos;
- limites de pixels, tamanho, bandas e dtype;
- exigências de CRS/grid;
- slots obrigatórios e tipos;
- cardinalidade;
- regras de fonte/licença;
- preconditions verificáveis.

### 5.3 Output profile

Define artifacts esperados:

- papel, artifact type, formato e cardinalidade;
- oficial, derivado, preview ou evidência;
- synthetic status obrigatório;
- metadata mínima;
- publication gate;
- retention class;
- lineage requerido.

### 5.4 Templates

`template_refs` fixa `template_id`, versão ou range permitido, status mínimo e hash quando a versão é exata. Um caso `APPROVED` deve possuir pelo menos um Template Contract `APPROVED` compatível.

Ranges podem existir no Registry para seleção, mas o PromptBundle resultante sempre fixa uma versão exata. Ranges abertos sem major máximo são proibidos em produção.

## 6. Validação

A publicação passa por cinco camadas:

1. **schema:** JSON Schema e invariantes locais;
2. **referential:** templates, policies, checks e artifacts existem;
3. **compatibility:** input/output/template/backend contracts compatíveis;
4. **policy:** licença, audience, sensibilidade, residência e exportação;
5. **evidence:** fixtures, benchmarks e rollback demonstrados.

Erros bloqueantes:

- template inexistente ou retired;
- required slot sem definição;
- output sem Artifact Contract;
- policy sem snapshot/hash;
- ausência de owner/approver;
- lifecycle transition inválida;
- benchmark ausente para `APPROVED`;
- tentativa de sobrescrever versão publicada;
- dependência circular entre casos/templates;
- replacement que aponta para a própria versão.

## 7. Versionamento

SemVer é aplicado à definição:

- PATCH: descrição, tags ou correção sem alterar inputs/outputs/policies;
- MINOR: novo slot opcional, output opcional ou template compatível;
- MAJOR: alteração de operação, slot obrigatório, semântica, input/output obrigatório, policy ou lifecycle incompatível.

Versões publicadas são imutáveis. Nova versão inclui `supersedes` e `change_summary`. O Registry mantém todas as versões necessárias para lineage.

## 8. Rollback

Rollback não apaga publicação. Existem três ações:

- `BLOCK_VERSION`: bloqueia imediatamente novos usos da versão problemática;
- `RESTORE_DEFAULT`: muda o default para versão anterior ainda aprovada;
- `PUBLISH_CORRECTIVE_VERSION`: publica nova versão corrigida.

O plano de rollback deve indicar trigger, autoridade, tempo alvo, versões candidatas, migração de projetos, impacto em bundles existentes e comunicação. Bundles já executados permanecem auditáveis. Bundles compilados ainda não executados seguem a policy de revogação.

## 9. Artefatos e evidências

`artifact_requirements` e `evidence_artifact_ids` podem incluir:

- fixture de entrada;
- máscara e guidance;
- expected output ou baseline;
- benchmark report;
- quality report;
- policy attestation;
- approval record;
- migration guide;
- rollback rehearsal report;
- thumbnail/preview da galeria.

Todos seguem o Artifact Contract e possuem hash/lineage. Links externos mutáveis não contam como evidência oficial.

## 10. Publicação e consumo

Ao publicar, o Catalog cria snapshot imutável e emite `EditCasePublished`. Consumidores podem cachear o snapshot por versão/hash. Alterações de estado emitem `EditCaseStateChanged`; não exigem que consumidores consultem diretamente o banco do Catalog.

A UI da galeria usa apenas casos elegíveis para audience, tenant, feature flags e policy. O fato de um caso estar `APPROVED` não significa disponibilidade universal.

## 11. Backward compatibility

Consumidores devem fixar major version do schema. Campos opcionais novos são compatíveis; remoção, mudança de tipo ou semântica exige major.

Migração v1→v2:

- `lifecycle_state` torna-se `lifecycle.state`;
- `owner` torna-se objeto com principal/team;
- `required_slot_types` torna-se `input_profile.slots`;
- `allowed_template_ids` torna-se `template_refs` versionado;
- `publication_rules` torna-se `publication_policy` estruturada;
- `benchmark_profile_id` torna-se `validation_profile.benchmark_profile_id`;
- `supersedes_edit_case_id` torna-se `lineage.supersedes` com versão.

Registros v1 sem versão de template ou evidência podem ser importados como `DRAFT`/`LEGACY`, nunca promovidos automaticamente a `APPROVED`.

## 12. Integridade e assinatura

Cada definição publicada possui representação JSON canônica, SHA-256 e assinatura quando sensibilidade/policy exigir. Hash cobre workflow efetivo, profiles, templates, policies e compatibility. Estado operacional pode ser armazenado em registro separado para não invalidar o conteúdo publicado; o snapshot de publicação continua imutável.

## 13. Auditoria

Eventos mínimos:

- `EditCaseCreated`;
- `EditCaseVersioned`;
- `EditCaseSubmittedForReview`;
- `EditCaseApproved`;
- `EditCasePublished`;
- `EditCaseBlocked`;
- `EditCaseDeprecated`;
- `EditCaseRetired`;
- `EditCaseRollbackActivated`.

Cada evento registra ator, tenant quando aplicável, correlation, versão, hash, transição, reason code e evidence IDs. Conteúdo sensível é redigido.

## 14. Conformance

Uma implementação conforme deve demonstrar:

- máquina de estados e transições inválidas;
- imutabilidade de versões publicadas;
- publicação somente com template, policy, benchmark e artifacts válidos;
- bloqueio/rollback sem perda de lineage;
- seleção correta de default por audience;
- migração v1 sem promoção indevida;
- eventos via outbox;
- schema, fixtures e validator Fase E em PASS.

## 15. Concorrência, defaults e consistência

Alterações de estado, seleção de versão default e publicação usam controle otimista por `state_revision` e compare-and-set. Duas aprovações concorrentes não podem produzir defaults ambíguos. O Registry mantém no máximo uma versão default por combinação de caso, audience e policy scope; versões experimentais podem coexistir sem se tornarem default. Cache de consumidores é invalidado por evento versionado, mas a ausência temporária do evento não autoriza leitura de estado parcialmente publicado. A operação transacional grava snapshot, transição, evidence refs e outbox no mesmo commit. Conflito de revisão retorna erro explícito e exige releitura, nunca last-write-wins silencioso.
