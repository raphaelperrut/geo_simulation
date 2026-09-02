# Prompt Bundle Specification v2

- **Status:** `APPROVED — PHASE E`
- **Versão normativa:** `2.0.0`
- **Owner semântico:** Bounded Context `AI`
- **JSON Schema:** [`schemas/prompt-bundle.schema.json`](schemas/prompt-bundle.schema.json)
- **Exemplo JSON:** [`examples/valid/prompt-bundle.json`](examples/valid/prompt-bundle.json)
- **Exemplo YAML:** [`examples/yaml/prompt-bundle.yaml`](examples/yaml/prompt-bundle.yaml)
- **ADRs:** ADR-025, ADR-027, ADR-030, ADR-031, ADR-048, ADR-070 e ADR-081
- **Issues:** FOUND-0034, GEO-0107, GEO-0209, GEO-1005, GEO-1006 e GEO-1607

## 1. Propósito e escopo

`PromptPlan` validado dentro de `PlannerResult.v1` é entrada do compilador, não
do backend de pixels. Somente Template/Prompt Compiler produz o PromptBundle
versionado; texto livre do planner nunca substitui este contrato.

`PromptBundle` é o envelope imutável, reproduzível e verificável que descreve **o que será solicitado a uma capacidade de IA**, **com quais entradas**, **sob quais políticas**, **com quais parâmetros**, **como a saída será validada** e **qual conteúdo exato foi assinado e roteado**. Ele é o limite entre a compilação de um template e a criação de um `ExecutionPlan` pelo AI Router.

O bundle não é um simples texto de prompt. Ele contém a representação compilada de uma intenção de edição ou análise e deve permitir que outra execução, em ambiente compatível, reconstrua a mesma solicitação sem consultar estado mutável do catálogo. Por isso, referências a templates, casos de edição, políticas, artefatos e quality gates incluem versão e/ou hash. Identificadores sem snapshot ou versão não são suficientes para uma execução oficial.

Esta especificação cobre:

1. estrutura lógica e serialização JSON/YAML;
2. identidade, versionamento e imutabilidade;
3. hash canônico e assinatura;
4. herança e composição de templates;
5. compilação de slots e fragments;
6. referências a artefatos de entrada;
7. hints de roteamento, pós-processamento e validação;
8. compatibilidade retroativa e migração;
9. validação estrutural, semântica, política e operacional;
10. registro, revogação e auditoria.

Não pertencem ao `PromptBundle`:

- decisão final de backend, modelo, hardware ou fila — pertence ao `ExecutionPlan`;
- credenciais, tokens, URLs assinadas ou segredos;
- payload binário de imagem, máscara ou vetor;
- estado transitório de execução, progresso ou tentativas;
- resultado da inferência;
- regras mutáveis lidas em tempo de execução sem snapshot.

## 2. Linguagem normativa

Os termos **DEVE**, **NÃO DEVE**, **DEVERIA**, **NÃO DEVERIA** e **PODE** são normativos. Uma implementação é conforme somente quando atende todos os itens **DEVE/NÃO DEVE**, valida os fixtures obrigatórios e passa o validator da Fase E.

## 3. Princípios

### 3.1 Imutabilidade

Depois de compilado, um bundle não é editado. Qualquer mudança de prompt, slot, entrada, política, seed, quality gate ou hint cria novo `prompt_bundle_id` ou nova `revision`, conforme a política de identidade do serviço. O conteúdo assinado nunca é atualizado in place.

### 3.2 Autossuficiência controlada

O bundle deve carregar o suficiente para reproduzir a intenção, mas não deve duplicar bytes de artefatos nem incorporar segredos. O conteúdo textual compilado, valores resolvidos de slots, snapshots normativos e hashes das entradas são autossuficientes; arquivos permanecem no Artifact Contract.

### 3.3 Separação entre sugestão e decisão

`routing_hints` expressa preferência e restrições do template ou usuário. O AI Router decide o backend efetivo e registra a decisão no `ExecutionPlan`. Um hint nunca equivale a uma autorização para ignorar licença, capacidade, quota, política, qualidade ou segurança.

### 3.4 Reprodutibilidade verificável

