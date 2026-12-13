# AI Backend Contract v2.1

- **Status:** `APPROVED — PHASE E`
- **Versão normativa:** `2.1.0`
- **Owner semântico:** Bounded Context `AI`
- **Descriptor Schema:** [`schemas/ai-backend.schema.json`](schemas/ai-backend.schema.json)
- **Invocation Schema:** [`schemas/ai-backend-invocation.schema.json`](schemas/ai-backend-invocation.schema.json)
- **Persistence Binding (FOUND-0037):** [`found_0037_materializar_ai_backend_contract.json`](found_0037_materializar_ai_backend_contract.json) — wrapper que reusa por `$ref` o descriptor e o wire; adiciona só binding de Artifact, lineage e outbox metadata-only; `PlannerResult.v1` é referenciado por `contract_ref` nominal e `VISUAL_CONTEXT_REQUIRED` é apenas código de motivo.
- **Reference Protocol:** [`reference/ai_backend_protocol.py`](reference/ai_backend_protocol.py)
- **ADRs:** ADR-028, ADR-029, ADR-030, ADR-031, ADR-033, ADR-035, ADR-070 e ADR-081
- **Issues:** FOUND-0037, FOUND-0038, FOUND-0039, FOUND-0040, GEO-0105, GEO-1001, GEO-1002 e GEO-1004

## 1. Objetivo

Planning e pixel execution são estágios independentes do mesmo boundary. Um
planner recebe pedido e contexto estruturado, publica somente
`PlannerResult.v1` validado e nunca pixels. O backend concreto é resolvido por
capability/manifest. O Kimi K3 oficial é multimodal; o adapter planejado para
`kimi-k3-in-c` é textual/local e não recebe imagem. Referência visual ausente
produz `VISUAL_CONTEXT_REQUIRED`, e saída livre é não confiável até validar.

`AIBackend` é o contrato uniforme entre AI Router/Inference Engine e qualquer implementação de capacidade de IA. Cada adapter `MODEL` implementa exatamente estas operações públicas:

```text
supports()
estimate()
execute()
validate()
publish()
```

Operações auxiliares podem existir internamente, mas não podem ser chamadas pelo Router como extensão ad hoc. A interface é assíncrona, cancelável, idempotente quando aplicável e baseada em envelopes versionados.

### 1.1 Catálogo de descritores

Cada registro v2.1 declara `backend_id`, `adapter_version` semântica, `backend_kind`, `supported_operations` e `supported_modalities`. A tabela lista as capacidades mínimas dos IDs reservados pelo catálogo.

| `backend_id` | `backend_kind` | Operação de capability | Modalidades |
|---|---|---|---|
| `ImageEditBackend` | `MODEL` | `image.edit.v1` | `RASTER` |
| `SegmentationBackend` | `MODEL` | `mask.segment.v1` | `RASTER`, `MASK` |
| `AnalysisBackend` | `MODEL` | `edit.intent.interpret.v1` | `TEXT`, `STRUCTURED_CONTEXT` |
| `VectorizationBackend` | `MODEL` | `vector.vectorize.v1` | `RASTER`, `VECTOR` |
| `RasterRepository` | `DATA` | — | `RASTER` |
| `TileProvider` | `DATA` | — | `RASTER` |

Descritores `MODEL` declaram um vínculo por método, com efeitos, idempotência e timeout. Os dois descritores `DATA` são declarações geoespaciais com `interface_methods`, `method_contracts` e `supported_operations` vazios. Suas referências de raster, tiles e artefatos preservam CRS, transform, bounds e nodata conforme os contratos publicados de referência geoespacial e Artifact. O roteamento de inferência aceita apenas `MODEL` e resolve capabilities por operação e autorização antes de selecionar o binding.

Descritores e mensagens históricos v2.0 continuam aceitos no formato publicado. O discriminador explícito e os nomes de operação do Capability Registry em `supports()` e `estimate()` pertencem à v2.1.

## 2. Fronteiras

O backend:

- traduz contratos canônicos para parâmetros específicos do modelo;
- verifica suporte real;
- estima recursos e tempo;
- executa inferência;
- valida outputs técnicos específicos;
- publica outputs por meio do Artifact publisher fornecido.

O backend não:

