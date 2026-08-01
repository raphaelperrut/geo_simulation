# Plano de testes e critérios — FOUND-0005

- **Issue:** Gerar skeleton de domain e application
- **Status de execução:** `IMPLEMENTATION_VALIDATED_REVIEW_PENDING`
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos; não declara testes implementados nem resultados PASS.
- **Decisões do Owner:** `OD-F5-B1` autoriza exatamente 42 paths; `OD-F5-B2` substitui os seis JSONs separados pelo bundle físico único `/10-audit/evidence/FOUND-0005/A0.1/review.json`.
- **Compatibilidade do validator:** não há resolução explícita de fragmento/JSON Pointer em `planned_evidence`; usar somente o path físico nas matrizes e manter os criterion IDs dentro do JSON.
- **Governança:** `CURRENT_SINGLE_OWNER_MODE`, review formal posterior em sessão separada, no máximo duas rodadas amplas de até 90 minutos.

## Escopo exato sob teste — 42 paths

```text
/contexts/__init__.py
/contexts/identity/__init__.py
/contexts/identity/domain/__init__.py
/contexts/identity/application/__init__.py
/contexts/projects/__init__.py
/contexts/projects/domain/__init__.py
/contexts/projects/application/__init__.py
/contexts/catalog/__init__.py
/contexts/catalog/domain/__init__.py
/contexts/catalog/application/__init__.py
/contexts/raster/__init__.py
/contexts/raster/domain/__init__.py
/contexts/raster/application/__init__.py
/contexts/editing/__init__.py
/contexts/editing/domain/__init__.py
/contexts/editing/application/__init__.py
/contexts/segmentation/__init__.py
/contexts/segmentation/domain/__init__.py
/contexts/segmentation/application/__init__.py
/contexts/ai/__init__.py
/contexts/ai/domain/__init__.py
/contexts/ai/application/__init__.py
/contexts/storage/__init__.py
/contexts/storage/domain/__init__.py
/contexts/storage/application/__init__.py
/contexts/processing/__init__.py
/contexts/processing/domain/__init__.py
/contexts/processing/application/__init__.py
/contexts/analysis/__init__.py
/contexts/analysis/domain/__init__.py
/contexts/analysis/application/__init__.py
/tools/scaffolding/generate_context_skeleton.py
/tools/scaffolding/tests/test_generate_context_skeleton.py
/10-audit/evidence/FOUND-0005/A0.1/review.json
/contexts/README.md
/08-delivery/issues/FOUND-0005.md
/08-delivery/file-plans/FOUND-0005.md
/08-delivery/test-plans/FOUND-0005.md
/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv
/10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv
/10-audit/phase-f-validation.json
/10-audit/final-readiness-validation.json
```

## Perfis de execução previstos

- `.venv/Scripts/python.exe -B -m unittest tools.scaffolding.tests.test_generate_context_skeleton`;
- `.venv/Scripts/python.exe -B -m unittest tools.architecture.tests.test_check_dependencies`;
- `.venv/Scripts/python.exe -B tools/architecture/check_dependencies.py`;
- `.venv/Scripts/python.exe -B tools/scaffolding/generate_context_skeleton.py --check`;
- Ruff lint e format-check direcionados aos dois novos módulos Python;
- mypy `--strict` direcionado aos dois novos módulos Python;
- `corepack pnpm@11.15.0 run lint`;
- `corepack pnpm@11.15.0 run format-check`;
- `corepack pnpm@11.15.0 run typecheck`;
- `corepack pnpm@11.15.0 run modularity`;
- `corepack pnpm@11.15.0 run doctor`;
- `.venv/Scripts/python.exe -B 10-audit/validate_phase_f.py` (fluxo oficial que atualiza a projeção);
- `.venv/Scripts/python.exe -B 10-audit/validate_final_readiness.py --update` e depois `--check`;
- `.venv/Scripts/python.exe -B -m unittest discover -s 10-audit/tests -p "test_*.py"`;
- `git diff --check` e reconciliação path-exact do diff contra este plano.

`make test` não existe nesta baseline e não deve ser usado.

## Casos estruturais mínimos

1. o plano canônico contém exatamente os 31 package markers;
2. `--check` detecta marker ausente;
3. `--write` cria exatamente os markers autorizados;
4. a segunda execução de `--write` é idempotente;
5. o generator recusa sobrescrever marker com conteúdo;
6. o generator falha quando o root ou uma layer obrigatória está ausente;
7. os packages reais podem ser importados e não expõem símbolos prematuros.

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0005-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0005/A0.1/review.json` | `PASS_AUTHOR_VALIDATION` |
| `AC-FOUND-0005-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0005/A0.1/review.json` | `PASS_AUTHOR_VALIDATION` |
| `AC-FOUND-0005-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0005/A0.1/review.json` | `PASS_AUTHOR_VALIDATION` |
| `AC-FOUND-0005-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos reais documentados neste plano; retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0005/A0.1/review.json` | `PASS_CHANGED_SCOPE_WITH_PREEXISTING_FORMAT_FAILURE` |
| `AC-FOUND-0005-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Nesta sessão, registrar `IMPLEMENTATION_COMPLETE_REVIEW_PENDING`; waiver single-owner não é PASS e a review formal fica para sessão separada. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0005/A0.1/review.json` | `IMPLEMENTATION_COMPLETE_REVIEW_PENDING` |
| `AC-FOUND-0005-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e bundle único: ids, hashes, lineage, comandos e resultados registrados sem alegar encerramento. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0005/A0.1/review.json` | `PASS_AUTHOR_VALIDATION` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0005@A0.1` | `IMPLEMENTATION_OWNER` | Criar apenas abstrações mínimas, sem inventar regra de produto. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review pendente, waiver single-owner e rollback;
- vínculo inequívoco com cada `criterion_id`.

## Política de review e rollback

A implementação será preparada para uma sessão posterior `REVIEW_ONLY / READ_ONLY`, focada no diff da FOUND-0005. São permitidas no máximo duas rodadas amplas; após a segunda, somente achados anteriores e linhas corrigidas serão reavaliados. Antes do merge, reverter apenas commits isolados da branch. Depois do merge, usar branch dedicada e PR revisada com `git revert`, preservando evidência e histórico.
