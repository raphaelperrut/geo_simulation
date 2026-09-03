# ADR-082 — Proveniência detectável e marcação invisível de imagens sintéticas exportadas

- **Status:** Accepted
- **Data:** 2026-09-02
- **Decisores:** Owner, CTO/Tech Lead
- **Fase:** Arquitetura — emenda controlada pós-Fase G
- **Escopo:** Processing
- **Classe:** Synthetic media provenance and export publication gate
- **Issues:** GEO-2304
- **Depende de:** ADR-020, ADR-061, ADR-076
- **Supersede / Amends:** Amends ADR-020, ADR-061 e ADR-076; não supersede nenhuma delas.
- **Registro:** 03-architecture/DECISION_REGISTER.md

## Contexto

Imagens visuais criadas ou modificadas por IA precisam continuar identificáveis
depois da exportação. Classificação, hash e lineage internos são necessários,
mas isoladamente não oferecem interoperabilidade no próprio arquivo nem
recuperação quando metadados destacáveis forem removidos. Ao mesmo tempo, uma
perturbação de pixels é destrutiva e não pode ser aplicada a DEM, índices,
classes, máscaras, probabilities ou bandas científicas.

Esta decisão usa como referências externas de provenance-by-design, sem
declarar obrigação jurídica automática do projeto em qualquer jurisdição:

- Regulation (EU) 2024/1689, Art. 50(2), aplicável como regra geral desde
  2026-08-02, quanto à marcação machine-readable e detectável de outputs
  sintéticos de imagem;
- California AI Transparency Act, SB 942, Business and Professions Code
  §§22757–22757.6, conforme AB 853, cujo capítulo se tornou operativo em
  2026-08-02, quanto a latent disclosure, detector, provenance data,
  system/version, timestamp, identificador único, padrões amplamente aceitos,
  resistência à remoção quando tecnicamente viável e proteção de personal
  provenance data. A classificação do GeoSaaS como `covered provider` depende
  de análise jurídica e factual própria e não é afirmada nesta ADR;
- C2PA Technical Specification e Implementation Guidance vigentes como perfil
  técnico de interoperabilidade.

## Drivers

- tornar conteúdo visual AI-modified detectável e verificável pelo usuário;
- impedir publicação quando a marcação obrigatória falha;
- preservar identidade, integridade, lineage e semântica geoespacial;
- distinguir edição parcial de geração integral;
- evitar PII, prompts e segredos no payload da marca invisível;
- suportar formatos com diferentes capacidades de embedding C2PA;
- manter um único pipeline de exportação e owners DDD existentes.

## Opções avaliadas

1. Confiar somente em label visual, classificação e hash internos.
2. Usar somente Content Credential C2PA, sem soft binding resiliente.
3. Inserir watermark em qualquer raster, inclusive dados analíticos.
4. Usar defesa em profundidade com C2PA hard binding, watermark invisível como
   soft binding e reconciliação com Artifact/DeliveryManifest.

A opção 4 foi escolhida. As opções 1 e 2 não cobrem adequadamente perda de
metadata ou resolução; a opção 3 corromperia semântica científica.

## Decisão

Toda exportação classificada como `AI_MODIFIED_VISUAL_IMAGE` ou
`AI_GENERATED_VISUAL_IMAGE` segue um único fluxo coordenado por Processing:

```text
AI/composition result
→ export candidate
→ synthetic classification
→ invisible watermark embedding
→ C2PA claim/manifest generation
→ C2PA signing + hard binding
→ final exported bytes
→ Artifact registration + SHA-256
→ DeliveryManifest
→ publication/download
```

A defesa em profundidade combina:

1. Content Credential / Manifest C2PA;
2. hard binding criptográfico entre manifest e asset;
3. invisible watermark como soft binding C2PA;
4. classificação `synthetic/derived` existente;
5. SHA-256 do Artifact;
6. DeliveryManifest;
7. verificador/detector acessível ao usuário.

O SHA-256 do Artifact representa os bytes finais efetivamente entregues.
Adicionar ou trocar watermark, encoding, C2PA manifest ou profile depois do
registro final exige novo `ExportRun`, novos bytes, novo Artifact/hash e novo
DeliveryManifest. Não existe segunda pipeline de exportação.

### C2PA e formatos

O profile C2PA é versionado por formato. Quando embedding nativo estiver
suportado e validado, ele é usado. Caso contrário, um manifest externo/sideload
permitido pelo padrão e pela arquitetura preserva referência/resolução, soft
binding e registra a degradação no DeliveryManifest. Um formato nunca declara
`C2PA_VALID` sem conformance real do profile.