- escolhe a si próprio;
- consulta UI ou banco de outro contexto;
- decide autorização, licença ou política global;
- cria paths de storage arbitrários;
- retorna bytes como produto oficial sem registro;
- altera PromptBundle ou ExecutionPlan;
- implementa fallback externo;
- marca output como aprovado sem quality gates.

## 3. Envelope comum

Toda chamada inclui:

- `contract_version`;
- `request_id`, `correlation_id`, `tenant_id`;
- `backend_id`, `adapter_version`;
- `prompt_bundle_ref` e/ou `execution_plan_ref`;
- `deadline`;
- `idempotency_key` obrigatória e propagada em `execute()`;
- `cancellation_token_ref` opaco;
- `trace_context` sanitizado.

O servidor deriva o `tenant_id` opaco do principal e resolve cada referência de recurso dentro do mesmo tenant antes do binding. O payload carrega apenas referências autorizadas e dados validados conforme o contrato de cada método. Papéis, ACLs, chaves de API, tokens de autenticação e URLs assinadas ou bearer ficam fora dos envelopes. Parâmetros do modelo são derivados de contratos validados e não podem instruir execução de comandos. Deadline e cancelamento usam a mesma fronteira de tenant e impedem promoção de saídas parciais.

Toda resposta inclui:

- `status`;
- `backend_id`, `adapter_version`, `model_manifest_id`;
- `diagnostics` estruturados;
- `warnings`;
- `started_at`, `completed_at` quando aplicável;
- `error` normalizado quando falha.

### 3.1 Wire contract executável

O descriptor informa capacidades estáticas; ele não substitui o contrato de cada chamada. O schema `ai-backend-invocation.schema.json` discrimina dez mensagens normativas: request e response para cada um dos cinco métodos. Cada mensagem fecha propriedades desconhecidas, valida envelope comum, método, timestamps, idempotência, erro normalizado e payload específico.

A suíte de cenários em `examples/scenarios/` contém exatamente:

- `supports-request/response`;
- `estimate-request/response`;
- `execute-request/response`;
- `validate-request/response`;
- `publish-request/response`.

Todos os cenários devem validar no mesmo schema. Uma implementação não está conforme apenas por satisfazer o `Protocol` Python: ela deve passar os wire fixtures, os negative mutations e os testes de idempotência/side effects.

## 4. `supports()`

### 4.1 Propósito

Determina se o backend **pode** executar a solicitação sob o descriptor, capability manifest, model manifest, inputs e limites atuais. Não reserva capacidade e não executa inferência.

### 4.2 Entrada

- operação e modalities;
- resumo validado do PromptBundle;
- artifact metadata, nunca bytes integrais;
- requisitos de qualidade/determinismo;
- constraints de residência, dtype, pixels, bandas e VRAM;
- backend/model candidate.

### 4.3 Saída

- `supported: boolean`;
- `reason_codes`;
- `matched_capabilities`;
- `required_preprocessing`;
- `unsupported_constraints`;
- `confidence` opcional para detecção de compatibilidade, não de qualidade;
- `descriptor_fingerprint`.

### 4.4 Invariantes

- deve ser side-effect free;
- deve ser rápida e cacheável pelo fingerprint apropriado;
- `supported=true` só quando todos os requisitos bloqueantes são atendidos;
- ausência de capability é `false`, não fallback silencioso;
- não pode depender de disponibilidade momentânea de fila; isso pertence a `estimate()`/admission control.

## 5. `estimate()`

### 5.1 Propósito

Produz uma estimativa auditável de recursos antes da admissão.

### 5.2 Entrada

Tudo que foi usado em `supports()`, mais:

- prioridade e deadline;
- tamanho efetivo após preprocessing;
- batch/patch plan proposto;
- quota e budget permitidos;
- snapshot de telemetria elegível.

### 5.3 Saída

- `eligible`;
- `estimated_latency_ms` com intervalo;
- `estimated_queue_ms`;
- `estimated_vram_mb`;
- `estimated_ram_mb`;
- `estimated_cpu_seconds` e `gpu_seconds`;
- `estimated_cost_units`;
- `estimated_output_bytes`;
- `confidence` e `estimation_model_version`;
- `admission_recommendation`: `ACCEPT`, `DEFER`, `REJECT`;
- `expires_at` da estimativa.

### 5.4 Invariantes

