# Context pack — guard DDD externo

Este pack é `CONDITIONAL`. Ele orienta a seleção das fontes DDD canônicas; não
é fonte de boundaries, mappings ou owners e não substitui ADR, matriz,
contrato, issue ou file plan.

## Quando selecionar

Selecione este pack quando a ocorrência envolver pelo menos um dos itens:

- primary context declarado;
- classificação cross-context;
- alteração em paths de contextos;
- análise de boundaries;
- avaliação de ownership DDD;
- dependência entre contextos.

## Fontes controladoras

Leia, conforme a ocorrência:

1. `03-architecture/adrs/ADR-041-context-first-domain-driven-design.md`;
2. `03-architecture/ddd/README.md` e os documentos de boundary/dependência
   apontados por ele;
3. `10-audit/PHASE_C_ISSUE_CONTEXT_MATRIX.csv`;
4. `10-audit/PHASE_C_SPRINT_CONTEXT_MATRIX.csv`;
5. matrizes de ownership, integração, ADR e contrato da Fase C aplicáveis.

ADR-041 e os documentos e matrizes da Fase C controlam Bounded Contexts,
boundaries e ownership. `PLATFORM` é escopo transversal e não é Bounded
Context. Este pack não copia a lista de contextos, owners, aggregates,
schemas, integrações ou dependências, para evitar staleness e dupla autoridade.

## Resolução

### Contexto primário ausente

Resolva a ocorrência na issue e em
`10-audit/PHASE_C_ISSUE_CONTEXT_MATRIX.csv`.

- Se a matriz declarar primary context vazio e delivery scope `PLATFORM`,
  trate-o como escopo transversal não-BC.
- Se a linha estiver ausente, ambígua, stale ou incompatível com a issue, pare
  antes de escrever, registre as fontes e consulte o Owner.
- Não infira contexto a partir de UI, backend, worker, linguagem, diretório
  técnico ou prompt.
- Sprint, superfície ou contexto incompatível com as matrizes canônicas deve
  ser rejeitado, não corrigido por inferência.

### Ocorrência transversal

Leia a classificação, contextos envolvidos, slices e destinos canônicos nas
fontes da Fase C. Para cada path ou dado de negócio afetado, confirme o owner
canônico e a forma publicada de integração. Não importe internals nem transfira
ownership implicitamente. Se a classificação cross-context não tiver
dependência, contrato/evento ou boundary identificável quando aplicável, opere
em `FAIL_CLOSED`.

## Guardas

- Um pack de papel ou superfície não redefine domínio.
- `PLATFORM`, frontend, backend, geospatial, ai-ml, security, privacy, data,
  devops, docs, API e workers são disciplinas, superfícies ou capacidades; não
  se tornam contextos por ausência de pack físico.
- Não crie mapping definitivo, owner permanente, matriz duplicada, nested
  `AGENTS.md`, pack por Bounded Context ou novo contexto nesta ocorrência.
- Não congele dependências futuras neste pack.
- Referência obrigatória quebrada, pack stale ou conflito entre fontes causa
  parada e consulta ao Owner.

## Extensões adiadas

Os seguintes itens permanecem `DEFERRED_TO_FOUND_0003`:

- nested `AGENTS.md` por Bounded Context;
- packs definitivos por Bounded Context;
- materialização ou alteração de owners DDD;
- mappings definitivos de boundaries, owners e dependências.

Qualquer extensão exige a autorização, o file plan, as fontes canônicas e o
review próprios da FOUND-0003.
