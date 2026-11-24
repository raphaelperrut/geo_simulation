# ADR-042 — FastAPI como control plane API

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** PLATFORM
- **Classe:** Technology / API architecture
- **Issues:** GEO-0201, GEO-0207, FOUND-0051
- **Depende de:** ADR-012, ADR-037, ADR-048, ADR-067
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline citava FastAPI, Pydantic e SQLAlchemy, mas não havia uma decisão autônoma que delimitasse o papel do framework, a separação entre control plane e processamento pesado nem a proibição de dependência do domínio em FastAPI.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- FastAPI com OpenAPI gerado e domínio desacoplado
- Django/DRF como framework full-stack
- Flask com convenções próprias
- API Node.js separada do núcleo Python geoespacial

## Decisão

- Adotar FastAPI como composition root HTTP do control plane, com Pydantic v2 somente nas bordas e SQLAlchemy 2 nos adapters de persistência.
- O domínio e a aplicação não importam FastAPI, Pydantic de transporte, SQLAlchemy ou objetos HTTP; conversões são feitas por mappers explícitos.
- Requisições pesadas materializam WorkflowRun/ExecutionPlan e retornam operação assíncrona; inferência, rasterização e análises extensas executam em workers.
- OpenAPI 3.1 gerado é contrato de entrega, validado por diff e testes de compatibilidade; clientes são gerados a partir dele.

## Consequências

- Baixo atrito para API Python e documentação automática.
- Framework não se torna domínio compartilhado.
- Exige mappers e testes de borda adicionais.
- Mudança futura de framework preserva casos de uso e contratos públicos.

## Invariantes e restrições

- Nenhuma rota contém regra de negócio irrepetível fora de use case.
- Nenhuma operação pesada mantém request HTTP aberta como mecanismo de execução.
- Erro público segue o contrato normativo e nunca expõe stack trace ou segredo.

## Migração e rollback

Um framework sucessor pode substituir apenas o adapter HTTP e o composition root. O rollback não altera IDs, contratos públicos, estados de workflow nem dados persistidos.

## Evidências e validação

- smoke test de health/OpenAPI
- architecture test proibindo imports de FastAPI no domain/application
- contract diff do OpenAPI
- teste de submissão assíncrona

## Rastreabilidade

[GEO-0003@0.3](../../08-delivery/issues/GEO-0003.md) ratifica esta decisão no critério `AC-GEO-0003-FR-02`.

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
