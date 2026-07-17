# Template Contract v1

- **Status:** `APPROVED — PHASE E`
- **Versão normativa:** `1.0.0`
- **Owner semântico:** Bounded Context `Catalog`
- **JSON Schema:** [`schemas/template-contract.schema.json`](schemas/template-contract.schema.json)
- **Complemento de lifecycle:** [`TEMPLATE_LIFECYCLE.md`](TEMPLATE_LIFECYCLE.md)
- **ADRs:** ADR-025, ADR-026, ADR-027, ADR-030 e ADR-048
- **Issues:** FOUND-0036, GEO-0106, GEO-0209, GEO-1005, GEO-1006, GEO-1607 e GEO-2707

## 1. Propósito

O Template Contract define o conteúdo executável e versionado de um template de caso de edição. Ele é distinto do Template Lifecycle Contract: este documento especifica **a forma e as invariantes do template**; o lifecycle especifica estados, aprovação, depreciação e retirada.

Um template transforma slots, artifact bindings, policy snapshots e contexto permitido em um PromptBundle. Template não é prompt solto, código, macro de shell ou configuração específica de um único backend.

## 2. Estrutura

Uma versão de template contém:

- identidade: `template_id`, `template_version`, `edit_case_ref`;
- metadata: nome, descrição, locale, owner, tags;
- lifecycle snapshot;
- `extends` para herança simples;
- `components` para composição;
- `slots` tipados;
- `prompt_fragments`;
- `router_hints`;
- `postprocess_hints`;
- `quality_checks`;
- `output_bindings`;
- `policy` e sensitivity;
- compatibility;
- compiler constraints;
- fixtures/evidence;
- integrity.

## 3. Slots

Cada slot declara:

- nome e tipo;
- required/default;
- label/description por locale;
- constraints;
- allowed coercions;
- source permissions;
- sensitive/redaction;
- rendering strategy;
- artifact role e grid relation quando aplicável.

Defaults devem ser literais e determinísticos. Default derivado de relógio, rede, usuário corrente ou estado mutável é proibido. Slot secreto não é permitido; credenciais usam secret references fora do template e nunca entram no PromptBundle.

Mudanças em slots:

- novo slot opcional com default seguro: minor;
- novo slot obrigatório: major;
- restrição mais estreita que invalida valores anteriores: major, salvo template ainda não publicado;
- correção de label: patch;
- mudança de significado mantendo nome: proibida; criar novo slot/major.

## 4. Prompt fragments

Fragments são unidades ordenadas e tipadas:

- `SYSTEM` — invariantes do produto/adapter;
- `CONTEXT` — contexto factual permitido;
- `INSTRUCTION` — ação principal;
- `CONSTRAINT` — limites espaciais/semânticos;
- `NEGATIVE` — conteúdo a evitar;
- `OUTPUT` — formato/resultado esperado.

Cada fragment possui ID, versão, template text, required variables, escaping mode e content hash. Fragments podem ser reutilizados por composição, mas sua versão é fixa.

O render engine oferece apenas:

- interpolação segura de slots;
- condicionais declarativas simples;
- iteração limitada sobre listas;
- filtros aprovados e determinísticos;
- escaping específico do target.

É proibido:

- eval;
- acesso a atributo arbitrário;
- import;
- filesystem/rede;
- execução de comando;
- lookup de segredo;
- funções não registradas;
- template include por path mutável.

## 5. Herança

`extends` referencia no máximo um parent com versão exata e hash. Regras:

1. cadeia acíclica, profundidade máxima 5;
2. parent deve ser compatível com o mesmo edit case family;
3. child pode adicionar fragments, slots opcionais e checks;
4. child não pode enfraquecer policy/sensitivity/check bloqueante;
5. override deve ser explicitamente permitido pelo campo do parent;
6. remoção ou mudança de slot herdado obrigatório exige major;
7. o compilador registra toda a cadeia no PromptBundle.

Herança múltipla é proibida para evitar diamond/precedência ambígua.

## 6. Composição

`components` permite reuso horizontal de fragments, policies, quality profiles e output profiles. Cada componente possui type, ID, versão, hash, position e merge strategy.

Precedência normativa:

1. parent;
2. componentes por `position` e ID;
3. template local;
4. overrides de compilação explicitamente permitidos;
5. slot values.

Conflitos usam `ERROR_ON_CONFLICT` por padrão. `MOST_RESTRICTIVE` aplica-se a policy, sensitivity e blocking checks. Listas usam `APPEND` ou `MERGE_BY_KEY`; replace só em campos marcados replaceable.

