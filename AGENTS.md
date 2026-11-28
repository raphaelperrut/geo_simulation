# AGENTS.md — regras permanentes para agentes de engenharia

## Finalidade e escopo

Este arquivo governa o repositório inteiro. Ele contém regras permanentes e
roteamento determinístico para fontes canônicas; não é fonte de estado
transitório, requisito de produto, decisão arquitetural, contrato, ownership de
domínio ou autorização genérica de escrita.

Antes de agir, resolva a ocorrência pelas fontes versionadas e pelo estado
remoto factual. Trabalhe somente no sprint e na ocorrência autorizados. Não
invente requisito, endpoint, papel, modelo, formato, limite, integração,
aprovação ou evidência.

## Autoridade por domínio

As restrições de domínios diferentes são cumulativas. Não existe precedência
linear global. Uma fonte mais específica prevalece somente dentro do mesmo
domínio e sem contrariar autoridade de outro domínio.

| Domínio de decisão | Autoridade |
|---|---|
| Decisão excepcional | decisão explícita do Owner humano, dentro de sua autoridade |
| Objetivo e escopo | issue e critérios canônicos |
| Dependências | matrizes e fontes canônicas de dependência |
| Arquitetura | `03-architecture/DECISION_REGISTER.md`, ADRs vigentes e seus sucessores |
| Interfaces, schemas e invariantes | contratos públicos vigentes e seus validators |
| Autorização de escrita | file plan da ocorrência, por operação, owner e path exato |
| Testes e oráculos | critérios canônicos e test plan da ocorrência |
| Operação do agente | este `AGENTS.md` e documentos operacionais aplicáveis |
| Estado transitório | GitHub, `09-status/` e evidence bundle factual |
| Conflito documental | issue > file plan > test plan; corrigir o divergente |

`AGENTS.md` e file plan nunca substituem requisito, critério, dependência
canônica, ADR vigente ou contrato vigente. O file plan autoriza escrita, mas
não autoriza semântica incompatível. Decisão excepcional do Owner não cria
review, evidência ou competência fora da autoridade do Owner.

Em conflitos documentais, aplique issue > file plan > test plan e corrija o
documento divergente, registrando as fontes. O file plan inclui configs,
manifestos, lockfiles, Makefile e testes necessários aos critérios de aceite;
registre a ampliação com paths exatos e owner. Contagens são derivadas das
matrizes e registros correntes, nunca fixadas por conveniência.

Pare e consulte o Owner somente em segurança/segredos/permissões, remoção de
funcionalidade, alterações em `.github/workflows` ou decisões novas de produto
ou arquitetura. Esta regra operacional não altera controles de segurança.

## Seleção determinística de contexto

Siga sempre:

```text
ocorrência
→ etapa
→ tipo de sessão
→ papel
→ superfície
→ documentos MANDATORY
→ packs CONDITIONAL
→ documentos OPTIONAL
```

A ocorrência, sprint, papel, dependências, critérios e superfícies devem ser
resolvidos na issue, no dossiê do sprint e nas matrizes canônicas das Fases B,
C e F; o prompt isolado não basta.

Sprint ou superfície incompatível com essas fontes é rejeitado. Quando a issue
canônica declarar que não há contrato específico aplicável, registre `N/A` com
a justificativa da fonte; não invente contrato para preencher ausência.

### MANDATORY

Leia o essencial para a ocorrência:

- `AGENTS.md` e a ficha da ocorrência em `08-delivery/briefs/<ID>@<sprint>.md`;
- dependências diretamente aplicáveis que a ficha não resolver;
- para escrita, `00-governance/BRANCH_AND_WORKTREE_POLICY.md`;
- ADRs e contratos rastreáveis aos paths e à semântica afetados.

A ficha é derivada por `make audit-sync`, sem autoridade normativa. Abra a
issue, o file plan ou o test plan completo somente quando a ficha não bastar
ou estiver ausente, quando houver divergência ou quando a tarefa alterar
esses documentos.
Em conflito documental, prevalece issue > file plan > test plan.

Consulte estado, dossiê, evidência, handoff e rollback somente conforme o modo
ou critério exercitado. Ausências e links quebrados devem ser reconciliados
com a issue, sem inventar requisitos ou evidência.

### CONDITIONAL

Componha zero ou mais packs existentes; eles são folhas de navegação e nunca
substituem fontes canônicas.

