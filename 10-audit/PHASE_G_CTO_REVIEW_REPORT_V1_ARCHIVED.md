# Fase G — CTO Review

- **Produto:** GeoSaaS de edição, simulação e análise geoespacial assistida por IA
- **Data:** 2026-07-16
- **Base revisada:** Fases A–F revalidadas; 35 sprints; 229 issues; 80 ADRs atuais
- **Parecer executivo:** `GO_WITH_CONDITIONS / GO_PILOT`
- **Produção:** `NO_GO CURRENTLY`
- **Implementação:** permanece bloqueada até A0 PASS; produção exige gates adicionais da Fase G

## 1. Parecer de investimento

O desenho é tecnicamente coerente e possui boa base de contratos, DDD, rastreabilidade, idempotência, artifacts, geoespacial, IA e segurança. Entretanto, a versão recebida ainda não permitia uma decisão de investimento completa: não respondia de forma verificável quanto custa, qual topologia sustenta o SLO de produção, como sair de fornecedores/runtimes, nem como operacionalizar LGPD e incidentes.

Após as correções desta fase, o repositório está apto a iniciar A0 e um piloto controlado. Não está apto a declarar prontidão de produção, SLA, custo unitário, conformidade LGPD ou escala. Essas afirmações dependem de benchmark, preços reais, restore, game day, security/privacy evidence e exit rehearsal.

## 2. Respostas às perguntas do CTO

### Existe gargalo?

Sim. Os candidatos primários são GPU/VRAM, idade da fila, I/O e crescimento de object storage, consultas geoespaciais/índices, geração de tiles e projeção de auditoria/outbox. Foram definidos SLI, headroom, saturação, storage pressure e gatilhos de escala. O gargalo real será determinado por benchmark, não por opinião.

### Existe lock?

Locks globais são proibidos. O padrão é optimistic concurrency; transações não aguardam GPU/rede/storage. Permanecem locks locais legítimos para migration, model load por hash e publicação compare-and-set, todos com timeout, métricas e teste de contenção.

### Existe dependência escondida?

A revisão identificou risco de dependência implícita em CUDA/PyTorch, IdP, broker, object API, checkpoints/licenças, dados de referência, operadores e credenciais pessoais. A estratégia de saída agora exige owner, contrato, hash, fallback e rehearsal.

### Existe vendor lock-in?

Sim, mesmo com open source. O risco é controlado por OpenAPI/event contracts, COG/STAC/OGC, S3-compatible objects, modelo canônico de identidade, AIBackend/ModelManifest, OCI/SBOM e exit rehearsal. Lock-in residual deve ser aceito explicitamente quando houver vantagem econômica/técnica.

### Escala?

API, tile service e workers podem escalar independentemente. Banco, object storage, identidade e observabilidade são stateful e exigem planejamento próprio. `PILOT_SINGLE_HOST` não sustenta a alegação de produção 99,5%; `PRODUCTION_RESILIENT` exige failure domains separados, restore e game day.

### Quanto custa?

Ainda não há resposta monetária confiável: não existem preços contratados nem benchmarks do workload real. Isso é registrado como condição, não mascarado. O ADR-077 estabelece TCO, custo por job/MPx, desperdício e budget gates. Produção é bloqueada enquanto estiver `UNPRICED/UNBENCHMARKED`.

### GPU?

Workers GPU são separados da API, com ModelManifest, estimate/admission, classes de device, headroom de VRAM, OOM tipado, fallback e benchmark por backend/modelo/precisão. Nenhum modelo é “suportado em produção” apenas porque carregou em uma GPU de desenvolvimento.

### Latência?

API, tiles e submissão já possuem SLO. A Fase G adiciona fila/dispatch/reconciliation e exige percentis de runtime/publicação. Objetivos de fila são internos e provisórios até benchmark.

### Fila?

Celery/Redis permanece aceitável no piloto porque o workflow autoritativo está no Postgres. Foram adicionados fairness, filas por classe, idade, retry budget, quarentena, reconciliação e reconstrução após perda do broker. RabbitMQ ou outro broker só será adotado por evidência.

### Backup?

A cobertura inclui banco/PITR, objetos, identidade, configuração, chaves, registries, tombstones/legal holds e auditoria. Restore integrado tem sequência e reconciliação. Backup sem restore trimestral não conta como controle.

