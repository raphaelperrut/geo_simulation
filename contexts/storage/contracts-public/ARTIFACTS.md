# Artifact Contract v2.1

- **Status:** `APPROVED — PHASE E`
- **Versão normativa:** `2.1.0`
- **Owner semântico:** Bounded Context `Storage`
- **JSON Schema:** [`schemas/artifact.schema.json`](schemas/artifact.schema.json)
- **ADRs:** ADR-003, ADR-020, ADR-021, ADR-022, ADR-023, ADR-071, ADR-075, ADR-076 e ADR-082
- **Issues:** FOUND-0024, FOUND-0025, FOUND-0026, FOUND-0027, GEO-0903 e GEO-2304

## 1. Propósito

O Artifact Contract é o envelope canônico para todo arquivo, objeto lógico ou pacote produzido, recebido ou publicado pelo GeoSaaS. Ele define identidade, storage reference, formato, integridade, metadata geoespacial, lineage, lifecycle, retenção, classificação e perfil específico para COG, GeoTIFF, Mask, Vector, Audit, Report, Thumbnail e Preview.

Nenhum contexto cria uma estrutura paralela de arquivo oficial. Contextos produzem candidate artifacts; Storage registra e governa bytes/metadata. Um artifact é imutável. Correção, conversão ou substituição cria novo `artifact_id` e relação de lineage.

## 2. Envelope comum

Campos mínimos:

- identidade e scope: `artifact_id`, tenant, organization, project;
- correlação: workflow/run/job/operation;
- `artifact_type`, `role`, `media_type`, `format_profile`;
- storage: URI opaca, object version, size;
- integrity: SHA-256, optional chunk hashes/signature;
- lifecycle e retention;
- synthetic status e classification;
- classe explícita de provenance do conteúdo e attestation sintética quando aplicável;
- lineage relations;
- creator/timestamps;
- metadata schema version;
- geospatial reference quando aplicável;
- type-specific profile;
- validation status/evidence.

Storage URIs aceitas são server-generated (`s3://`, `minio://`, ou URI interna aprovada). URLs HTTPS assinadas são meios temporários de acesso, não identidade persistente.

## 3. Tipos normativos

### 3.1 COG

`artifact_type=COG` representa Cloud Optimized GeoTIFF oficial ou derivado.

Requisitos:

- GeoTIFF válido, tiled;
- internal overviews conforme tamanho/profile;
- layout byte-range friendly;
- CRS, transform, bounds, width, height, bands e dtype;
- nodata/alpha policy explícita;
- compression profile aprovado;
- validation por leitor independente e COG check;
- media type `image/tiff; application=geotiff; profile=cloud-optimized`;
- geospatial reference obrigatória.

COG é formato raster canônico de publicação. Um GeoTIFF não otimizado pode existir em ingestão/processamento, mas não deve ser publicado como COG sem validação.

### 3.2 GeoTIFF

`artifact_type=GEOTIFF` representa raster georreferenciado TIFF não necessariamente cloud optimized. Deve possuir geospatial reference e profile com tiling/compression/overview. Pode ser source, intermediate ou export específico. Publicação web em larga escala prefere COG.

### 3.3 Mask

`artifact_type=MASK` representa máscara raster ou vetorial sem ambiguidade de semântica. O profile declara:

- representation: `RASTER_BINARY`, `RASTER_LABEL`, `RASTER_ALPHA`, `VECTOR_POLYGON`;
- foreground/background values;
- label map para multiclass;
- grid relation ao raster primário;
- CRS/transform/dimensions quando raster;
- topology/precision quando vetor;
- meaning: include/exclude/edit/protect/validity;
- source artifacts.

Máscara sem semântica ou grid relation é inválida para execução oficial.

### 3.4 Vector

`artifact_type=VECTOR` suporta perfis aprovados como GeoPackage, FlatGeobuf, GeoJSON para interchange controlado e GeoParquet quando adotado. O profile declara:

- format e media type;
- CRS e axis order;
- geometry types;
- feature count;
- schema/field definitions;
- precision model;
- topology policy;
- bbox;
- null/empty policy;
- encoding;
- spatial index status.

Vector oficial preserva schema e precisão. GeoJSON não é usado para volumes que excedam limites definidos.

### 3.5 Audit

`artifact_type=AUDIT` contém evidência auditável, preferencialmente JSON canônico ou pacote ZIP com manifest assinado. Deve incluir:

- manifest e versão;
- event/decision references;
- hashes de documentos incluídos;
- redaction/classification;
- assinatura quando exigida;
- retention `audit` ou `legal_hold`.

Audit artifact nunca inclui segredo e não substitui o Audit Ledger; é um pacote exportável de evidências.

### 3.6 Report

`artifact_type=REPORT` representa relatório humano ou machine-readable. Formatos permitidos pelo profile: PDF/A quando arquivístico, HTML autocontido sanitizado, JSON ou CSV estruturado. Deve declarar report type, locale, generator version, source artifact IDs e whether authoritative.

### 3.7 Thumbnail

`artifact_type=THUMBNAIL` é imagem pequena para listagem, normalmente PNG/JPEG/WebP. Não é produto geoespacial oficial, não substitui source e pode omitir CRS. Deve declarar width/height, fit/crop, source artifact e cache/retention. Conteúdo sintético deve manter indicador conforme policy.

### 3.8 Preview

`artifact_type=PREVIEW` é representação de visualização — raster reduzido, map preview, tile package temporário ou composite. Deve declarar derivation, scale/resolution, watermark/label, source IDs e limitations. Preview não pode ser exportado como source pixels quando provider policy proíbe.

## 4. Lifecycle

Estados:

`STAGED → VALIDATING → AVAILABLE → SUPERSEDED → DELETION_PENDING → DELETED`

`QUARANTINED` pode ocorrer após staging/validation ou incidente. `LEGAL_HOLD` é uma condição de retenção, não necessariamente lifecycle state.

- `STAGED`: bytes escritos, ainda não oficiais;
- `VALIDATING`: checks em execução;
- `AVAILABLE`: registrado e acessível conforme policy;
- `SUPERSEDED`: substituído, ainda preservado;
- `QUARANTINED`: acesso/uso bloqueado;
- `DELETION_PENDING`: elegível e agendado;
- `DELETED`: bytes removidos conforme política; tombstone preservado.

Transição para `AVAILABLE` exige hash, size, media detection, profile validation e lineage mínimo. Artifact oficial exige quality/publication gate.

## 5. Integridade

- `sha256` dos bytes completos é obrigatório;
- hash é calculado server-side durante/apos upload;
- client checksum pode ser comparado, nunca aceito como único;
- multipart pode usar chunk hashes e final digest;
- content length e detected media type devem coincidir com profile;
- signature opcional/obrigatória por classification;
- deduplicação por hash respeita tenant, licença e encryption scope;
- hash de metadata canônica é separado do content hash.

## 6. Geospatial reference

Para COG, GeoTIFF, raster Mask e Vector geoespacial, metadata inclui:

- CRS normalizado;
- axis order;
- bounds/bbox;
- transform e resolution para raster;
- dimensions/bands/dtype/nodata/alpha;
- grid alignment;
- vertical datum/unit quando aplicável;
- geometry/precision/topology para vetor.

Metadata duplicada no envelope e no arquivo deve ser consistente. Divergência bloqueia publicação ou quarentena.

## 7. Lineage

Relações tipadas:

- `DERIVED_FROM`;
- `MASK_FOR`;
- `PREVIEW_OF`;
- `THUMBNAIL_OF`;
- `REPORTS_ON`;
- `VALIDATES`;
- `SUPERSEDES`;
- `COMPOSED_FROM`;
- `EXPORTED_FROM`;
- `GENERATED_BY_PROMPT_BUNDLE`;
- `GENERATED_BY_EXECUTION_PLAN`.

Cada relação referencia artifact ID e, quando relevante, hash. Lineage deve formar DAG; ciclos são proibidos. Nomes de arquivos não substituem IDs.

## 8. Publicação

Publicação usa staging + validation + compare-and-set:

1. escrever em key temporária gerada pelo servidor;
2. calcular hash/detectar formato;
3. validar profile e metadata;
4. registrar candidate Artifact;
5. executar quality gates;
6. promover transacionalmente para `AVAILABLE`/official role;
7. criar delivery/publication manifest;
8. emitir evento via outbox;
9. limpar temporários após confirmação.

Falha após staging não deixa produto oficial. Retry por idempotency key retorna o mesmo artifact ou detecta conflito.

### 8.1 Proveniência de export visual criada ou modificada por IA

