# Regras de dependência entre contextos

## Regra zero

Não há import de `domain` ou `application` entre Bounded Contexts. Integrações usam somente contratos publicados, ports e eventos.

## Dependência interna de cada contexto

```text
interfaces/adapters → application → domain
infrastructure ────────────────┘
contracts-public  ← application/domain events explicitamente publicados
```

## Permitido

- `contexts/editing/application` importar `contexts/editing/domain`;
- adapter HTTP de Projects chamar caso de uso de Projects;
- Processing consumir schema público de `EditRequested.v1`;
- Raster usar um port de Artifact Storage definido em Raster e implementado por adapter para Storage;
- read model de UI consumir contratos públicos de vários contextos.

## Proibido

- Editing importar entity/repository de Raster;
- Processing atualizar tabela de Editing ao concluir job;
- Storage interpretar regra de aceite de edição;
- Catalog selecionar diretamente modelo executável, contornando AI;
- UI ou rota HTTP decidir autorização vinculante;
- pacote `shared/common/utils` acumular regras de mais de um contexto;
- transação ACID única atravessar schemas de contextos diferentes.

## Shared Kernel permitido

`TenantId`, `OrganizationId`, `ProjectId`, `CorrelationId`, `EventEnvelope`, `Money/Duration` quando necessários, e primitives geoespaciais estáveis (`CRSRef`, `Bounds`, `AffineTransform`) sem comportamento específico de contexto. Qualquer ampliação exige ADR.

## Bancos e schemas

A implantação inicial pode usar o mesmo PostgreSQL/PostGIS, porém cada contexto possui schema lógico, migrations e credencial/role de escrita próprios. Foreign keys físicas entre schemas são evitadas; referências cruzadas são IDs e consistência eventual/verificação de aplicação.