Estimativa não é garantia. Ela deve ser conservadora, versionada e comparável com o uso real. O Router registra desvio. `eligible=false` impede `execute()`. Um backend não pode retornar custo zero por ausência de telemetria; deve usar `unknown`/intervalo e reason code.

## 6. `execute()`

### 6.1 Propósito

Executa exatamente o `ExecutionPlan` imutável e produz outputs staged mais diagnóstico.

### 6.2 Entrada

- ExecutionPlan assinado/hash validado;
- PromptBundle verificado;
- Artifact refs autorizados;
- parâmetros efetivos do backend;
- workspace temporário isolado;
- publisher/staging port;
- deadline, cancellation e attempt metadata.

### 6.3 Saída

- `execution_status`: `SUCCEEDED`, `FAILED`, `CANCELLED`, `TIMED_OUT`;
- `staged_outputs` com artifact candidate refs;
- `metrics` de uso real;
- `effective_parameters` após tradução;
- `model_manifest_id` e checkpoint hash;
- `reproducibility_fingerprint`;
- `diagnostic_artifact_ids`;
- `completion_disposition`.

### 6.4 Invariantes

- não pode alterar source artifacts;
- todos os arquivos são escritos em workspace/port autorizado;
- parâmetros ignorados ou alterados devem ser reportados;
- cancellation é cooperativa e checada entre fases seguras;
- retries usam attempt number e idempotency; outputs parciais não são promovidos;
- timeout encerra trabalho e quarentena resíduos;
- sucesso técnico não equivale a publicação.

## 7. `validate()`

### 7.1 Propósito

Valida outputs staged contra contrato técnico do backend e checks delegados. É separada de `execute()` para permitir validação independente, revalidação e backends que produzem múltiplos artefatos.

### 7.2 Entrada

- PromptBundle e ExecutionPlan;
- staged output refs;
- quality checks aplicáveis;
- artifact metadata;
- baseline/fixtures opcionais.

### 7.3 Saída

- `valid`;
- `check_results` com medida, threshold, status e evidence;
- `blocking_failures`;
- `warnings`;
- `recommended_disposition`: `PUBLISH`, `QUARANTINE`, `RETRY`, `REJECT`;
- `validation_report_artifact_id` staged.

### 7.4 Invariantes

- output inválido nunca é publicado como oficial;
- checks desconhecidos obrigatórios causam falha fechada;
- validação deve ser repetível para mesmos bytes e profile;
- backend não pode reduzir severity definida no PromptBundle;
- validação geoespacial preserva CRS, grid, bounds e metadata quando exigidos.

## 8. `publish()`

### 8.1 Propósito

Promove outputs já validados para Artifacts oficiais via operação transacional e idempotente. `publish()` não é upload genérico; é commit de produto.

### 8.2 Entrada

- validação aprovada;
- staged artifacts e hashes;
- output profile;
- lineage completo;
- retention/publication policy;
- compare-and-set token;
- idempotency key.

### 8.3 Saída

- `published: boolean`;
- official `artifact_ids`;
- `publication_manifest_artifact_id`;
- `superseded_artifact_ids` quando permitido;
- `catalog_refs` opcionais;
- `audit_event_id`.

### 8.4 Invariantes

- deve ser idempotente;
- usa compare-and-set para evitar dupla promoção;
- registra hashes e lineage;
- não sobrescreve Artifact existente;
- falha parcial executa compensação e não deixa produto ambíguo;
- signed URLs não são persistidas como identidade;
- publicação respeita synthetic status e metadata obrigatória.

## 9. Descriptor do backend

Cada adapter publica um descriptor versionado com:

- `backend_id`, `adapter_version`, `provider`, `execution_mode`;
- `interface_methods` contendo exatamente os cinco métodos;
- `capability_manifest_ids` e `model_manifest_ids`;
- versões de input/output suportadas;
- resource, timeout e concurrency profiles;
- health endpoints/ports abstratos;
- error taxonomy mapping;
- cancellation/idempotency support;
- security and data residency;
- production status e feature flag;
- descriptor hash e assinatura.

A presença de `Qwen`, `LaMa`, `SAM` ou `ControlNet` é metadata de modelo/capability, não ramificação do código de domínio.

## 10. Erros

Categorias normativas:

- `UNSUPPORTED` — não retry;
- `INVALID_REQUEST` — não retry;
- `POLICY_DENIED` — não retry;
- `RESOURCE_EXHAUSTED` — retry/defer condicionado;
- `DEPENDENCY_UNAVAILABLE` — retry com backoff;
- `MODEL_LOAD_FAILED` — retry limitado/quarentena;
- `INFERENCE_FAILED` — depende do reason code;
- `OUTPUT_INVALID` — retry apenas com plano diferente aprovado;
- `CANCELLED` — não retry automático;
- `TIMED_OUT` — retry condicionado;
- `INTERNAL_ERROR` — retry limitado e incidente.

O adapter mapeia erros específicos para essa taxonomia e anexa `backend_error_code` sanitizado. Stack trace e prompt sensível não atravessam contrato público.

## 11. Idempotência, retry e fallback

- `supports()` e `estimate()` são naturalmente idempotentes para mesmo fingerprint e snapshot.
- `execute()` usa `operation_fingerprint + attempt_number`; retry nunca promove output anterior parcial.
- `validate()` é idempotente por output hashes + profile hash.
- `publish()` é idempotente por publication key e compare-and-set.
- fallback é decisão do Router; backend não chama outro backend.
- `maximum_fallbacks` vem do PromptBundle/ExecutionPlan.

## 12. Cancelamento e progresso

O backend emite progresso estruturado por fases, sem prometer percentual falso. Fases sugeridas: `PREPARING`, `LOADING_MODEL`, `PREPROCESSING`, `INFERENCE`, `POSTPROCESSING`, `VALIDATING`, `STAGING`.

Cancelamento:

- é cooperativo;
- deve ser observado em pontos seguros;
- não interrompe commit transacional no meio;
- resulta em cleanup/quarantine;
- registra `CANCEL_REQUESTED` e `CANCELLED` no Processing Context.

## 13. Segurança

- isolamento por tenant e workspace;
- nenhuma credencial no payload;
- modelo/checkpoint por hash e allowlist;
- loading de código remoto desabilitado por padrão;
- egress controlado;
- limites de arquivo e decompression bomb;
- sanitização de metadata;
- supply-chain attestation;
- logs sem prompts/inputs sensíveis em claro;
- remote backend somente com residência e transport policy aprovadas.

## 14. Compatibilidade

Backends declaram ranges SemVer para PromptBundle, ExecutionPlan e Artifact Contract. Major desconhecida é rejeitada. Adapters podem suportar duas majors durante migração, mas a tradução deve ser explícita e testada.

Mudança de assinatura de método, semântica de status, forma de erro ou regra de publicação exige major do AI Backend Contract. Novo campo opcional ou capability negociável pode ser minor.

Migração v1→v2 adiciona as operações explícitas, envelopes, estimate/validate/publish e separa descriptor de execução. Um adapter v1 pode ser encapsulado por shim temporário, mas não recebe status `PRODUCTION` até demonstrar todos os métodos e invariantes.

## 15. Conformance tests

Cada backend deve passar o mesmo harness:

1. descriptor/schema;
2. `supports()` true/false por capability e limites;
3. estimate conservadora e expiração;
4. execute com fixture, seed, cancelamento e timeout;
5. validate com output válido e corrompido;
6. publish idempotente e compare-and-set;
7. hash/lineage de artifacts;
8. error mapping;
9. cross-tenant denial;
10. resource cleanup;
11. retry sem duplicação;
12. logs redigidos.

O backend só pode ser `PRODUCTION` após benchmark, license, model manifest, capability manifest, conformance e operational readiness aprovados.

## 16. Observabilidade e accounting

Cada método produz métricas com baixa cardinalidade e traces correlacionados por request, operation e attempt. `execute()` registra tempo de carregamento, preprocessing, inferência, postprocessing e staging; `validate()` registra duração por check; `publish()` registra latência de commit e conflitos compare-and-set. Uso real de CPU, GPU, VRAM, RAM, bytes e cost units é comparado à estimativa sem expor conteúdo sensível. Métricas não podem usar tenant, prompt, arquivo ou artifact ID como label não controlada. Diagnósticos detalhados são artifacts protegidos e sujeitos a retenção. Desvios recorrentes de estimate, falhas de modelo, OOM, timeout, cancelamento e output inválido alimentam readiness e podem bloquear automaticamente o descriptor, mas a decisão de roteamento continua pertencendo ao Router.

