# Personas e papéis aprovados — Fase B

## Personas de produto

1. **Editor não técnico:** seleciona AOI, descreve alteração, compara e aceita/rejeita resultado.
2. **Analista GIS/geoespacial:** gerencia fontes, CRS, camadas, segmentação, vetorização, índices e exportação.
3. **Revisor/gestor técnico:** valida qualidade, proveniência, policy, relatório e publicação.
4. **Gestor de organização/projeto:** membros, projetos, templates, quotas e políticas permitidas.
5. **Operador/suporte:** filas, jobs, diagnósticos, replay, storage, modelos e incidentes.
6. **Cliente API/GIS:** consome contratos e artefatos publicados sem contornar autorização.

## Papéis de autorização

- plataforma: `platform_admin`;
- organização/projeto: `owner`, `admin`, `project_manager`, `editor`, `analyst`, `viewer`;
- service account: principal não humano com capabilities explícitas.

Persona não equivale a role. Autorização considera role + tenant + organização + projeto + propriedade + ProviderPolicy + capability.