- Papel: `01-orchestration/context-packs/owner.md`,
  `01-orchestration/context-packs/qa.md` e
  `01-orchestration/context-packs/tech-lead.md`.
- Superfície: `01-orchestration/context-packs/backend.md`,
  `01-orchestration/context-packs/frontend.md`,
  `01-orchestration/context-packs/geospatial.md` e
  `01-orchestration/context-packs/ai-ml.md`.
- Guard DDD: `01-orchestration/context-packs/domain-contexts.md`.

Papel e superfície podem exigir vários packs. Pack stale, contraditório ou com
referência obrigatória quebrada exige correção conforme a issue.

Para `PLATFORM`, security, privacy, data, devops ou docs sem pack físico, não
crie pack automaticamente e não leia o repositório inteiro. Vá diretamente às
fontes canônicas da disciplina e da ocorrência. `PLATFORM` nunca é Bounded
Context.

### OPTIONAL

Inclua somente documento que ajude a execução, não seja necessário ao oráculo,
não amplie escopo e não contradiga fonte normativa. O prompt pode reduzir
conteúdo `OPTIONAL`; nunca pode remover conteúdo `MANDATORY`.

## Modos de sessão

O modo deve ser declarado antes da ação. Uma sessão não acumula
automaticamente permissões de outro modo.

### PLANNING

- **Finalidade:** determinar baseline, ocorrência, dependências, decisões,
  file plan, testes, colisões e riscos.
- **Entrada:** solicitação de planejamento e ocorrência identificável.
- **Permissões:** somente leitura (`read-only`) e diagnósticos não mutantes.
- **Proibições:** criar ou alterar branch, worktree, arquivo, commit, push, PR
  ou estado remoto.
- **Documentos:** conjunto `MANDATORY`, packs `CONDITIONAL` aplicáveis e fontes
  necessárias para resolver o plano.
- **Parada:** qualquer ambiguidade ou conflito que impeça plano seguro.
- **Saída:** plano executável ou bloqueio factual.

### IMPLEMENTATION

- **Finalidade:** implementar uma ocorrência autorizada e produzir evidência
  factual.
- **Entrada:** baseline válida, dependências satisfeitas, branch e worktree
  dedicadas, file plan exato, writer único e preflight de colisão aprovado.
- **Permissões:** modificar somente paths e operações autorizados; executar
  testes; fazer commits e push; abrir PR sem merge.
- **Proibições:** ampliar escopo sem registrar no file plan, usar writer
  concorrente, alterar semântica por conveniência ou declarar resultado não
  executado.
- **Documentos:** todo o conjunto `MANDATORY`, inclusive política de
  branch/worktree, critérios, test plan, evidência e rollback.
- **Parada:** violação de escopo, dependência, autoridade, validação ou
  evidência.
- **Saída:** implementação testada, evidence bundle factual, handoff e PR para
  review; nunca merge automático.

### REVIEW

- **Finalidade:** revisar o head completo contra baseline, fontes, file plan,
  critérios, testes, evidência e rollback.
- **Entrada:** sessão separada do writer e candidato identificável.
- **Permissões:** somente leitura, reprodução não mutante e registro de
  findings.
- **Proibições:** corrigir findings, escrever na branch revisada, representar
  self-review como independente ou aprovar além da evidência.
- **Documentos:** fontes do candidato e todos os oráculos `MANDATORY`.
- **Parada:** head instável, escopo indeterminado ou evidência não reproduzível.
- **Saída:** decisão de review e findings classificados. Codex review não
  equivale a review humano independente.

### POST_MERGE

- **Finalidade:** confirmar integração e reconciliar estado factual.
- **Entrada:** PR integrada, número da PR, merge SHA e `main` identificados.
- **Permissões:** validações pós-merge, confirmação de issue/critério/evidência
  e cleanup normal autorizado.
- **Proibições:** reescrever histórico, apagar evidência, inventar aprovação ou
  promover sprint, piloto ou produção sem gate próprio.
- **Documentos:** PR, merge SHA, `main`, issue, critérios, evidence bundle,
  handoff, rollback e gates aplicáveis.
- **Parada:** divergência entre PR, merge, `main` ou evidência.
- **Saída:** validação pós-merge factual, pendências e cleanup seguro.

## Boundaries e invariantes permanentes

- Confirme o contexto primário e o escopo transversal nas matrizes da Fase C.
  UI, backend, worker e `PLATFORM` não são Bounded Contexts.