O bundle identifica seed, parâmetros, versões, hashes e opções de determinismo. Reprodutibilidade não significa que todo backend produzirá bits idênticos; significa que a solicitação e o ambiente requerido podem ser reconstruídos e comparados.

### 3.5 Fail closed

Ausência de campo obrigatório, hash divergente, assinatura inválida, slot incompatível, referência cross-tenant, template retirado sem permissão de replay, política não resolvida ou incompatibilidade de versão bloqueiam a compilação ou execução oficial.

## 4. Modelo conceitual

O objeto raiz possui os seguintes grupos:

| Grupo | Responsabilidade |
|---|---|
| identidade | IDs, tenant, organização, projeto, revisão e datas |
| template | referência imutável ao template e ao edit case |
| prompts | prompt do usuário, prompt interno, negative prompt e fragments compilados |
| slots | valores tipados, origem e constraints efetivas |
| inputs | artefatos e papel semântico de cada entrada |
| policy snapshots | decisões de licença, sensibilidade e uso permitido |
| routing hints | preferências e limites para seleção de backend |
| postprocess hints | operações derivadas desejadas, sem executar lógica no bundle |
| quality checks | gates que validarão a saída |
| reproducibility | seed, determinismo e requisitos de runtime |
| inheritance/composition | cadeia de herança e componentes usados na compilação |
| provenance | ator, compilador, source request e correlação |
| integrity | canonicalização, hash e assinatura |
| compatibility | versões mínimas de leitores e contratos |
| extensions | extensões namespaced e não ambíguas |

## 5. Estrutura JSON normativa

A estrutura abaixo é ilustrativa; o JSON Schema é a autoridade mecânica.

```json
{
  "schema_version": "2.0.0",
  "kind": "PROMPT_BUNDLE",
  "prompt_bundle_id": "pb_01JZEXAMPLE000000000000001",
  "revision": 1,
  "tenant_id": "tenant_demo_001",
  "organization_id": "org_demo_001",
  "project_id": "project_demo_001",
  "template_ref": {
    "template_id": "tpl_replace_vegetation_001",
    "template_version": "3.2.0",
    "template_hash": "<sha256>",
    "edit_case_id": "edit_case_landcover_replace_001",
    "edit_case_version": "2.1.0"
  },
  "prompts": {
    "locale": "pt-BR",
    "user_prompt": "Substituir a vegetação selecionada por pavimento.",
    "internal_prompt": "Replace only pixels inside the supplied mask...",
    "negative_prompt": "buildings, vehicles, text, watermark",
    "compiled_fragments": []
  },
  "slots": [],
  "inputs": [],
  "policy_snapshots": [],
  "routing_hints": {},
  "postprocess_hints": [],
  "quality_checks": [],
  "reproducibility": {},
  "inheritance_chain": [],
  "composition": {},
  "provenance": {},
  "compatibility": {},
  "integrity": {}
}
```

### 5.1 Identidade

- `schema_version`: versão SemVer do contrato do bundle.
- `kind`: constante `PROMPT_BUNDLE` para impedir confusão com template ou execution plan.
- `prompt_bundle_id`: identificador globalmente único e opaco.
- `revision`: inteiro positivo. A revisão é monotônica dentro de uma família lógica de bundles, mas não substitui versionamento de schema.
- `tenant_id` e `organization_id`: escopo obrigatório de autorização.
- `project_id`: pode ser nulo apenas quando a operação aprovada não exige projeto.
- `created_at`: timestamp UTC RFC 3339.
- `expires_at`: opcional; quando presente, impede novas execuções após a data, mas não apaga histórico.

IDs não podem conter nomes sensíveis, paths de storage, credenciais ou dados do prompt.

### 5.2 `template_ref`

`template_ref` fixa a origem de compilação:

- `template_id` e `template_version` identificam a versão publicada;
- `template_hash` é o SHA-256 da representação canônica do Template Contract;
- `edit_case_id` e `edit_case_version` identificam o caso de edição;
- `compiler_profile` opcional registra o perfil de compilação, quando mais de um é aprovado;
- `catalog_snapshot_id` opcional referencia o snapshot transacional do Catalog.

O compilador DEVE comparar o hash carregado com o hash da versão de template usada. Divergência é erro `PB_TEMPLATE_HASH_MISMATCH`.

### 5.3 `prompts`

`prompts` separa três superfícies:

