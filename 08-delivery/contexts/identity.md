# Backlog do Bounded Context Identity

**Type:** `generic`  
**Issues primárias:** `4`  
**Sprints relacionados:** `2`

Autenticação federada, organizações, memberships, papéis e decisões de autorização contextual.

## Issues sob write ownership

| Issue | Título | Colaboradores | Classificação |
|---|---|---|---|
| [FOUND-0015](../issues/FOUND-0015.md) | Definir schema base multi-tenant | Projects | `bounded_context` |
| [FOUND-0016](../issues/FOUND-0016.md) | Definir autorização contextual server-side | Projects | `bounded_context` |
| [GEO-2401](../issues/GEO-2401.md) | Onboarding | Projects;Catalog | `application_experience` |
| [GEO-2502](../issues/GEO-2502.md) | Organizações e permissões | Projects | `bounded_context` |

## Regra de passagem

Nenhuma issue deste backlog pode ser implementada em pacote horizontal compartilhado. Cross-context collaboration requires a published contract/event and an explicit consumer slice.