O registro de provenance inclui, quando aplicável: versão e referência materiais
do manifest C2PA;
status de claim e assinatura; hard-binding status/profile; algoritmo,
profile/version e identificador do soft binding; action
`c2pa.watermarked.bound` e a assertion correspondente com label
`c2pa.soft-binding`, ligadas estruturalmente; mecanismo de manifest
repository/resolution; action/source type; região/change; software/model
permitido; timestamp e opaque content/provenance ID.

Para visual synthetic final, manifest version/ref não são nulos;
`EMBEDDED` resolve como `EMBEDDED`, enquanto `EXTERNAL_SIDELOAD` resolve por
`SIDELOAD_REFERENCE` ou `MANIFEST_REPOSITORY`. Estados `NOT_APPLICABLE` e
combinações cruzadas não podem coexistir com claim, assinatura ou hard binding
declarados válidos.

Edição parcial, inpainting ou composição sintética de uma imagem existente usa
semanticamente `compositeWithTrainedAlgorithmicMedia`, com regiões/changes e
lineage de máscara quando tecnicamente representáveis. Isso é `AI-edited`, não
`fully AI-generated`; geração integral usa classificação/action distinta.

### Watermark invisível

A marca é substancialmente imperceptível, testável por detector compatível e
funciona somente como soft binding para um identificador opaco resolvível. O
payload não contém prompt completo, user ID, e-mail, nome, IP, PII, segredo ou
chave e não usa nome de modelo como identificador primário. Algoritmo,
profile/version e resultado da self-verification constam no C2PA e/ou por
referência versionada no DeliveryManifest.

O algoritmo concreto não é escolhido nesta ADR. A implementação futura usa o
adapter de export/provenance do fluxo existente ou a menor port necessária;
não cria `WatermarkBackend Registry`. Licença, interoperabilidade, qualidade,
imperceptibilidade e robustez contra recompressão/re-encoding, resize e crop
precisam de benchmark no profile declarado antes de promoção, sem thresholds
inventados antecipadamente.

### Regra geoespacial

Watermark em pixels é obrigatória para `AI_MODIFIED_VISUAL_IMAGE` e
`AI_GENERATED_VISUAL_IMAGE` finais quando o profile/formato suporta a capability
exigida: RGB/RGBA sintética, ortoimagem ou satellite imagery visual sintética,
PNG/JPEG/WebP visual e GeoTIFF/COG visual cujo profile tenha sido validado. A
primeira classe identifica edição de visual preexistente e a segunda geração
integral; C2PA action/source type preservam a distinção. CRS, transform,
dimensions, band semantics, nodata, alpha e footprint são preservados
exatamente.

DEM/DTM/DSM numérico, NDVI/índice espectral, raster classificado, máscara,
probability raster e qualquer banda científica/quantitativa nunca recebem
perturbação de células para watermark. Esses outputs continuam sujeitos a
provenance machine-readable, classificação, C2PA/metadata quando tecnicamente
aplicável, Artifact SHA-256 e DeliveryManifest.

### Verificação e privacidade

A capacidade `Verificar proveniência sintética` aceita Artifact existente ou
arquivo reenviado. Ela tenta, conforme capabilities disponíveis: validação
C2PA e manifest embutido; detector da watermark; resolução do soft binding e
recuperação do manifest; reconciliação DeliveryManifest/Artifact para conteúdo
do sistema.

Estados explícitos incluem `VERIFIED_AI_MODIFIED`, `VERIFIED_AI_GENERATED`,
`RECOVERED_BY_SOFT_BINDING`, `PROVENANCE_INVALID`,
`PROVENANCE_NOT_DETECTED` e `UNVERIFIED`. Watermark não encontrada nunca prova
que a imagem é real ou autêntica; ausência de evidência não prova ausência de
manipulação.

O retorno prioriza system provenance permitido: sistema/modelo, versão, tipo
de modificação, timestamp, opaque ID, assinatura/provenance e integridade. Não
expõe automaticamente user ID, e-mail, nome, IP, prompt sensível ou internals
do tenant. Upload exclusivo para verificação segue a retenção canônica e não
ganha retenção permanente por padrão.

