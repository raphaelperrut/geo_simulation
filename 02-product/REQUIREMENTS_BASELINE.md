# Baseline normativa de requisitos — Fase B

**Status:** `APPROVED`  
**Data:** 2026-07-15  
**Autoridade:** prevalece sobre descrições históricas do roadmap quando houver conflito, sem alterar `99-source/`.

## 1. Resultado e escopo

O produto é um SaaS API-first para visualizar fontes geoespaciais permitidas, selecionar AOI, executar edição/simulação assistida por IA, produzir overlays reversíveis e sintéticos, segmentar, vetorizar, analisar e exportar artefatos auditáveis quando a política da fonte permitir.

O catálogo possui 230 issues canônicas aprovadas, com as emendas da Fase B e a matriz `10-audit/PHASE_B_ISSUE_MATRIX.csv`. A rastreabilidade critério por critério está em `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; as dependências por issue estão em `10-audit/PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv`.

## 2. Prioridades e releases

- `MUST-A0`: 56 issues `FOUND-*`; bloqueiam qualquer feature.
- `MUST-MVP`: Sprints 0.1–1.12; núcleo funcional e Beta MVP.
- `MUST-OPS`: controles da Fase 2 necessários ao Release Candidate e operação multi-tenant.
- `CONDITIONAL`: backends/modelos experimentais, promovidos somente por licença, manifesto, benchmark e hardware.
- `ADVANCED`: capacidades avançadas da Fase 3 que não bloqueiam MVP ou RC.
- `MUST-PROD`: Sprint 3.5; obrigatório somente para declaração de produção, incluindo DR, suporte, hardening e cliente GIS opcional.

## 3. Personas e papéis

Personas de uso: editor não técnico, analista GIS/geoespacial, revisor, gestor de projeto/organização, operador/suporte e cliente API/GIS. Papéis canônicos estão em `03-architecture/IDENTITY_MODEL.md`.

## 4. Regras funcionais invariantes

1. base/fonte é imutável; toda edição gera Artifact/overlay derivado;
2. saída sintética é rotulada e não é tratada como observação real;
3. ProviderPolicy é avaliada server-side antes de attestation;
4. Google Satellite baseline é somente visualização;
5. toda execução materializa PromptBundle, ExecutionPlan, WorkflowRun, Operation, Job, TaskAttempt, Artifact e audit trail aplicáveis;
6. router é determinístico e só usa backend aprovado para a capability;
7. retries são idempotentes e não duplicam efeitos/quota;
8. undo/redo cria revisões; não altera artefato-fonte;
9. índices espectrais reais só são calculados quando as bandas exigidas existem; índices RGB são rotulados como aproximações;
10. exportação respeita fonte, tenant, classificação, lineage e política de retenção.

## 5. Limites baseline

- patch de inferência: padrão 1024×1024; máximo 2048×2048, salvo capability mais restritiva;
- ROI sem tiling avançado: até 16.777.216 pixels de origem;
- ROI com GEO-2907: até 1.000.000.000 pixels por workflow, sujeito a quota/custo;
- ROI mínima útil: 8×8 pixels após rasterização, com padding explícito quando aceito;
- upload multipart web: até 5 GiB; assets maiores devem ser registrados por URI/local allowlisted e lidos por janela;
- timeout baseline: 30 min por tile e 4 h por workflow; capability pode reduzir;
- concorrência/quota piloto: conforme GEO-2503 e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`.

## 6. Aceite funcional

Cada critério deve ter oráculo: teste automatizado, evidência de contrato, fixture, benchmark ou revisão humana registrada. Termos como “fluido”, “amigável”, “eficiente”, “real”, “robusto” e “completo” só são aceitos quando vinculados aos critérios quantitativos ou evidências da NFR baseline.

## 7. Impossibilidade e experimentação

Nenhum requisito foi declarado logicamente impossível. Requisitos dependentes de checkpoint, licença, hardware ou qualidade são `CONDITIONAL`, não promessas de disponibilidade. Falha de spike/benchmark desativa a capability sem bloquear o núcleo, salvo quando o backend for explicitamente obrigatório para o release alvo.

## 8. Truncamentos históricos

Os 23 truncamentos do roadmap preservado não são requisitos executáveis. Doze fragmentos ligados diretamente a escopo de issue foram completados normativamente nas respectivas issues; onze fragmentos narrativos permanecem apenas como evidência histórica e não alteram comportamento, prioridade ou aceite.

## 9. Gates

Fase B aprovada libera apenas o planejamento/execução A0. A implementação de produto continua bloqueada até A0.1–A0.4 `PASS` e autorização explícita do Owner.


## 9. Enquadramento DDD aprovado

Os requisitos permanecem os mesmos, mas ownership e linguagem seguem os dez Bounded Contexts da Fase C. A matriz `10-audit/PHASE_C_ISSUE_CONTEXT_MATRIX.csv` resolve as issues que atravessam contextos sem criar aggregates compartilhados.

## 10. Emenda Kimi Planner — ADR-081

GEO-1003 materializa `KIMI-FR-01` a `KIMI-FR-07` e `KIMI-NFR-01`.
PlannerResult validado precede ExecutionPlan; MaskPlan não é Mask Artifact;
PromptPlan deve ser compilado em PromptBundle; Qwen só executa após todos os
gates. Falta de contexto visual retorna `VISUAL_CONTEXT_REQUIRED`, e fallback
nunca é silencioso.

## 11. Emenda de provenance sintética — ADR-082

GEO-2304 materializa `PROV-FR-01` a `PROV-FR-07` e `PROV-NFR-01` a
`PROV-NFR-03`. Export de `AI_MODIFIED_VISUAL_IMAGE` exige provenance
machine-readable, C2PA/profile, hard binding e invisible-watermark soft binding
antes da publicação; falha é bloqueante. Artifact SHA-256 cobre os bytes finais
e DeliveryManifest referencia a attestation sem duplicação divergente.

AI-edited é distinto de fully AI-generated e preserva modified-region/mask
lineage quando disponível. O verificador oferece estados explícitos e tutorial;
`PROVENANCE_NOT_DETECTED` ou `UNVERIFIED` nunca prova autenticidade. Watermark
em pixels é proibida em raster analítico/científico e todo retorno segue
privacy/retention vigentes.