`content_provenance_class` distingue `AI_MODIFIED_VISUAL_IMAGE`,
`AI_GENERATED_VISUAL_IMAGE`, visual observado/derivado, raster
analítico/científico e artifact não visual. Para
`AI_MODIFIED_VISUAL_IMAGE` e `AI_GENERATED_VISUAL_IMAGE`,
`synthetic_provenance` é obrigatório e referencia, sem duplicar dados
autoritativos:

- profile e status de marcação;
- Content Credential C2PA, versão/profile e modo de embedding por formato;
- claim, assinatura e hard binding;
- action `c2pa.watermarked.bound` contendo a assertion correspondente, cujo
  label é `c2pa.soft-binding`; a associação é estrutural e a assertion registra
  algoritmo/profile/version e opaque provenance ID;
- invisible watermark com status de embedding e self-verification;
- action `compositeWithTrainedAlgorithmicMedia` e source type `AI_EDITED` para
  inpainting/composição parcial;
- action `createdWithTrainedAlgorithmicMedia` e source type `AI_GENERATED` para
  geração integral, sem confundi-la com edição parcial;
- lineage de regiões/máscara quando disponível e referências de workflow/modelo;
- referência e SHA-256 do DeliveryManifest;
- status/version do verifier e warnings/degradações.

O payload da watermark é `OPAQUE_ID_ONLY`. O schema não oferece campos para
user ID, e-mail, nome, IP, prompt, segredo, chave ou payload livre; propriedades
extras são rejeitadas. O algoritmo concreto permanece fora deste contrato até
seleção e benchmark próprios.

Um Artifact `AVAILABLE` classificado como `AI_MODIFIED_VISUAL_IMAGE` ou
`AI_GENERATED_VISUAL_IMAGE` somente é válido quando marking, claim, assinatura,
hard binding, soft binding, self-verification, verifier e attestation do
DeliveryManifest estão válidos. Action, source type e resultado do verifier
precisam corresponder a edição ou geração integral. Os códigos
`SYNTHETIC_PROVENANCE_REQUIRED`, `SYNTHETIC_MARKING_FAILED` e
`PROVENANCE_VERIFICATION_FAILED` são falhas bloqueantes, nunca warning-only.

Nesse estado final, `manifest_version` e `manifest_ref` são materiais e não
nulos. `EMBEDDED` exige `manifest_resolution=EMBEDDED`;
`EXTERNAL_SIDELOAD` exige `SIDELOAD_REFERENCE` ou `MANIFEST_REPOSITORY`.
`NOT_APPLICABLE` e combinações cruzadas são inválidos quando C2PA é obrigatório.
Claim, assinatura ou hard binding `VALID` nunca compensam manifest ausente.

### 8.2 Ordem de hash e DeliveryManifest

A ordem normativa é watermark → C2PA/signing/hard binding → bytes finais →
Artifact/SHA-256 → DeliveryManifest → entrega. `integrity.sha256` representa os
bytes finais efetivamente entregues. Qualquer mudança posterior de watermark,
C2PA, encoding ou profile cria novo ExportRun, Artifact/hash e DeliveryManifest.

DeliveryManifest referencia `artifact_id` e `integrity.sha256` e registra a
attestation de classificação, marcação, C2PA/hard binding, soft binding,
modified-region lineage, verifier e warnings. Campos autoritativos do Artifact
não são copiados de forma divergente: são resolvidos por referência versionada
e hash.

### 8.3 Compatibilidade de formato e integridade geoespacial

O profile C2PA é capability por formato. Embedding nativo só é declarado quando
validado; do contrário, usa-se manifest externo/sideload permitido, com
referência/resolução coerente, soft binding preservado e situação registrada no
DeliveryManifest. Profile não validado nunca declara `C2PA_VALID`.

Watermark em pixels é obrigatória para `AI_MODIFIED_VISUAL_IMAGE` e
`AI_GENERATED_VISUAL_IMAGE` finais quando o profile/formato suporta a capability
exigida. As classes permanecem distintas por classification, AI action,
source type e verifier.

Watermark em pixels é proibida em `ANALYTICAL_OR_SCIENTIFIC_RASTER` e
`artifact_type=MASK`, incluindo DEM/DTM/DSM, índices espectrais, rasters
classificados, probability rasters e bandas científicas/quantitativas. Nesses
casos, `watermark_action=null`, status e self-verification da pixel watermark
são `NOT_APPLICABLE`; provenance machine-readable, C2PA/metadata não destrutiva,
classificação, hash e DeliveryManifest continuam permitidos. Em todos os casos
permanecem exatos CRS, transform, dimensions, band semantics, nodata, alpha e
footprint.

