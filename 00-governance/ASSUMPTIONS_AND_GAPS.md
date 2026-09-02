# Hipóteses, lacunas e gates

## Decidido na Fase A

- baseline atual: 81 ADRs registrados (80 `Accepted`, 1 `Superseded`) e 16 contratos arquiteturais núcleo;
- bounded contexts, monorepo, dependency direction e ownership;
- multi-tenancy desde a primeira migration e Keycloak;
- UoW + Transactional Outbox;
- WorkflowRun/Operation/Job/TaskAttempt;
- Artifact Contract, COG, Remote Source Gateway e ProviderPolicy;
- PromptBundle, Edit Case Registry, Template Lifecycle;
- AI Backend, Capability Registry, Routing, ExecutionPlan, QualityGate e ModelManifest;
- observabilidade, segurança, API-first, migrations e DR como invariantes.

## Resolvido na Fase B

Requisitos verificáveis, personas/papéis, prioridades — incluindo `MUST-PROD` —, SLO interno, limites de arquivo/ROI, RPO/RTO, quotas, retenção e critérios quantitativos foram aprovados. A revalidação completou 12 escopos historicamente truncados e adicionou rastreabilidade por critério e por dependência. Regras comerciais/contratuais externas continuam fora de escopo e não são presumidas.

## Proibido presumir

- disponibilidade/licença/compatibilidade de checkpoints ou fontes;
- direito de captura, retenção, edição, treinamento, exportação ou publicação;
- superioridade de backend experimental;
- que arquitetura aprovada equivale a funcionalidade implementada;
- que métricas visuais equivalem a validade cartográfica ou operacional.

## Gate atual

Arquitetura e requisitos estão aprovados, mas implementação funcional permanece bloqueada até A0.1–A0.4 PASS. Hipótese pode gerar spike; não pode ser reescrita como requisito concluído.
