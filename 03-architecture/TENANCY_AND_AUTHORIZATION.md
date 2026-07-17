# Multi-tenancy e autorização contextual

**Decisões:** ADR-007, ADR-014 e ADR-015.

## Escopo mínimo obrigatório

- `tenant_id`: fronteira de isolamento lógico e cobrança/governança futura;
- `organization_id`: organização proprietária/operadora;
- `project_id`: escopo de colaboração e autorização quando o recurso pertence a projeto.

## Política de autorização

Uma operação só é autorizada quando todas as verificações aplicáveis passam:

1. token válido emitido pelo Keycloak;
2. membership ativo no tenant/organização;
3. papel/capacidade suficiente;
4. acesso ao projeto/recurso;
5. `ProviderPolicy` autoriza a capacidade sobre a fonte;
6. quota/reserva, quando ativada;
7. classificação e política de exportação permitem a saída.

O frontend pode ocultar ações, mas a decisão vinculante é server-side. Queries e objetos de storage devem ser tenant-scoped por construção.

## Modelo de identidade

`Principal`, `UserIdentity`, `OrganizationMembership` e service accounts existem desde a primeira migration; detalhes em [`IDENTITY_MODEL.md`](IDENTITY_MODEL.md).