## 17. Adapter `QwenImageEditBackend` (GEO-1202@1.9, `EXPERIMENTAL`)

Implementação em `contexts/ai/adapters/geo_1202_qwen_image_edit_backend.py` do port `AIBackend`: `backend_id=ImageEditBackend`, capability `image.edit.v1`, modalidade `RASTER`. Inferência real via `diffusers.QwenImageEditPlusPipeline` (`Qwen/Qwen-Image-Edit-2511`), carregada pelo `ModelManager` (GEO-1007); o adapter não baixa, não faz cache nem verifica hash. Não existe backend mock: o fake de pipeline existe só dentro dos testes.

**Entrada de `execute()`** (`idempotency_key` obrigatória): `patch` (HxWx3 `uint8`), `mask` (HxW, mesmas dimensões do patch) e `prompt_bundle.prompts.{internal_prompt,negative_prompt}` do PromptBundle verificado.

**Saída `OK`:** `image` (dimensões do patch), `mask`, `overlay{mode=REVERSIBLE_OVERLAY, base_sha256}`, `dimensions`, `backend_id`, `model_version`, `variant`, `device`, `latency_ms`. A composição é `where(mask, editado, base)`: pixels fora da máscara são idênticos à base, a base nunca é alterada, e o editado é reamostrado (vizinho mais próximo) para o patch; dimensões patch × máscara divergentes são rejeitadas, nunca reamostradas.

| `reason_code` | Causa |
|---|---|
| `INVALID_REQUEST` | `idempotency_key` ausente, patch/máscara/prompt malformados ou dimensões divergentes |
| `VISUAL_CONTEXT_REQUIRED` | payload sem patch ou sem máscara |
| `DEPENDENCY_UNAVAILABLE` | torch, diffusers, CUDA, checkpoint ou variante sem loader ausentes |
| `POLICY_DENIED` | `execution_eligible=false`, device `None`, hash não verificado/divergente |
| `RESOURCE_EXHAUSTED` | OOM na carga ou na inferência |
| `MODEL_LOAD_FAILED` / `INFERENCE_FAILED` | falha de carga / exceção em `__call__` (sem prompt nem stack na resposta) |
| `OUTPUT_INVALID` | saída malformada ou pixels fora da máscara alterados |

`publish()` só responde `OK` com imagem válida e `model_version` e `backend_id` não vazios (lineage para o RouterAudit, GEO-1004).

**Memória (8 GB VRAM, RTX 4060 Laptop).** `QwenMemoryConfig` (construtor ou `GEO_QWEN_VARIANT`, `GEO_QWEN_ENCODER_OFFLOAD`, `GEO_QWEN_VAE_OFFLOAD`, `GEO_QWEN_STEPS`, `GEO_QWEN_CFG`, `GEO_QWEN_SEED`); padrão `fp8` + offload de CPU. Variantes carregáveis: `bf16` e `fp8` (casting em camadas do transformer). `gguf_q4` e `gguf_q2k` são só estimadas: GGUF (formato llama.cpp) não é nativo do diffusers e o loader não está ligado, então falham com `DEPENDENCY_UNAVAILABLE` até haver evidência de smoke. `estimate()` devolve VRAM (ESTIMATIVA do GEO-1201) e latência (placeholder conservador, não medido) por variante sem carregar o modelo. Nada é fixado para 24 GB.

**Checkpoint.** Premissa: o checkpoint é um único arquivo (zip/tar) do diretório diffusers. O manifest permanece `checkpoint_hash=null`, `checkpoint_hash_attestation=UNVERIFIED`, `execution_eligible=false`, `EXPERIMENTAL` (`PENDING_CHECKPOINT_PIN`); o pin do SHA-256 só ocorre após o smoke real.

**Roteiro do smoke (Windows/PowerShell, fora de CI e do sandbox).**

1. Instalar no ambiente alvo `torch` (CUDA 12.8), `diffusers`, `transformers`, `accelerate`, `safetensors` e `pillow` (opcional: `psutil`).
2. Empacotar o diretório diffusers de `Qwen/Qwen-Image-Edit-2511` em um `.zip`.
3. `$env:PYTHONPATH = "."` e `uv run python scripts/smoke/geo_1202_qwen_smoke.py --checkpoint D:\models\qwen-edit.zip` (variante via `$env:GEO_QWEN_VARIANT`).
4. O script gera um manifest LOCAL com `execution_eligible=true` e o SHA-256 do arquivo (caminho real do ModelManager), imprime latência, pico de VRAM (`torch.cuda.max_memory_allocated`), pico de RAM e dimensões, e grava `report.json` em `.smoke-output/geo-1202/` (git-ignored).
5. Anexar o relatório como evidência externa; só então fixar revisão e SHA-256 no manifest público.

