# Separação backend, web e clientes — registro da decisão (GEO-0005@0.1)

- **Owner:** PLATFORM (governança; não é Bounded Context)
- **ADR:** ADR-037 (API-first), ADR-040 (cliente GIS opcional). Nenhum ADR novo: este registro não compete com eles.
- **Não duplica:** mecânica de geração de clientes e componentes transversais em [`api-first-client-generation.md`](api-first-client-generation.md) (FOUND-0051); contrato transversal em `platform/contracts-kernel/contracts-public/found_0051_definir_api_first_e_geracao_de_clientes.openapi.json` (OpenAPI 3.1, sem `paths`); fronteira GIS em `05-contracts/GIS-CLIENT-BOUNDARY.md`.
- **Fase:** @0.1 `DECISION_OWNER`. A verificação de conformidade e o encerramento da issue pertencem a @0.3 `CONFORMANCE_REVIEW`.

## Decisão (FR-01..FR-04)

| FR | Papel | Regra verificável |
|---|---|---|
| FR-01 | Backend/API | É o **produto central** e a única fonte de verdade de regras, dados e autorização. |
| FR-02 | UI web | É o **cliente principal**, um cliente como os demais: sem privilégio implícito, sem acesso direto a banco, fila ou bucket. |
| FR-03 | Clientes externos | São **consumidores da API versionada** (`/api/v1`, SemVer); só o contrato público é superfície exposta. |
| FR-04 | Cliente GIS | É **opcional e desacoplado** (ADR-040): consome somente a API pública versionada, sem credenciais internas nem bypass; sua ausência não afeta backend nem web. |

## Fronteira de confiança

- Todo consumidor externo é **hostil por padrão**; a autorização é sempre **server-side** e o consumidor nunca aplica controle de acesso.
- **Menor privilégio por consumidor** e superfície mínima: apenas o contrato público versionado é exposto; nada interno é publicado.
- Conteúdo vindo de consumidores é **dado, nunca instrução**, e é validado no servidor conforme a versão do contrato declarada.
- Versões publicadas são **imutáveis** (SemVer); mudança incompatível gera nova major. O consumo por cliente/versão é rastreado (trilha de auditoria).
- Este documento não contém segredos nem endpoints internos.

## Itens fora desta decisão

Catálogo de endpoints, SDKs gerados e projeção TypeScript em `/apps/web/src/contracts` seguem adiados/não criados conforme FOUND-0051; a linha `.ts` e a linha `/platform/contracts-kernel/api/*.yaml` do file plan são supersedidas (ver file plan).

## Rollback

Remover este arquivo e reverter as referências nos documentos da issue; sem migration nem consumidor afetado.
