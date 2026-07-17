# Trade-offs aceitos — Fase A

| ID | Decisão | Benefício | Custo/limitação | Condição |
|---|---|---|---|---|
| T01 | Docker Compose antes de Kubernetes | menor complexidade e implantação rápida | escala/HA limitadas | Kubernetes só com evidência operacional |
| T02 | Celery + Redis | ecossistema maduro e workers distintos | sem exactly-once; cancelamento limitado | idempotência, outbox, leasing e cancelamento cooperativo |
| T03 | Monorepo | contratos, docs e código juntos | CI/ownership mais pesados | boundaries e pipelines seletivos |
| T04 | Múltiplos backends de IA | especialização e menor lock-in | integração e benchmark caros | Qwen + LaMa primeiro; demais após gates |
| T05 | COG como artefato canônico | interoperabilidade e windowed reads | escrita/composição mais lentas | formatos temporários não são produto oficial |
| T06 | Overlays imutáveis | auditoria, reversibilidade e comparação | maior storage e composição | princípio não flexibilizável |
| T07 | Router determinístico | previsibilidade e auditabilidade | menor adaptação dinâmica | LLM não escolhe backend no MVP |
| T08 | Keycloak | OIDC, MFA, federação e gestão madura | operação adicional | adapter e observabilidade obrigatórios |

| T09 | Single-host somente para piloto | menor custo inicial | sem HA/SLO de produção | promoção exige classe resiliente |
| T10 | FinOps obrigatório antes de produção | previsibilidade econômica | telemetria e governança adicionais | custo desconhecido bloqueia produção |
| T11 | Exit rehearsal proporcional | reduz lock-in | custo periódico | crítico antes de alegar portabilidade |
| T12 | Error budget governa releases | confiabilidade objetiva | pode reduzir velocidade | segurança/continuidade continuam prioritárias |
| T13 | Privacy gate por deployment | adapta papéis/finalidades reais | esforço jurídico-operacional | sem declaração genérica de conformidade |
| T14 | Kubernetes por evidência | evita complexidade prematura | promoção pode exigir migração posterior | alternativa deve provar controles equivalentes |