- `user_prompt`: texto visível ou originado do usuário;
- `internal_prompt`: instrução compilada, controlada pelo template e enviada ao backend;
- `negative_prompt`: conteúdo a evitar quando a capability suportar essa modalidade;
- `locale`: BCP 47, por exemplo `pt-BR`;
- `compiled_fragments`: sequência ordenada de fragmentos usados para produzir `internal_prompt`.

A separação é obrigatória para auditoria. O backend recebe o conteúdo necessário conforme seu adapter, mas o sistema deve conseguir distinguir intenção do usuário de instruções internas. O `internal_prompt` não pode conter segredo, política privada completa, credencial ou URL assinada.

Cada `compiled_fragment` contém:

- `fragment_id` e `fragment_version`;
- `role`: `SYSTEM`, `CONTEXT`, `INSTRUCTION`, `CONSTRAINT`, `NEGATIVE`, `OUTPUT`;
- `position`: ordem inteira;
- `content_hash`;
- `rendered_text` quando a política permitir auditoria textual;
- `redaction_state`: `CLEAR`, `REDACTED`, `HASH_ONLY`.

Fragments com `HASH_ONLY` são permitidos apenas para conteúdo não necessário à reprodução por consumidores externos. A execução interna deve ter acesso à versão íntegra por referência autorizada.

## 6. Slot Type System

Slots são variáveis declaradas pelo Template Contract e resolvidas durante a compilação. Cada slot possui:

- `name`: identificador `snake_case` estável;
- `slot_type`: tipo normativo;
- `required`: obrigatoriedade declarada;
- `source`: `USER`, `DEFAULT`, `DERIVED`, `POLICY`, `SYSTEM`;
- `value`: valor original aceito;
- `normalized_value`: valor após normalização, quando aplicável;
- `constraints`: limites efetivos;
- `sensitive`: indicação de tratamento especial;
- `include_in_hash`: normalmente `true`;
- `validation_status`: `VALID`, `DEFAULTED`, `COERCED`, `REDACTED`.

Tipos suportados:

| Tipo | Valor | Regras mínimas |
|---|---|---|
| `TEXT` | string | limites de comprimento e sanitização |
| `INTEGER` | integer | min/max inclusivos |
| `NUMBER` | number | min/max e unidade quando aplicável |
| `BOOLEAN` | boolean | sem coerção ambígua de strings |
| `ENUM` | string | valor em conjunto fechado versionado |
| `GEOMETRY` | objeto ou Artifact ID | CRS explícito e geometria válida |
| `MASK_ARTIFACT` | Artifact ID | tipo `MASK`, tenant e grid compatíveis |
| `RASTER_ARTIFACT` | Artifact ID | raster legível pelo backend |
| `VECTOR_ARTIFACT` | Artifact ID | contrato vetorial compatível |
| `REFERENCE_IMAGE_ARTIFACT` | Artifact ID | imagem de referência permitida |
| `CRS` | string | representação normalizada, preferencialmente EPSG/URI |
| `COLOR` | string | `#RRGGBB` ou `#RRGGBBAA` |
| `SEED` | integer | 0 a 2^63-1 |
| `DATETIME` | RFC 3339 | UTC na forma canônica |
| `BBOX` | quatro números | ordem declarada e CRS explícito |
| `JSON_OBJECT` | object | schema de slot obrigatório |

### 6.1 Coerção

Coerção é proibida por padrão. O Template Contract pode permitir coerções explícitas e determinísticas, por exemplo string decimal para número. Conversões dependentes de locale, truthy/falsy implícito, truncamento silencioso ou mudança de CRS sem método registrado são proibidas.

### 6.2 Slots sensíveis

Slots marcados `sensitive=true`:

- não podem aparecer em logs em claro;
- devem usar redaction definida;
- continuam participando do hash por valor canônico ou digest aprovado;
- exigem policy snapshot apropriado;
- não podem ser incluídos em `extensions` para contornar validação.

### 6.3 Geometrias, máscaras e grids

Uma máscara usada para inpainting deve ser compatível com o raster principal em CRS, resolução, transform, width, height e grid alignment, ou deve existir um passo de normalização explícito no futuro `ExecutionPlan`. O Prompt Bundle não executa reprojeção silenciosa.