## 9. Retenção e exclusão

Classes: `ephemeral`, `project`, `audit`, `legal_hold`, `benchmark`, `model_cache`.

Exclusão considera:

- lifecycle e retention policy;
- project/tenant offboarding;
- legal hold;
- lineage necessário para audit;
- backups e tombstone;
- provider/license constraints;
- segurança de cryptographic erasure quando aplicável.

`DELETED` preserva metadata mínima, hash, reason, timestamps e audit reference, salvo proibição legal específica.

## 10. Backward compatibility

Migração v1→v2:

- antigos `SOURCE_RASTER`, `OVERLAY_COG`, `MODEL_OUTPUT` são mapeados para `artifact_type` + `role`;
- COG/GeoTIFF passam a possuir profile explícito;
- `source_artifact_ids` torna-se `lineage[]` tipado;
- campos geoespaciais soltos tornam-se `geospatial`;
- `lifecycle_state` mantém mapeamento;
- `content_hash` permanece SHA-256;
- novos type profiles são obrigatórios para publicação, opcionais apenas em import legado quarantined.

Artifact v1 disponível pode permanecer legível. Para nova publicação, deve ser enriquecido/validado e registrado como nova revisão/artifact v2 quando faltar metadata normativa. Bytes idênticos podem ser referenciados por deduplicação autorizada, mas o novo registro possui identidade própria.

Migração v2.0→v2.1 adiciona `content_provenance_class` e
`synthetic_provenance`. Artifacts v2.0 permanecem históricos; nova publicação
de imagem visual AI-generated ou AI-modified exige enriquecimento/reexportação
e nova identidade se os bytes finais mudarem. Nenhuma attestation
C2PA/watermark é inferida retroativamente.

## 11. Validação por tipo

| Tipo | Checks bloqueantes mínimos |
|---|---|
| COG | TIFF/GeoTIFF, COG layout, CRS/grid, overviews, compression, readable windows |
| GeoTIFF | TIFF/GeoTIFF, CRS/grid, dtype/bands/nodata |
| Mask | representation, values/labels, semantics, grid/topology |
| Vector | format, CRS, geometry/schema, bbox, topology/precision |
| Audit | manifest, hashes, redaction, signature/retention |
| Report | media type, generator, sources, sanitization/archival profile |
| Thumbnail | image decode, dimensions, source relation, safe metadata |
| Preview | decode/render, source relation, limitations, policy/watermark |

## 12. Segurança

- upload em quarentena;
- sniffing real de formato, não extensão;
- proteção contra path traversal, zip/decompression bomb e parser exploits;
- limites por tenant e media type;
- malware/active content scan para report/audit packages;
- server-side encryption e keys conforme classification;
- signed access curto e revogável;
- object keys opacas;
- metadata sanitizada;
- no public bucket por default.

## 13. Eventos

- `ArtifactStaged`;
- `ArtifactValidated`;
- `ArtifactAvailable`;
- `ArtifactQuarantined`;
- `ArtifactSuperseded`;
- `ArtifactDeletionScheduled`;
- `ArtifactDeleted`;
- `ArtifactPublicationFailed`.

Eventos carregam IDs/hashes/roles, não bytes nem signed URLs.

## 14. Conformance

Conformance exige schema/fixtures, media detection, hashing, profile validators, lineage DAG, lifecycle, idempotent publication, compare-and-set, quarantine, retention/legal hold e testes específicos para os oito tipos solicitados. A suíte dirigida também prova: visuais AI-modified e AI-generated válidos nos profiles coerentes; manifest C2PA material; embedded e external/sideload coerentes; action `c2pa.watermarked.bound` ligada à assertion `c2pa.soft-binding`; ausência de marcação, troca action/assertion e combinações embedding/resolution cruzadas rejeitadas; analytical raster e Mask rejeitam pixel watermark; analytical raster preserva C2PA não destrutiva.


## 15. Corpus de conformidade por perfil

A suíte `examples/scenarios/artifact-profiles/` contém um fixture válido e um inválido para cada perfil obrigatório: COG, GeoTIFF, Mask, Vector, Audit, Report, Thumbnail e Preview. O validator exige cobertura exata dos oito tipos, valida todos os positivos e confirma que todos os negativos são rejeitados. Além disso, `AVAILABLE` requer `validation.status=PASSED`, `signature_required=true` requer `signature_ref`, COG exige media type canônico e Mask exige referência geoespacial.