## 7. Router hints

Hints descrevem capability, modalidade, modelo preferido, backend preferido, fallback, recursos, latency/cost e data residency. Eles não podem nomear classes Python, endpoints ou parâmetros secretos. Hints são sugestões/restrições compiladas; o Router decide e registra no ExecutionPlan.

Um template pode indicar Qwen, LaMa, SAM ou ControlNet como família preferida, mas deve declarar capability abstrata. A UI não depende de nomes de backend.

## 8. Postprocess e outputs

`postprocess_hints` define operações declarativas. `output_bindings` mapeia roles para Artifact Contract profiles, por exemplo:

- `PRIMARY_EDIT` → `COG`;
- `VALIDITY_MASK` → `MASK`;
- `FOOTPRINT` → `VECTOR`;
- `QUALITY_REPORT` → `REPORT`;
- `AUDIT_PACKAGE` → `AUDIT`;
- `THUMBNAIL` → `THUMBNAIL`;
- `MAP_PREVIEW` → `PREVIEW`.

Cada output informa required, cardinality, official/derived, publication gate, retention e synthetic status.

## 9. Quality checks

Templates aprovados devem fixar checks/versões/thresholds. Checks podem ser herdados/adicionados, mas um child não reduz severity nem relaxa threshold sem major e nova aprovação.

Checks mínimos dependem do caso. Para edição por máscara, normalmente incluem outside-mask change, alpha leakage, surrounding preservation, georeference/grid e synthetic metadata. O contrato não presume que todos os modelos suportam todos os checks; a compatibilidade é validada antes de publicação.

## 10. Política e sensibilidade

`policy` inclui:

- sensitivity: `NORMAL`, `SENSITIVE`, `RESTRICTED`;
- allowed audiences;
- human review requirement;
- export restrictions;
- source/license conditions;
- data residency;
- required attribution;
- synthetic labeling;
- retention class.

Regra de maior restrição aplica-se entre parent, components, edit case e tenant policy. Feature flag não substitui aprovação.

## 11. Compilação

O compilador:

1. resolve versão exata, lifecycle e hash;
2. resolve parent/components;
3. constrói schema efetivo de slots;
4. valida inputs e policy;
5. renderiza fragments deterministicamente;
6. consolida hints/checks/outputs;
7. produz PromptBundle v2;
8. calcula hash e assinatura;
9. persiste artifacts/evidence;
10. emite evento.

A compilação não executa IA. Endpoint de compile retorna bundle ou erro estruturado.

## 12. Versionamento e compatibilidade

Template usa SemVer. `compatibility` declara:

- PromptBundle major/minor suportado;
- edit case versions;
- required capabilities;
- artifact contract major;
- compiler minimum version;
- deprecated slots;
- migration notes.

Templates publicados são imutáveis. Duplicar/editar cria nova versão. Consumers nunca resolvem `latest` durante replay.

## 13. Validação e fixtures

Antes de `APPROVED`, deve existir:

- fixture mínima válida;
- fixture inválida por slot/policy;
- golden PromptBundle hash;
- pelo menos um backend/capability elegível;
- expected outputs e checks;
- benchmark baseline;
- rollback/migration note.

Harness por template compila fixtures, compara hash, executa backends aprovados quando disponível e detecta regressão de qualidade. Ausência de backend real não é mascarada por mock em status de produção.

## 14. Integridade

O template publicado usa JSON canônico, SHA-256 e assinatura conforme policy. Hash cobre fragments, slots, inheritance, components, hints, checks, outputs, compatibility e policy. Labels/UI text podem ser separadas em resources versionados; quando influenciam prompt, entram no hash.

## 15. Erros

- `TPL_SCHEMA_INVALID`;
- `TPL_LIFECYCLE_INELIGIBLE`;
- `TPL_PARENT_NOT_FOUND`;
- `TPL_INHERITANCE_CYCLE`;
- `TPL_COMPONENT_CONFLICT`;
- `TPL_SLOT_INVALID`;
- `TPL_RENDER_UNSAFE`;
- `TPL_POLICY_WEAKENING`;
- `TPL_NO_COMPATIBLE_BACKEND`;
- `TPL_GOLDEN_HASH_MISMATCH`;
- `TPL_SIGNATURE_INVALID`.

## 16. Conformance

Conformance exige schema/fixtures, compile determinístico, detecção de ciclo/conflito, policy monotônica, SemVer, golden bundle, output bindings e integração com Registry/PromptBundle/AIBackend/Artifact Contracts.