## 7. Entradas e bindings

`inputs` contém referências imutáveis a artefatos:

```json
{
  "artifact_id": "artifact_source_001",
  "role": "SOURCE_RASTER",
  "artifact_type": "COG",
  "sha256": "<sha256>",
  "binding": "source_image",
  "required": true,
  "expected_media_types": ["image/tiff; application=geotiff; profile=cloud-optimized"],
  "grid_relation": "PRIMARY"
}
```

Papéis normativos incluem `SOURCE_RASTER`, `MASK`, `REFERENCE_IMAGE`, `GUIDANCE_VECTOR`, `CONTROL_IMAGE`, `STYLE_REFERENCE`, `AUXILIARY_RASTER` e `CONTEXT_DOCUMENT`. Novos papéis exigem namespace de extensão ou nova minor version.

O compilador DEVE verificar:

1. artefato existe e está `AVAILABLE`;
2. escopo de tenant e autorização;
3. hash coincide com o registro do Artifact Contract;
4. tipo e media type são compatíveis;
5. política permite uso para inferência;
6. relações de grid são válidas ou declaradas para normalização posterior;
7. nenhum input está `QUARANTINED`, `DELETED` ou expirado.

## 8. Policy snapshots

`policy_snapshots` congela decisões relevantes sem copiar documentos inteiros. Cada item contém:

- `policy_snapshot_id`;
- `policy_type`: `PROVIDER`, `LICENSE`, `SENSITIVITY`, `EXPORT`, `RETENTION`, `SAFETY`;
- `policy_version`;
- `decision`: `ALLOW`, `ALLOW_WITH_CONDITIONS`, `DENY`;
- `conditions` estruturadas;
- `content_hash`;
- `evaluated_at`;
- `evaluator`.

Um bundle com qualquer `decision=DENY` não pode ser executado. `ALLOW_WITH_CONDITIONS` exige que as condições estejam representadas em quality checks, postprocess, publication rules ou ExecutionPlan. O Router não pode remover condições.

## 9. Routing hints

`routing_hints` pode conter:

- `required_capabilities`;
- `preferred_backend_ids`;
- `forbidden_backend_ids`;
- `preferred_model_families`;
- `execution_modes` permitidos;
- `maximum_latency_ms`;
- `maximum_cost_units`;
- `minimum_quality_profile`;
- `required_vram_mb_max` como restrição superior, quando aplicável;
- `allow_fallback`;
- `maximum_fallbacks` de 0 a 3;
- `fallback_policy`: `NONE`, `SAME_MODEL_OTHER_BACKEND`, `SAME_CAPABILITY`, `APPROVED_CHAIN`;
- `data_residency`;
- `determinism_required`.

A lista `preferred_backend_ids` é ordenada, mas não vincula o Router. Um backend preferido que falhe `supports()` é inelegível. Backend experimental não pode ser fallback de produção salvo política explícita e execução experimental.

## 10. Postprocess hints

`postprocess_hints` descreve resultados derivados esperados, por exemplo:

- recorte pela máscara;
- composição alpha;
- geração de COG;
- vetorização de máscara;
- simplificação controlada;
- thumbnail e preview;
- relatório de qualidade;
- marcação de conteúdo sintético.

Cada hint tem `operation`, `required`, `parameters`, `output_role` e `failure_policy`. `failure_policy` pode ser `FAIL_RUN`, `WARN_AND_CONTINUE` ou `OMIT_OPTIONAL_OUTPUT`. Operações que alterem significado do produto oficial devem ser `required=true`.

O bundle não contém código executável, comandos shell, expressões arbitrárias ou paths. Parâmetros são dados validados por schema.

## 11. Quality checks

`quality_checks` lista checks versionados e seus thresholds efetivos. Exemplos:

- `OUTSIDE_MASK_CHANGE_RATIO`;
- `ALPHA_LEAKAGE_RATIO`;
- `SURROUNDING_PRESERVATION_SCORE`;
- `GUIDANCE_CONTAMINATION_SCORE`;
- `FORBIDDEN_OBJECT_DETECTION`;
- `GEOREFERENCE_PRESERVED`;
- `GRID_ALIGNMENT_PRESERVED`;
- `OUTPUT_DIMENSIONS_MATCH`;
- `SYNTHETIC_METADATA_PRESENT`.