## 18. Adapter `KimiK3InCBackend` (GEO-1003@1.9, parte 8a, `EXPERIMENTAL`)

Implementação em `contexts/ai/adapters/kimi_k3_in_c.py` do port `AIBackend`.
O papel de catálogo é `backend_id=AnalysisBackend` e o manifest de capability
é `cap_kimi_k3_planner_v1`. As operações são `edit.intent.interpret.v1`,
`edit.plan.generate.v1`, `mask.plan.generate.v1` e `prompt.plan.generate.v1`,
com modalidades `TEXT` e `STRUCTURED_CONTEXT`.

**Entrada de `execute()`** (`idempotency_key` obrigatória). O payload contém
`operation`, `request` (pedido textual), `structured_context` (metadados
visuais autorizados) e `selection` (objeto opcional para seleção/AOI). A chamada
aceita dados JSON de texto e contexto, com o prompt serializado limitado a
32 KiB. A seleção pode incluir referências e descrições textuais.

**Saída `OK`.** O payload contém `planner_result`, uma instância imutável
validada pelo [schema PlannerResult.v1](schemas/planner-result.schema.json).
`to_record()` produz o objeto JSON correspondente. A provenance identifica
`backend_kimi_k3_c`, `model_kimi_k3_c_117e9d29` e o `request_id` da invocação.
`READY` exige alvos. `VISUAL_CONTEXT_REQUIRED` e `REJECTED` admitem
`intent.targets=[]`. Um resultado válido com status `VISUAL_CONTEXT_REQUIRED`
carrega também esse `reason_code`. O caminho direto é responsabilidade da
integração da parte 8b. Um resultado que declara `fallback_used=true` precisa
de `fallback_reason` não vazio e pelo menos um warning.

| `reason_code` | Causa |
|---|---|
| `UNSUPPORTED` | Operação fora das capabilities do planner |
| `INVALID_REQUEST` | Envelope local ou pedido inválido, campos desconhecidos ou dados fora do formato JSON |
| `VISUAL_CONTEXT_REQUIRED` | Contexto estruturado ausente ou referência visual não resolvida |
| `DEPENDENCY_UNAVAILABLE` | Binário, diretórios locais ou acesso de execução indisponíveis |
| `INFERENCE_FAILED` | Processo terminou com erro ou houve falha de E/S local |
| `RESOURCE_EXHAUSTED` | Prompt ou volume de diagnósticos excede o limite |
| `TIMED_OUT` | Deadline atingido, com encerramento do grupo e descarte de arquivos temporários |
| `OUTPUT_INVALID` | Saída ausente, excedente, incompleta, fora do schema ou com provenance divergente |

`supports()` verifica operação e modalidades. `estimate()` informa o limite de
tempo configurado. `validate()` confere o schema e a provenance.
`publish()` entrega o resultado validado em memória para o chamador.

**Roteiro de smoke (Linux, fora de CI e do sandbox).**

1. Em ambiente controlado, provisionar o binário local da revisão indicada no
   ADR-081, o checkpoint verificado, tokenizer e trunk empacotado. Manter o
   manifest público `EXPERIMENTAL` e inelegível para execução no produto.
2. Instanciar `LocalKimiRuntime` com os paths absolutos do binário, modelo e
   trunk. Passá-lo ao `KimiK3InCBackend` com o timeout do ensaio.
3. Executar com um pedido sintético, seleção e contexto estruturado. O runtime
   usa `--prompt-file` temporário privado e extrai `generated_text` do relatório
   `--out`. Registrar status, versão, provenance, latência e consumo de
   recursos. Repetir com contexto ausente e deadline curto para verificar a
   taxonomia e o cleanup.
4. Anexar os resultados reais ao evidence bundle para revisão. A promoção
   depende de pin do checkpoint e benchmark nas seis dimensões de KIMI-NFR-01.
