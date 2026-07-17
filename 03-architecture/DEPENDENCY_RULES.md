# Regras de dependência aprovadas

## Direção interna por contexto

```text
interfaces/adapters → application → domain
infrastructure ────────────────┘
```

## Regra entre contextos

Domínio e aplicação de um Bounded Context não importam domínio ou aplicação de outro. Toda integração usa `contracts-public`, port local, API ou evento publicado. Apps e workers são composition roots/adapters.

## Restrições

- `domain` depende somente da biblioteca padrão e do Shared Kernel mínimo aprovado;
- `application` depende do próprio `domain` e ports locais;
- adapters dependem de ports e frameworks/SDKs;
- frontend consome contratos públicos e não replica autorização vinculante;
- workers executam casos de uso de Processing e adapters dos contextos produtores;
- Raster não importa FastAPI, Celery, UI ou runtime de IA;
- AI normaliza engines e não vaza tipos do runtime;
- Storage não interpreta regra de edição, segmentação, análise ou política de fonte;
- Processing coordena, mas não altera aggregates alheios.

## Bloqueios automáticos esperados

- ciclo de importação entre módulos;
- import `contexts.<outro>.domain` ou `application`;
- acesso de tabela fora do schema owner;
- schema público duplicado manualmente;
- regra de negócio em rota, componente UI, migration ou script;
- transação ACID atravessando schemas de contextos;
- mudança incompatível sem versão, migration e rollback.