### Migração e rollback?

Expand/migrate/contract, compatibilidade N/N-1, app rollback sem downgrade destrutivo, model/config rollback e feature flags com TTL. Produção exige rehearsal com dados representativos.

### Auditoria?

O ledger append-only sanitizado é adequado; logs não o substituem. A Fase G mantém reconciliação outbox→ledger, acesso separado, hashes de evidência e correção compensatória.

### Observabilidade?

OpenTelemetry e IDs ponta a ponta já existiam. Foram adicionados SLI, error budget, freeze policy, alert ownership e runbooks. Produção exige dashboards/alert drills, não apenas instrumentação no código.

### Segurança?

A base cobre secrets, supply chain, SSRF, tenancy e criptografia. A Fase G adiciona threat model consolidado, incident tabletop, classificação de deployment e bloqueio de conteúdo restrito em IA externa.

### LGPD?

A versão recebida era insuficiente. Agora há inventário de tratamento, papéis, finalidade/base, privacy by design, titular, RIPD, incidente, fornecedores e transferência. Isso é baseline; cada deployment ainda precisa produzir evidência e decisão jurídica própria.

### Rollback e versionamento?

SemVer, major público, compatibilidade de eventos/artifacts e depreciação já estavam bem definidos. A Fase G liga esses controles ao gate de investimento e exige rollback drill de app, schema, modelo e configuração.

## 3. Achados

Foram registrados 18 achados: 4 blockers, 11 high e 3 medium. Todos receberam resolução documental; 10 continuam como condições de evidência antes de produção. Consulte `PHASE_G_FINDINGS.csv`.

## 4. Correções materiais

1. criado padrão formal de CTO Review e semântica GO/NO-GO;
2. criado ADR-077 para FinOps/TCO/unit economics;
3. criado ADR-078 para portabilidade e exit strategy;
4. criado ADR-079 para classes de deploy, SRE, capacidade e error budget;
5. criado ADR-080 para privacy engineering/LGPD/RIPD/incidentes;
6. separado formalmente piloto single-host de produção resiliente;
7. criados padrões de capacidade/custo, resiliência, portabilidade e LGPD;
8. adicionadas matrizes de controles, riscos e investimento;
9. adicionados gates de queue age, headroom, OOM, storage pressure, restore e game day;
10. criado validator da Fase G com regressão A–F.

## 5. Riscos residuais

- custo real e capacidade GPU desconhecidos até benchmark/cotação;
- disponibilidade real desconhecida até implantação resiliente e game day;
- restore/migration/rollback não executados;
- segurança e privacidade não validadas em runtime;
- dependência residual de CUDA/modelos/licenças;
- operação e suporte ainda sem equipe/SLA comprovados.

Esses riscos não impedem A0/piloto, mas impedem produção e promessa comercial.

## 6. Decisão final

| Escopo | Decisão |
|---|---|
| Prosseguir para A0 | `GO` |
| Construir piloto limitado | `GO_WITH_CONDITIONS` |
| Comprar capacidade de produção | `NO_GO` até benchmark/TCO |
| Declarar SLO 99,5% | `NO_GO` até topologia resiliente/game day |
| Processar dados pessoais/restritos em produção | `NO_GO` até privacy/security gates |
| Declarar baixo vendor lock-in | `NO_GO` até exit rehearsal |
| Lançamento produtivo | `NO_GO CURRENTLY` |

## 7. Evidências

- `06-quality/CTO_REVIEW_STANDARD.md`;
- `06-quality/CAPACITY_COST_AND_FINOPS.md`;
- `06-quality/OPERATIONAL_RESILIENCE_STANDARD.md`;
- `06-quality/VENDOR_PORTABILITY_AND_EXIT.md`;
- `06-quality/PRIVACY_SECURITY_LGPD_STANDARD.md`;
- ADR-077–080;
- `PHASE_G_FINDINGS.csv`;
- `PHASE_G_CONTROL_MATRIX.csv`;
- `PHASE_G_RISK_HEATMAP.csv`;
- `PHASE_G_INVESTMENT_GATE_MATRIX.csv`;
- `validate_phase_g.py` e `phase-g-validation.json`.
