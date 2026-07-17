# Guias por disciplina de engenharia

Estas pastas organizam especialidades e revisão técnica; **não** definem Bounded Contexts. Uma mesma disciplina pode atuar em vários contextos, mas toda alteração deve declarar o contexto primário e respeitar ADR-041.

| Disciplina | Contextos mais frequentes |
|---|---|
| frontend | Projects, Editing, Catalog, Processing |
| backend | todos, por adapters e composition roots |
| geospatial | Raster, Segmentation, Analysis, Editing |
| ai-ml | AI, Editing, Segmentation, Processing |
| devops | plataforma e adapters de todos os contextos |
| qa | contracts e invariantes de todos os contextos |
| security-legal | Identity, Catalog, Storage e Processing |

Regra: disciplina não possui aggregate, tabela ou evento de negócio. O owner é sempre um Bounded Context.
