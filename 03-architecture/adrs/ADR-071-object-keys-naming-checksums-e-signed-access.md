# ADR-071 — Object keys, naming, checksums e acesso assinado

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** Storage
- **Classe:** Object storage governance
- **Issues:** FOUND-0025, GEO-0903, GEO-2305, GEO-2905
- **Depende de:** ADR-003, ADR-020, ADR-021, ADR-059, ADR-061
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

S3/MinIO e Artifact existiam, mas faltava decisão definitiva para keys, nomes fornecidos pelo usuário, multipart, checksums, metadata e URLs assinadas.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- Keys opacas geradas pelo servidor e registry autoritativo
- Usar filename/path do usuário
- Objeto mutável `latest`
- Bucket público como distribuição padrão

## Decisão

- Object keys são geradas pelo servidor e opacas, contendo apenas escopo técnico seguro, Artifact ID e/ou hash; nomes do usuário ficam como metadado sanitizado.
- Não existe key mutável `latest` para conteúdo autoritativo. Nova versão cria novo objeto/Artifact. O registry relacional é fonte de verdade para ownership, lineage, retention e media metadata.
- Upload/download verifica checksum forte; multipart registra partes e checksum final. Server-side encryption e versioning/lifecycle do bucket são defesa adicional, não substitutos da política de Artifact.
- Acesso usa API autorizada ou signed URL curta, restrita a método/objeto. Buckets de dados não são públicos por padrão.
- Metadados críticos não dependem apenas de headers do object store.

## Consequências

- Evita path traversal, colisões e overwrite.
- URLs mudam por versão e não são identidade de negócio.
- Registry precisa reconciliar objetos órfãos.
- Signed URLs simplificam transferências grandes.

## Invariantes e restrições

- Filename nunca controla key.
- Objeto publicado é imutável.
- Checksum do Artifact corresponde ao conteúdo.
- Signed URL não concede listagem/bucket access.

## Migração e rollback

Mudança de layout de key usa resolver por URI existente; objetos não são movidos em massa sem plano e verificação de hash.

## Evidências e validação

- key/path fuzzing
- checksum multipart
- overwrite denial
- signed URL scope/expiry
- inventory reconciliation

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
