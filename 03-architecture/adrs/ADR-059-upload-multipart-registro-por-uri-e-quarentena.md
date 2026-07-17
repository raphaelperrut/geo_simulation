# ADR-059 — Upload multipart, registro por URI e quarentena

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** Storage
- **Classe:** Ingestion security
- **Issues:** GEO-2905, GEO-2906, GEO-0501, FOUND-0025, FOUND-0033
- **Depende de:** ADR-003, ADR-020, ADR-024, ADR-036
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline definia limites de upload e registro de arquivo grande, sem uma decisão integrada de fluxo, quarentena, validação e atomicidade entre object storage e registro.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- Multipart direto ao object storage + finalize server-side
- Upload integral via memória da API
- Montar paths arbitrários do host
- Aceitar URL remota e persistir sem gateway

## Decisão

- Uploads web até 5 GiB usam multipart/presigned flow para object storage, com sessão temporária e finalize autenticado. A API não bufferiza o arquivo inteiro.
- Assets maiores usam registro por URI/local allowlisted ou ingestão administrada; leitura é por janela. URLs externas passam pelo Remote Source Gateway.
- Todo conteúdo entra em quarentena lógica até checksum, magic/media type, limites, path safety, archive bomb/malware checks aplicáveis e validação do formato.
- Somente após objeto confirmado e validado é criado Artifact/RasterVersion autoritativo. Uploads incompletos expiram e são coletados.

## Consequências

- Suporta arquivos grandes com menor pressão na API.
- Mais estados de sessão e GC.
- Segurança de conteúdo ocorre antes da publicação.
- URI local exige operação controlada.

## Invariantes e restrições

- Nome fornecido pelo usuário não vira object key.
- Nenhum upload incompleto é publicável.
- Checksum final é verificado server-side.
- Registro por URI não permite path/host arbitrário.

## Migração e rollback

Sessões temporárias podem ser desabilitadas sem afetar Artifacts finalizados. Objetos órfãos são reconciliados por inventário e TTL.

## Evidências e validação

- multipart E2E
- resume/abort/expiry
- magic mismatch/path traversal/archive bomb fixtures
- large windowed read
- atomic finalize test

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