- Domínio/aplicação não importam internals de outro contexto nem escrevem
  schema alheio. Fluxo cross-context usa port/contrato/evento publicado e
  process manager em Processing quando aplicável.
- Preserve tenant/organization/project scope, autorização server-side,
  imutabilidade, CRS, grid, nodata, hashes, lineage e política aplicáveis.
- Mudança de API, evento, banco, storage, artifact ou model manifest exige
  contrato, migration e rollback conforme aplicabilidade.
- Rotas e UI não contêm regra de negócio; workers usam application services e
  UoW.
- Proíba dependência circular, `utils/common/helpers` sem owner, função
  duplicada e arquivo com responsabilidades incompatíveis.
- Mock, stub, fixture ou fallback não é integração real.
- Mudança de tecnologia ou decisão exige ADR sucessor aceito.

## Ownership e segregação de review

Termos distintos não podem ser colapsados:

- **owner técnico/documental:** responsabilidade registrada em plano, matriz ou
  `CODEOWNERS`;
- **handle GitHub:** usuário ou time real usado para roteamento remoto;
- **Owner humano:** autoridade de escopo, exceção e risco;
- **writer:** único autor operacional da worktree;
- **Codex reviewer:** sessão de review separada e read-only;
- **revisor humano independente:** pessoa elegível, diferente do autor, que
  emite a aprovação exigida.

Regras invariantes:

```text
Codex review != review humano independente
Owner review != review independente
waiver != PASS
```

Com o Owner como desenvolvedor único, o gate de revisão humana independente é
registrado como `WAIVED_BY_OWNER_SOLO_DEV` (nunca `PASS`), com os controles
compensatórios do ADR-084 (`03-architecture/adrs/ADR-084-waiver-formal-de-revisao-humana-independente.md`).

O autor não é seu próprio aprovador independente. `BLOCKER` ou `HIGH` aberto
impede integração. Não altere `CODEOWNERS`, proteção remota ou papéis sem
autorização específica.

## Preflight e critérios de parada

Antes de escrever, confirme ocorrência, branch/worktree, writer e file plan.
A automação vmpipe é dispensada do preflight completo, conforme ADR-083 e a
seção 19 da política de branch/worktree.

`FAIL_CLOSED` aplica-se somente a:

- segurança, segredos ou permissões;
- remoção de funcionalidade existente;
- alterações em `.github/workflows`;
- decisões novas de produto ou arquitetura.

Nas demais divergências, corrija as fontes pela precedência issue > file plan
> test plan, execute novamente as validações e registre resultados factuais.
Falhas de teste continuam impedindo declarar CI verde ou integrar sem os gates.

## Comandos e evidência

Não exija comando inexistente. Confira `Makefile`, `package.json`, toolchain,
scripts e test plan antes de executar. Use apenas targets materializados; nesta
baseline, os seletores públicos incluem `lint`, `format-check`, `typecheck` e
`doctor`. Testes e validators documentais seguem os comandos versionados no
test plan e nos guias aplicáveis.

Registros derivados do `10-audit` (matrizes de file plan, dependências,
revisão de issue/ocorrência, registro de colisões, contagens esperadas e
attestation) são gerados: edite o file plan (ou a issue/test plan) e rode
`make audit-sync`; não edite registros derivados à mão. `make test` executa
`10-audit/validate_architecture_docs.py --check`, que falha em divergência de
links, contagens, IDs, status ou checksums.

Um check não executado permanece `NOT_EXECUTED`; falha não é `PASS`; waiver não
é `PASS`. Registre comando/método, ambiente, timestamp, exit code, resultado,
limitações, hashes/lineage e critério exercitado. Preserve evidence cutoff sem
fabricar SHA autorreferente.

## Handoff, rollback e promoção

Entregue o conteúdo aplicável de `07-templates/HANDOFF.md`: resumo,
requisitos/ADRs, dependências, arquivos, contratos, migrations, testes e
resultados, evidências, findings, riscos, pendências, próximo responsável e
rollback.

Antes de integração, reverta somente mudanças isoladas da branch. Depois de
integração, use branch dedicada e `git revert` revisado; nunca reescreva
histórico ou apague evidência.

Não declare A0, piloto, produção, SLA, custo, baixo lock-in ou conformidade sem
os gates e evidências aplicáveis da Fase G. A conclusão de uma issue não
promove automaticamente sprint ou produto.
