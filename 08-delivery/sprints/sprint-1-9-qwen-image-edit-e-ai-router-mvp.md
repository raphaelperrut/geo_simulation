# Sprint 1.9 — Kimi Planner, máscara e Qwen Image Edit via AI Router

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 1
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** NÃO
- **Issues relacionadas:** GEO-0801, GEO-1001, GEO-1002, GEO-1003, GEO-1004, GEO-1201, GEO-1202, GEO-1203
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.

## Emenda normativa — Fase A revalidada

> AI Router só pode ser implementado após Capability Registry e Execution Plan Specification v1. Seleção é determinística, fallback limitado e backend efetivo é mostrado e auditado.

## Emenda normativa — ADR-081

> O resultado de fechamento demonstra Kimi Planner → PlannerResult validado →
> ExecutionPlan → MaskPlan → SAM/SAMGeo → Mask Artifact → PromptPlan →
> PromptBundle → AI Router → Qwen Image Edit. `kimi-k3-in-c` é candidato
> textual/local `EXPERIMENTAL`; Kimi não é requisito direto dos demais backends.

## Resultado do sprint

Primeira edição IA real do SaaS, planejada por contrato, mascarada por
segmentação e executada por Qwen via AI Router com lineage completo.

## Contexto de produto

### Persona

Usuário editor / analista não técnico

### História de usuário

Como usuário, quero escrever uma instrução simples e obter uma edição visual dentro da AOI selecionada.

### Contexto

O MVP precisa separar planejamento semântico, máscara e edição real. O planner,
o segmentador e o editor são selecionados por capabilities e manifests
independentes; fallback é explícito.

### Caso de uso

Usuário seleciona área e escreve “transformar área em pátio pavimentado”; o
Kimi Planner produz PlannerResult validado, SAM/SAMGeo materializa a máscara e
Qwen Image Edit retorna o patch editado via AI Router.

## Escopo de execução

Planejar por contrato, materializar máscara sem duplicar SegmentationService,
compilar PromptBundle, admitir Qwen, executar edição e registrar lineage.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-0801](../issues/GEO-0801.md) | PARCIAL | SegmentationService — integração antecipada | MaskPlan → SAM/SAMGeo → Mask Artifact; hardening e encerramento permanecem em 2.3. |
| [GEO-1001](../issues/GEO-1001.md) | INTEGRAL | Implementar EditRouter | regras testadas, fallback e registro da decisão. |
| [GEO-1002](../issues/GEO-1002.md) | INTEGRAL | Matriz operação × backend | remove→LaMa, add/replace→Qwen/PowerPaint, path→SDXL+ControlNet, refine→LaMa/Qwen, land-use→Qwen/Text2Earth. |
| [GEO-1003](../issues/GEO-1003.md) | INTEGRAL | Integrar AI Planner Kimi K3 | PlannerResult, orchestration, admission, provenance e benchmark. |
| [GEO-1004](../issues/GEO-1004.md) | INTEGRAL | Router audit | engine escolhido, motivos, fallbacks, parâmetros e versão. |
| [GEO-1201](../issues/GEO-1201.md) | INTEGRAL | Selecionar versão e licença | licença verificada, VRAM documentada e ADR registrado. |
| [GEO-1202](../issues/GEO-1202.md) | INTEGRAL | Adapter QwenImageEditBackend | recebe patch, máscara, prompt, retorna imagem e roda sem mock. |
| [GEO-1203](../issues/GEO-1203.md) | INTEGRAL | Quick Edit | instrução natural, variações, escolha do usuário e overlay. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `AI`
- **Bounded Contexts envolvidos:** `AI`, `Editing`, `Segmentation`
- **Escopo:** `DOMAIN`
- **Issues cross-context:** GEO-0801;GEO-1001;GEO-1002;GEO-1003;GEO-1004;GEO-1201;GEO-1202;GEO-1203

