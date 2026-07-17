# Definition of Done

Uma tarefa só está concluída quando:

- requisito aprovado e critérios demonstrados;
- ownership, tenancy e autorização aplicáveis verificados;
- lint, typecheck, testes, contract tests e doctor relevantes passam;
- nenhum mock/fallback é descrito como integração real;
- contratos, ADRs, schemas, migrations e documentação afetados atualizados;
- eventos/outbox, idempotência e estados testados quando aplicáveis;
- artefatos possuem hash, lineage, classificação e referência geoespacial aplicável;
- logs/traces/diagnóstico permitem rastrear a execução sem expor segredos;
- licença, policy, segurança e supply chain gates passam;
- mudança isolada, revisão independente e rollback demonstrado/documentado;
- matriz de rastreabilidade e status foram atualizados.

## Gate adicional da Fase F

Além dos itens acima, a issue e o sprint devem possuir review no padrão da Fase F: dependências satisfeitas; arquivos dentro do ownership; impactos de API, banco, frontend, geo e IA explicitados; testes e artefatos anexados; cada critério ligado a um oráculo; reviewer independente; rollback verificado. Campo não aplicável deve ser `N/A` justificado.

## Gate adicional da Fase G

Para promoção a produção, a entrega também demonstra: budget/custo unitário; capacidade e headroom; queue age/fairness/reconciliation; restore dentro de RPO/RTO; migration/rollback; SLI/SLO/error budget; threat/privacy review; decisão de RIPD; portabilidade/exit; e owner/runbook de cada alerta. Evidência planejada não é `PASS` operacional.
