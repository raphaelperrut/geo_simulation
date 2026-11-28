# Fase F — Revisão Sprint por Sprint

- **Produto:** GeoSaaS de edição, simulação e análise geoespacial assistida por IA
- **Data:** 2026-07-15
- **Escopo:** 35 sprints; 229 issues
- **Parecer:** APROVADA DOCUMENTALMENTE
- **Implementação funcional:** NÃO INICIADA; bloqueada até Gate A0 PASS e autorização do Owner

## 1. Parecer executivo

A revisão deixou de aceitar o enunciado genérico “está correto”. Cada sprint e cada issue agora possuem rastreabilidade obrigatória na sequência:

`Sprint → Issue → Dependências → Arquivos → API → Banco → Frontend → Geo → IA → Testes → Artefatos → Critérios → Review`.

Foram criados dossiês individuais para os 35 sprints e planos executáveis para as 229 issues. Campos não aplicáveis são explicitamente `N/A`; nenhum campo pode permanecer vazio. A aprovação significa que o repositório está pronto para planejamento e execução controlada, não que o produto foi implementado.

## 2. Cobertura quantitativa

| Item | Resultado |
|---|---:|
| Sprints revisados | 35/35 |
| Issues revisadas | 229/229 |
| Dossiês de sprint | 35 |
| Relações explícitas issue→issue | 76 |
| Critérios/checklists rastreados nas fichas | 4204 |
| Issues com impacto de API | 16 |
| Issues com impacto de banco | 70 |
| Issues com impacto de frontend | 51 |
| Issues com impacto geoespacial | 100 |
| Issues com impacto de IA | 46 |

## 3. Correções implantadas

1. criado padrão normativo de Sprint Review em `06-quality/SPRINT_REVIEW_STANDARD.md`;
2. criados templates de issue e sprint review;
3. anotadas todas as issues com dependências, destinations, superfícies, testes, artefatos, critérios e reviewers;
4. vinculados todos os sprint files a dossiês completos;
5. criadas matrizes CSV de sprint, issue e superfícies técnicas;
6. definida segregação entre autor e aprovador;
7. separados `PASS_DOCUMENTAL`, `NOT_STARTED` e `DONE`;
8. criado validator executável da Fase F;
9. atualizados governança, status, manifesto, changelog e checksums.

## 4. Regras críticas consolidadas

- dependência não satisfeita bloqueia entrada;
- arquivo fora do ownership declarado exige novo plano/review;
- mudança de API exige contrato, compatibilidade e testes;
- mudança de banco exige migration, tenant scope e rollback;
- frontend exige estados de erro, acessibilidade e E2E;
- geo exige CRS, grid, transform, bounds, resolução, NoData e precisão;
- IA exige AIBackend, Capability Registry, Model Manifest, Router Audit, recursos e validação;
- critério sem oráculo/evidência não pode passar;
- sprint sem review independente não pode ser encerrado;
- aprovação documental não representa implementação.

## 5. Findings

| ID | Finding | Severidade | Resolução |
|---|---|---|---|
| F-01 | Sprints possuíam checklist genérico sem decomposição técnica por issue. | BLOCKER | 35 dossiês completos criados. |
| F-02 | Issues não declaravam uniformemente API/Banco/Frontend/Geo/IA. | BLOCKER | 229 blocos Fase F adicionados. |
| F-03 | Arquivos-alvo e ownership não estavam consolidados no mesmo gate. | HIGH | destinos normativos e targets anexados por issue. |
| F-04 | Testes e artefatos eram tratados genericamente. | HIGH | conjuntos obrigatórios derivados por superfície. |
| F-05 | Critérios não exigiam oráculo explícito. | HIGH | regra critério→teste/evidência formalizada. |
| F-06 | Review podia ser confundido com status de implementação. | BLOCKER | estados documentais e operacionais separados. |
| F-07 | Não havia segregação mínima de aprovadores. | HIGH | author≠sole reviewer e roles mínimos definidos. |
| F-08 | Ausência de validator específico da Fase F. | HIGH | `validate_phase_f.py` criado. |

Todos os 8 findings foram resolvidos no repositório.

## 6. Gate de execução

A primeira execução autorizável continua sendo A0.1. Cada sprint posterior somente entra quando o predecessor do DAG e as dependências de issue estiverem concluídos com evidências. O status das 229 issues permanece `NOT_STARTED` salvo atualização futura baseada em implementação real.

## 7. Evidências

- `PHASE_F_SPRINT_REVIEW_MATRIX.csv`;
- `PHASE_F_ISSUE_REVIEW_MATRIX.csv`;
- `PHASE_F_TECHNICAL_SURFACE_MATRIX.csv`;
- `phase-f-reviews/*.md`;
- `validate_phase_f.py`;
- `phase-f-validation.json`.