Cada check contém:

- `check_id` e `check_version`;
- `severity`: `INFO`, `WARNING`, `BLOCKING`;
- `operator`: `LT`, `LTE`, `GT`, `GTE`, `EQ`, `IN`, `NOT_IN`, `PRESENT`;
- `threshold` ou `expected`;
- `measurement_unit`;
- `on_failure`;
- `profile_hash`.

Checks não são executados durante compilação, mas sua estrutura e aplicabilidade são validadas. O método `AIBackend.validate()` e/ou o Processing Context executará os checks aplicáveis. Publicação oficial exige todos os checks `BLOCKING` aprovados.

## 12. Reprodutibilidade

`reproducibility` inclui:

- `seed`;
- `seed_source`: `USER`, `TEMPLATE`, `SYSTEM_GENERATED`;
- `determinism`: `REQUIRED`, `BEST_EFFORT`, `NOT_REQUIRED`;
- `parameter_snapshot` com valores normalizados;
- `required_runtime_features`;
- `minimum_backend_contract_version`;
- `environment_fingerprint_policy`;
- `allow_backend_parameter_translation`.

Tradução de parâmetros é permitida somente quando o adapter registra a transformação e preserva significado. O `ExecutionPlan` deve guardar parâmetros efetivos do backend. Um parâmetro ignorado silenciosamente é erro.

## 13. Herança

Herança pertence ao Template Contract; o bundle registra o resultado em `inheritance_chain`. A cadeia contém do ancestral mais antigo ao template concreto:

```json
[
  {"template_id": "tpl_base_inpaint", "version": "1.4.0", "hash": "..."},
  {"template_id": "tpl_landcover_replace", "version": "3.2.0", "hash": "..."}
]
```

Regras:

1. somente herança simples é permitida por versão de template;
2. ciclos são proibidos;
3. profundidade máxima padrão é 5;
4. parent version é fixa, nunca `latest`;
5. slots podem ser restringidos pelo filho, mas não relaxados sem major version;
6. policy, sensitivity e quality gates usam regra de maior restrição;
7. remoção de slot herdado obrigatório é breaking change;
8. o bundle registra todos os hashes para auditoria.

Herança não é mecanismo de mixin. Reuso horizontal deve usar composição.

## 14. Composição

`composition` registra fragments, policies, profiles e subtemplates combinados. A ordem de aplicação é determinística:

1. base herdada;
2. components na ordem crescente de `position`;
3. template concreto;
4. overrides autorizados de compilação;
5. valores de slots;
6. normalização final.

Cada componente possui `component_id`, `component_type`, `version`, `hash`, `position` e `merge_strategy`. Estratégias permitidas:

- `APPEND` para listas ordenadas;
- `MERGE_BY_KEY` para objetos com chave estável;
- `REPLACE` somente quando o contrato do campo permitir;
- `MOST_RESTRICTIVE` para política e sensibilidade;
- `ERROR_ON_CONFLICT` como padrão.

`LAST_WRITE_WINS` genérico é proibido. Conflito não resolvido bloqueia compilação.

## 15. Template e compilação

### 15.1 Entrada do compilador

O compilador recebe:

- referência exata do Template Contract;
- versão aprovada do Edit Case Registry;
- slots fornecidos pelo usuário/sistema;
- IDs de artefatos;
- contexto autorizado de tenant/projeto;
- snapshots de políticas;
- opções de compilação permitidas.

### 15.2 Pipeline normativo

1. resolver template e verificar lifecycle;
2. resolver parent e components com versões fixas;
3. validar hashes e compatibilidade;
4. construir o slot schema efetivo;
5. validar, normalizar e redigir slots;
6. validar artefatos e bindings;
7. avaliar políticas e sensibilidade;
8. renderizar fragments com escaping determinístico;
9. produzir prompts compilados;
10. consolidar hints, postprocess e quality checks;
11. calcular representação canônica sem assinatura;
12. calcular `payload_hash`;
13. assinar, quando exigido;
14. persistir como Artifact do tipo `PROMPT_BUNDLE`;
15. emitir evento `PromptBundleCompiled` via outbox.

### 15.3 Determinismo do render

