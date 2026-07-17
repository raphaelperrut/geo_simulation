# ADR-070 — Inference Engine, reprodutibilidade e admission control

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** AI
- **Classe:** AI runtime
- **Issues:** GEO-1007, GEO-1201, GEO-1202, GEO-1301, GEO-1501, GEO-2903, FOUND-0041
- **Depende de:** ADR-010, ADR-028, ADR-030, ADR-033, ADR-060, ADR-063
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

Model serving e backends estavam definidos, porém faltava ADR explícito para o inference engine: ambiente, seeds, VRAM, isolamento, cache de modelos, OOM e registro de não determinismo.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- Workers PyTorch/CUDA isolados com manifest e admission control
- Carregar modelos no processo FastAPI
- ComfyUI como runtime produtivo universal
- Executar qualquer checkpoint encontrado no filesystem

## Decisão

- Inference Engine roda em worker GPU separado, atrás de AI Backend Contract. Cada execução fixa model manifest/checkpoint hash, runtime/image digest, precision, device class, parameters e seed quando suportada.
- Admission control estima pixels/VRAM/tempo e reserva capacidade antes do load/dispatch. Model cache é local ao worker e verificável por hash; eviction não altera a decisão de roteamento.
- Backend declara nível de determinismo. Quando seed não garante bitwise result, o fato e as fontes de não determinismo são registrados; reprodução significa ambiente/inputs equivalentes e tolerância definida.
- OOM, timeout e device failure geram erro tipado. Reduzir patch/precision, trocar backend ou fallback só ocorre se previsto no ExecutionPlan/policy e fica auditado.
- Workers isolam processos quando necessário e limpam memória/temporários entre tenants.

## Consequências

- Execuções defensáveis e controle de GPU.
- Warmup/cache impactam latência.
- Nem todo modelo é bitwise determinístico.
- Maior disciplina para promover checkpoints.

## Invariantes e restrições

- Checkpoint sem hash/manifest aprovado não executa em release.
- API não carrega pesos GPU.
- Fallback nunca é silencioso.
- Tenant data temporária não persiste entre execuções sem autorização.

## Migração e rollback

Uma revisão anterior do engine/model permanece selecionável por manifest enquanto suportada. Execuções em curso continuam no plan/digest fixado.

## Evidências e validação

- model manifest verification
- same-seed tolerance test
- OOM/admission tests
- worker isolation/cleanup
- benchmark VRAM/latency/quality

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