A UI apresenta o tutorial **Como verificar se uma imagem contém modificações
sintéticas**, próximo de export/provenance. Ele explica a invisibilidade da
marca, que filtro visual genérico não é prova, o fluxo de seleção/upload, a
interpretação de C2PA, assinatura, watermark, recovered manifest, regiões e
warnings, a semântica de `NOT_DETECTED/UNVERIFIED` e o uso de consumidores de
Content Credentials. Heatmap futuro, se fornecido pelo algoritmo, é diagnóstico
auxiliar, nunca fonte autoritativa.

### Ownership e segurança

- Processing coordena `ExportRun`/`PublicationRun` e o export gate fail-closed;
- Storage registra Artifact final, bytes/object ref, SHA-256 e lineage;
- Raster preserva formato, georreferenciamento e validade raster;
- UI é presentation adapter para verificador e tutorial;
- PLATFORM/security fornece signing e key infrastructure quando aplicável.

Signing key privada nunca entra no repository, Artifact, watermark payload ou
DeliveryManifest. Produção usa secret manager/KMS vigente; fixtures podem usar
material criptográfico de teste explicitamente não produtivo.

## Consequências

- Artifact Contract evolui de forma versionada para representar classificação
  de conteúdo e attestation sintética ligada ao DeliveryManifest;
- GEO-2304 absorve MVP em 1.11 e hardening em 2.8 com uma única closure authority;
- exportação visual AI-generated ou AI-modified ganha custo de embedding, signing,
  self-verification e detecção;
- rasters analíticos preservam valores científicos sem perder provenance;
- não são criados contexto, registry horizontal, Story ou pipeline paralelos;
- nenhuma funcionalidade runtime é declarada por esta mudança documental.

## Invariantes e restrições

- `AI_MODIFIED_VISUAL_IMAGE` e `AI_GENERATED_VISUAL_IMAGE` somente são
  publicáveis com watermark embutida e self-verificada, C2PA obrigatório
  gerado/assinado, hard binding válido, Artifact final correspondente e
  attestation no DeliveryManifest;
- falha obrigatória usa `SYNTHETIC_PROVENANCE_REQUIRED`,
  `SYNTHETIC_MARKING_FAILED` ou `PROVENANCE_VERIFICATION_FAILED`, conforme a
  causa, e nunca degrada para warning-only;
- DeliveryManifest referencia campos autoritativos do Artifact por IDs/hashes,
  sem duplicação divergente;
- identifier de soft binding é opaco, resolvível e livre de personal provenance
  data, prompt ou segredo;
- a action `c2pa.watermarked.bound` somente existe quando contém a assertion
  correspondente com label `c2pa.soft-binding` e seus dados de linkage;
- assinatura e hard binding não substituem watermark, classificação, hash ou
  policy gate;
- valores quantitativos/analíticos nunca são alterados para inserir watermark;
- profile não validado não pode alegar `C2PA_VALID`.

## Migração e rollback

A migração é documental e aditiva no pipeline existente. Artifacts legados não
ganham alegação retroativa de marcação; precisam ser reexportados como novo
Artifact/ExportRun para satisfazer o profile. Antes da integração, rollback
reverte os commits documentais isolados da ADR-082. Depois da integração, usar
branch dedicada e `git revert`, sem apagar manifests, lineage ou evidência
histórica.

## Evidências e validação

- EU AI Act: https://eur-lex.europa.eu/eli/reg/2024/1689/oj
- California SB 942 / AB 853: https://leginfo.legislature.ca.gov/faces/billNavClient.xhtml?bill_id=202520260AB853
- C2PA Technical Specification e Implementation Guidance: https://spec.c2pa.org/specifications/
- conformance do Artifact Contract: AI-modified visual válido, ausência de
  marking rejeitada, personal data no payload rejeitada e raster analítico sem
  pixel watermark válido;
- validators das Fases B/C/D/E/F e Final Readiness afetados;
- benchmarks de algoritmo e profiles permanecem `NOT_EXECUTED` até implementação.

## Rastreabilidade

- Requisitos: `PROV-FR-01` a `PROV-FR-07` e `PROV-NFR-01` a `PROV-NFR-03`.
- Issue/ocorrências: `GEO-2304@1.11` e `GEO-2304@2.8`.
- Contratos: Artifact Contract v2.1 e DeliveryManifest governado por ADR-076.
- ADRs emendadas: ADR-020, ADR-061 e ADR-076.
- Ownership: Storage para Artifact, Processing para export/publication gate,
  Raster para integridade geoespacial, UI como adapter e PLATFORM/security para
  signing/KMS.