Dado o mesmo template hash, slots normalizados, inputs, policies e compiler version, o texto compilado e o hash devem ser iguais. Datas de criação, IDs aleatórios e assinatura não entram no payload canônico quando definidos como metadados externos; a política exata está em `integrity.covered_fields`.

Templates não podem executar código arbitrário. O mecanismo de render deve oferecer apenas substituição, condicionais declarativas limitadas e loops sobre listas com tamanho máximo. Acesso a filesystem, rede, ambiente, clock e funções não aprovadas é proibido.

## 16. JSON e YAML

### 16.1 JSON como forma canônica

JSON é a forma normativa para hash, assinatura, APIs e persistência. A serialização de hash usa JSON Canonicalization Scheme (`RFC8785-JCS`) ou perfil equivalente explicitamente versionado.

### 16.2 YAML como forma de autoria

YAML é aceito para autoria e revisão humana, desde que:

- seja YAML 1.2;
- não use anchors, aliases, tags customizadas ou merge keys;
- não contenha chaves duplicadas;
- timestamps permaneçam strings, não tipos implícitos;
- números preservem semântica JSON;
- a conversão para JSON seja determinística;
- o documento convertido valide no mesmo JSON Schema.

YAML nunca é assinado diretamente. Ele é convertido para o modelo JSON, normalizado e então canonizado. O arquivo YAML de exemplo deve produzir o mesmo `payload_hash` que seu JSON equivalente quando os campos cobertos forem iguais. O validator recalcula os hashes dos fixtures JSON/YAML e verifica um golden vector em `examples/conformance/prompt-bundle-hash-vector.json`.

## 17. Hash e canonicalização

### 17.1 Algoritmo

A versão 2 exige `SHA-256`. O campo `integrity.hash_algorithm` deve ser `SHA-256` e `payload_hash` deve ter 64 caracteres hexadecimais minúsculos.

### 17.2 Conteúdo coberto

Por padrão, o hash cobre todo o documento exceto:

- `integrity.payload_hash`;
- `integrity.signature`;
- metadados explicitamente listados em `integrity.excluded_fields` e permitidos pelo schema.

Campos como prompts, slots, inputs, template refs, policy snapshots, hints, checks e compatibility devem sempre ser cobertos. A implementação não pode excluir campos arbitrariamente. A lista também cobre `integrity.canonicalization`, `hash_algorithm`, `covered_fields`, `excluded_fields` e `signature_required`, impedindo downgrade por alteração da própria política de hash.

### 17.3 Processo

1. remover campos de integridade auto-referentes;
2. validar que `covered_fields` contém todos os caminhos críticos exigidos pelo schema;
3. reconstruir um objeto JSON nos mesmos caminhos apontados, incluindo a configuração de integridade não autorreferente;
4. normalizar Unicode para NFC;
5. aplicar JCS;
6. calcular SHA-256 dos bytes UTF-8;
7. gravar hex lowercase em `payload_hash`.

Hash de artefato de entrada não substitui o hash do bundle. O primeiro prova os bytes de entrada; o segundo prova a solicitação compilada.

## 18. Assinatura

A assinatura é obrigatória para bundles `SENSITIVE`, `RESTRICTED`, produção oficial ou replay auditável, e opcional para experimentos locais conforme política.

`integrity.signature` contém:

- `format`: `JWS_DETACHED` ou `COSE_SIGN1`;
- `algorithm`: inicialmente `EdDSA` ou `ES256`;
- `key_id` opaco;
- `signed_at`;
- `signature_value` base64url;
- `certificate_chain_ref` opcional;
- `signer_principal_id`;
- `verification_policy_id`.

Chaves privadas nunca entram no bundle. Rotação de chave não invalida historicamente uma assinatura verificável; o sistema mantém metadata de confiança e revogação por período. Assinatura inválida, algoritmo não aprovado, key revogada no instante de assinatura ou hash divergente bloqueiam execução oficial.

## 19. Versionamento

Há quatro eixos independentes:

1. `schema_version`: forma do PromptBundle;
2. `template_version`: conteúdo e interface do template;
3. `edit_case_version`: regras do caso de edição;
4. versões de fragments, checks, policies e compiler.

SemVer é obrigatório:

- **PATCH:** correção editorial ou constraint sem mudança observável de contrato;
- **MINOR:** campo opcional, novo enum negociável, novo check opcional ou extensão compatível;
- **MAJOR:** remoção/renomeação, mudança de tipo, novo campo obrigatório, mudança de canonicalização ou semântica.

O bundle nunca referencia `latest`, ranges abertos ou branches. Todas as versões usadas na compilação são fixas.

## 20. Backward compatibility

### 20.1 Leitores

Um leitor v2 deve:

- aceitar documentos v2.x compatíveis;
- rejeitar major desconhecida por padrão;
- ignorar apenas extensões namespaced declaradas como opcionais;
- preservar campos desconhecidos somente em round-trip de proxy, sem interpretá-los;
- não executar bundle que não compreende integralmente.

### 20.2 Migração de v1 para v2

A migração v1→v2 é explícita e produz novo ID/hash. Mapeamento mínimo:

| v1 | v2 |
|---|---|
| `template_id`, `template_version`, `edit_case_id` | `template_ref` |
| `compiled_prompt`, `negative_prompt` | `prompts.internal_prompt`, `prompts.negative_prompt` |
| `input_artifact_ids` | `inputs[]` com role/binding resolvidos |
| `policy_snapshot_ids` | `policy_snapshots[]` completos |
| `quality_gate_ids` | `quality_checks[]` versionados |
| `content_hash` | `integrity.payload_hash` |
| `sensitivity` | `provenance.sensitivity` e policy snapshot |

A migração não pode inventar `template_hash`, role de input ou policy decision. Quando esses dados não puderem ser reconstruídos, o bundle legado fica `LEGACY_NON_REPLAYABLE` e serve apenas para auditoria.

### 20.3 Compatibility declaration

`compatibility` declara:

- `minimum_reader_version`;
- `minimum_compiler_version`;
- `minimum_backend_contract_version`;
- `compatible_template_major`;
- `legacy_source_version` quando migrado;
- `deprecated_fields_used`;
- `forward_compatibility_mode`: `STRICT` ou `EXTENSIONS_ONLY`.

## 21. Validação em camadas

### 21.1 Estrutural

JSON Schema Draft 2020-12, formatos, enums, tipos, padrões e `additionalProperties=false` nos objetos normativos.

### 21.2 Semântica

- IDs e referências coerentes;
- slots únicos e declarados;
- required slots presentes;
- input bindings únicos;
- `maximum_fallbacks=0` quando `allow_fallback=false`;
- checks e postprocess sem outputs duplicados;
- timestamps coerentes;
- ausência de ciclos na cadeia de herança/composição.

### 21.3 Referencial

- template/edit case existem nas versões indicadas;
- artifacts existem, hashes coincidem e estão disponíveis;
- policies e checks existem e estão aprovados;
- principal possui acesso ao tenant/projeto.

### 21.4 Política

- fonte permite inferência e derivativo;
- sensibilidade permite backend e residência de dados;
- export/publicação condicionada;
- retenção e auditoria definidas.

### 21.5 Operacional

- existe ao menos um backend que retorna `supported=true`;
- tamanho, dtype, pixels, modalidades e recursos estão dentro de limites;
- quality profile pode ser executado;
- timeout e custo cabem no budget.

### 21.6 Integridade

- JCS e hash conferem;
- assinatura válida quando exigida;
- key/policy de verificação válidas;
- nenhum campo coberto foi alterado.

## 22. Erros normativos

| Código | Condição | Retry |
|---|---|---|
| `PB_SCHEMA_INVALID` | falha no schema | não |
| `PB_UNSUPPORTED_VERSION` | major não suportada | não |
| `PB_TEMPLATE_NOT_ELIGIBLE` | lifecycle/policy bloqueia template | não |
| `PB_TEMPLATE_HASH_MISMATCH` | hash do template diverge | não |
| `PB_SLOT_MISSING` | slot obrigatório ausente | não |
| `PB_SLOT_TYPE_INVALID` | tipo/constraint inválido | não |
| `PB_INPUT_NOT_AVAILABLE` | artefato indisponível | depende |
| `PB_INPUT_HASH_MISMATCH` | hash diverge | não |
| `PB_CROSS_TENANT_REFERENCE` | referência fora do tenant | não |
| `PB_POLICY_DENIED` | policy negou uso | não |
| `PB_COMPOSITION_CONFLICT` | conflito de merge | não |
| `PB_HASH_INVALID` | payload hash inválido | não |
| `PB_SIGNATURE_INVALID` | assinatura inválida | não |
| `PB_NO_ELIGIBLE_BACKEND` | nenhum backend suporta | depende de capacidade |
| `PB_EXPIRED` | bundle expirou | não; recompilar |