| Partição | Issues |
|---|---:|
| AI | 6 |
| Editing | 1 |
| Segmentation | 1 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/contexts/ai`, `/contexts/editing`, `/apps/web`, `/apps/api`, `/apps/worker-cpu`, `/apps/worker-gpu`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

Qwen Image Edit ou equivalente local, PyTorch, CUDA opcional, FastAPI, worker GPU, Pillow/OpenCV.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

Integração IA, adapters, GPU inference, roteamento de backend, prompt engineering operacional.

## Validação obrigatória

```bash
make lint && make test && make doctor
```

## Regra de passagem

testar, documentar, commitar e garantir rollback antes do próximo sprint.

## Instruções ao Tech Lead

Antes de abrir tarefas de implementação:

- [ ] confirmar o escopo literal de cada issue e sua cobertura integral/parcial;
- [ ] identificar dependências reais no código e nos contratos, sem inferir requisitos novos;
- [ ] atribuir ownership de arquivos para evitar conflitos entre agentes;
- [ ] definir testes e evidências para cada critério de aceite;
- [ ] registrar qualquer ambiguidade ou truncamento material como blocker de refinamento;
- [ ] planejar rollback e integração antes de iniciar execução paralela;
- [ ] não declarar o sprint concluído enquanto todas as issues e critérios aplicáveis não estiverem demonstrados.

## Checklist de encerramento

- [ ] todas as issues do sprint possuem evidência verificável;
- [ ] critérios de aceite atendidos;
- [ ] lint, typecheck, testes e `doctor` aprovados;
- [ ] documentação e contratos afetados atualizados;
- [ ] artefatos, logs e metadados rastreáveis;
- [ ] revisão independente concluída;
- [ ] rollback demonstrado ou documentado;
- [ ] status do sprint atualizado somente após integração.

## Trecho-fonte integral

<details>
<summary>Mostrar conteúdo literal do roadmap v1.7</summary>

## Sprint 1.9 — Qwen Image Edit e AI Router MVP

*Feito:* Não feito  

*Issues relacionadas:* GEO-1001, GEO-1002, GEO-1004, GEO-1201, GEO-1202, GEO-1203  

*Persona:* Usuário editor / analista não técnico  

*História de usuário:* Como usuário, quero escrever uma instrução simples e obter uma edição visual dentro da AOI selecionada.  

*Contexto:* O MVP precisa de um backend real de edição. O router deve ser simples, auditável e inicialmente direcionado ao Qwen ou backend local equivalente.  

*Caso de uso:* Usuário seleciona área e escreve “transformar área em pátio pavimentado”; sistema executa Qwen Image Edit e retorna patch editado.  

*Tarefa:* Selecionar versão/licença do Qwen, implementar adapter, integrar ao worker, criar EditRouter simples e registrar decisão de roteamento.  


*Issues detalhadas:*


- **GEO-1001 — Implementar EditRouter:** regras testadas, fallback e registro da decisão.

- **GEO-1002 — Matriz operação × backend:** remove→LaMa, add/replace→Qwen/PowerPaint, path→SDXL+ControlNet, refine→LaMa/Qwen, land-use→Qwen/Text2Earth.

- **GEO-1004 — Router audit:** engine escolhido, motivos, fallbacks, parâmetros e versão.

- **GEO-1201 — Selecionar versão e licença:** licença verificada, VRAM documentada e ADR registrado.

- **GEO-1202 — Adapter QwenImageEditBackend:** recebe patch, máscara, prompt, retorna imagem e roda sem mock.

- **GEO-1203 — Quick Edit:** instrução natural, variações, escolha do usuário e overlay.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Primeira edição IA real do SaaS, integrada ao pipeline geoespacial.  

*Skills:* Integração IA, adapters, GPU inference, roteamento de backend, prompt engineering operacional.  

*Tecnologias:* Qwen Image Edit ou equivalente local, PyTorch, CUDA opcional, FastAPI, worker GPU, Pillow/OpenCV.  

*Arquivos/destinos:* `/packages/ai-backends/qwen`, `/services/worker-gpu`, `/packages/domain/router`, `/docs/adr/backend-qwen.md`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-1-9-qwen-image-edit-e-ai-router-mvp.md`](../../10-audit/phase-f-reviews/sprint-1-9-qwen-image-edit-e-ai-router-mvp.md)
- **Ocorrências revisadas:** `8`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
