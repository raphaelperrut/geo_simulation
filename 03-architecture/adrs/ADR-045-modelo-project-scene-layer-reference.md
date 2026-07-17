# ADR-045 — Modelo Project, Scene e LayerReference

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** Projects
- **Classe:** Domain model
- **Issues:** GEO-0101, GEO-0204, GEO-0305
- **Depende de:** ADR-041, ADR-044, ADR-020
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

Projects precisava de um modelo definitivo que organizasse trabalho e camadas sem assumir ownership dos bytes raster, de artefatos ou de execuções.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- Project e Scene com referências opacas a layers/assets
- Projeto como aggregate gigante contendo raster, jobs e histórico
- Pastas de object storage como modelo de projeto
- Layer genérica compartilhada por Raster, Storage e Editing

## Decisão

- `Project` governa nome, lifecycle, membros/referências e configurações de trabalho; `Scene` organiza um recorte/estado cartográfico do projeto.
- `LayerReference` identifica papel (`base`, `reference`, `overlay`, `analysis`, `vector`), ordem, visibilidade e referência ao recurso owner; não possui os bytes nem metadados autoritativos do recurso.
- Camada base e overlays são distintos. Uma Scene pode apontar para versões imutáveis de Raster/Artifact e para revisões aceitas de Editing.
- Remoção de referência não apaga o recurso owner. Deleção física segue Storage/Retention e workflows autorizados.

## Consequências

- Projects permanece simples e orientado ao usuário.
- Exige resolução de referências por contratos.
- Evita cascatas de deleção e duplicação de metadados.
- Permite múltiplas cenas sobre os mesmos dados imutáveis.

## Invariantes e restrições

- Project e Scene são tenant/organization scoped.
- Uma LayerReference não altera RasterVersion ou Artifact.
- Base layer não é sobrescrita por uma edição.
- Ordem e visibilidade são estado de apresentação do projeto, não lineage.

## Migração e rollback

O modelo pode ser estendido por novas classes de referência sem fundir owners. Migração preserva IDs e snapshots de Scene.

## Evidências e validação

- testes de aggregate
- contrato Projects Public
- testes de referência órfã/reconciliação
- testes de autorização por projeto

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