## 23. Segurança e privacidade

- prompts e slots devem ser classificados e redigidos em logs;
- extensões não podem carregar segredo;
- conteúdo do usuário deve ser tratado como dado, não como instrução de sistema do compilador;
- renderização deve prevenir template injection;
- URLs de storage devem ser referências opacas, não signed URLs persistentes;
- bundles restritos devem ser criptografados at rest conforme ADR-061;
- auditoria registra hash e IDs, evitando conteúdo desnecessário;
- exclusão de projeto não remove bundles sob legal hold.

## 24. Persistência e eventos

O bundle compilado deve ser registrado como Artifact imutável do tipo `PROMPT_BUNDLE`, com `media_type=application/vnd.geosaas.prompt-bundle+json`. O registro contém lineage para template snapshot, inputs e request de origem.

Eventos mínimos:

- `PromptBundleCompiled`;
- `PromptBundleSigned`;
- `PromptBundleRejected`;
- `PromptBundleRevoked`;
- `PromptBundleMigrated`.

Eventos não carregam o prompt completo; carregam IDs, versão, hash, tenant, correlation e razão sanitizada.

## 25. Revogação e replay

Revogação não altera o bundle. Um registro separado marca `revoked_at`, `reason_code`, `revoked_by` e escopo. Revogação pode impedir novas execuções, mas não apaga histórico.

Replay exige:

1. bundle não revogado para replay;
2. assinatura/hash válidos;
3. inputs ainda disponíveis ou restauráveis;
4. backend/model manifest permitido;
5. política de replay aceita;
6. nova execução e novo ExecutionPlan, nunca reutilização do estado anterior.

## 26. Extensões

`extensions` é um objeto cujas chaves seguem URI reversa ou namespace estável, por exemplo `br.mil.eb.dgeo:terrain_constraints`. Extensões:

- não podem redefinir campo normativo;
- não podem enfraquecer policy/check;
- devem declarar `required_for_execution`;
- devem possuir schema URI e versão;
- quando obrigatórias e desconhecidas, tornam o bundle inexequível.

## 27. Conformance profile

Uma implementação `PromptBundle v2 Conformant` deve demonstrar:

- validação do schema e fixtures;
- compilação determinística de JSON e YAML equivalentes;
- hash JCS correto;
- assinatura e verificação em perfil de produção;
- rejeição de cross-tenant e hash divergente;
- detecção de conflito de composição e ciclo;
- migração v1→v2 sem invenção de dados;
- round-trip sem perda de extensões opcionais;
- integração com AI Router por contrato, não por tipos específicos de Qwen, LaMa, SAM ou ControlNet.

## 28. Checklist de implementação

- [ ] parser JSON/YAML seguro;
- [ ] Pydantic/model equivalente derivado do schema;
- [ ] compiler sem acesso arbitrário a rede/filesystem;
- [ ] canonicalização e hash testados com golden vectors;
- [ ] assinatura detached;
- [ ] validator referencial e de policy;
- [ ] registry de versões/migrações;
- [ ] Artifact registration e outbox;
- [ ] métricas de compilação, rejeição e incompatibilidade;
- [ ] logs redigidos;
- [ ] testes de mutação, property-based e fixtures inválidos;
- [ ] documentação de rollback.

## 29. Decisões explícitas

1. JSON é canônico; YAML é superfície de autoria.
2. Bundle é compilado e imutável, não um template editável.
3. Hash cobre a intenção efetiva e precede assinatura.
4. Herança é simples; composição resolve reuso horizontal.
5. Hints não substituem decisão do Router.
6. Políticas são snapshots verificáveis.
7. Compatibilidade é declarada e testada; major desconhecida falha fechada.
8. Backends específicos permanecem atrás de `AIBackend`.
9. Execução oficial exige lineage e Artifact Contract.
10. Qualquer mudança observável cria nova versão ou novo bundle.
