# Fase E — Relatório de Especificações

- **Produto:** GeoSaaS de simulação, edição e análise geoespacial assistida por IA
- **Data:** 2026-07-15
- **Fonte de entrada:** repositório aprovado e revalidado nas Fases A–D
- **Status:** `COMPLETE / REVALIDATED / APPROVED`
- **Parecer:** especificações aprovadas para orientar a implementação A0; implementação funcional continua não iniciada

## 1. Parecer executivo

A Fase E foi concluída. Os conceitos que permaneciam resumidos ou implícitos foram convertidos em uma suíte normativa, versionada, producer-owned e testável. O conjunto inclui documentos extensos, JSON Schemas Draft 2020-12, fixtures válidos/inválidos, exemplo YAML, cenários de interface, binding Python de referência, matriz de rastreabilidade e validator automatizado.

A aprovação é documental e contratual. Ela não declara que compiladores, adapters, registries, storage ou pipelines já existem. As issues de implementação permanecem `NOT_STARTED` e continuam bloqueadas pela sequência A0.

## 2. Escopo realizado

### 2.1 Prompt Bundle v2

O resumo anterior foi substituído por uma especificação detalhada que cobre:

- estrutura canônica;
- JSON normativo e YAML de autoria segura;
- Slot Type System;
- artifact bindings e policy snapshots;
- routing/postprocess hints e quality checks;
- hash SHA-256 sobre JSON canônico RFC8785-JCS;
- assinatura detached JWS/COSE;
- herança simples, composição determinística e precedência;
- pipeline de compilação;
- validação estrutural, semântica, referencial, política, operacional e de integridade;
- versionamento e migração v1→v2;
- backward/forward compatibility;
- revogação, replay, segurança e conformance.

O documento possui 700+ linhas e equivalência aproximada a um documento técnico de cerca de 20 páginas, considerando tabelas, exemplos e blocos normativos.

### 2.2 Edit Case Registry v2

Foram especificados:

- estados `DRAFT`, `EXPERIMENTAL`, `REVIEW`, `APPROVED`, `DEPRECATED`, `RETIRED` e `BLOCKED`;
- transições e gates;
- workflow de governança;
- schema de operações, inputs, outputs, templates e políticas;
- validação em camadas;
- SemVer e imutabilidade;
- rollback por bloqueio, restauração de default e versão corretiva;
- artifacts de evidência;
- eventos, auditoria e migração v1→v2.

### 2.3 AI Backend Contract v2

Foi criado contrato uniforme e independente de modelo. Todo adapter implementa exatamente:

```text
supports()
estimate()
execute()
validate()
publish()
```

O contrato define entrada, saída, invariantes, erro, idempotência, retry, cancelamento, progresso, segurança, compatibilidade e conformance de cada método. Qwen, LaMa, SAM e ControlNet passam a ser implementações atrás do mesmo port. Um `Protocol` Python de referência comprova a forma sem transformar Python no wire contract.

### 2.4 Template Contract v1

Foi criado documento autônomo, separado do lifecycle, com:

- slots e defaults determinísticos;
- fragments tipados;
- engine de render seguro;
- herança simples e composição;
- merge strategies e policy monotônica;
- router/postprocess hints;
- quality checks e output bindings;
- compiler pipeline;
- compatibility, fixtures, golden hash e conformance.

O Template Lifecycle foi elevado à v2 e permanece responsável por estados, gates, depreciação, bloqueio e rollback.

### 2.5 Artifact Contract v2 / emenda vigente v2.1

O contrato foi ampliado para perfis explícitos de:

- COG;
- GeoTIFF;
- Mask;
- Vector;
- Audit;
- Report;
- Thumbnail;
- Preview.

Também define envelope comum, storage URI opaca, integridade, metadata geoespacial, lineage tipado, lifecycle, staging/validation/publication, compare-and-set, retenção, exclusão, segurança e migração v1→v2.

A ADR-082 evolui o contrato vigente para v2.1 sem criar nova especificação:
`content_provenance_class` e `synthetic_provenance` tornam marcação C2PA/hard
binding/watermark soft binding fail-closed para visual AI-modified, preservando
raster analítico sem perturbação de pixels e ligando Artifact ao DeliveryManifest.

## 3. Achados e resoluções

| ID | Achado | Severidade | Resolução | Status |
|---|---|---:|---|---|
| E-01 | PromptBundle era resumo de 16 linhas | BLOCKER | especificação v2 completa | RESOLVED |
| E-02 | JSON/YAML e canonicalização não definidos | HIGH | JSON canônico + YAML seguro | RESOLVED |
| E-03 | hash e assinatura sem cobertura normativa | HIGH | JCS/SHA-256/JWS-COSE | RESOLVED |
| E-04 | herança/composição sem precedência | HIGH | herança simples + merge strategies | RESOLVED |
| E-05 | Registry sem workflow/rollback executável | BLOCKER | máquina de estados e rollback | RESOLVED |
| E-06 | backends acopláveis a modelos específicos | BLOCKER | AIBackend uniforme de cinco métodos | RESOLVED |
| E-07 | estimate/validate/publish ausentes | HIGH | contratos separados por método | RESOLVED |
| E-08 | Template Contract inexistente | BLOCKER | documento/schema/fixtures criados | RESOLVED |
| E-09 | lifecycle misturava forma e estado | MEDIUM | separação Template Contract/Lifecycle | RESOLVED |
| E-10 | Artifact Contract não discriminava formatos | BLOCKER | oito type profiles normativos | RESOLVED |
| E-11 | compatibilidade v1→v2 não definida | HIGH | tabelas e regras de migração | RESOLVED |
| E-12 | ausência de validator específico | HIGH | `validate_phase_e.py` | RESOLVED |
| E-13 | release copies poderiam divergir do owner | HIGH | sync ampliado para docs/schemas/resources | RESOLVED |
| E-14 | interface sem binding demonstrável | MEDIUM | Protocol Python reference-only | RESOLVED |
| E-15 | rastreabilidade dispersa | MEDIUM | matriz E-SPEC-001–006 | RESOLVED |

## 4. Versionamento

A evolução é intencionalmente incompatível nos contratos que eram apenas resumos:

- Prompt Bundle: `1.0.0 → 2.0.0`;
- Edit Case Registry: `1.0.0 → 2.0.0`;
- AI Backend: `1.0.0 → 2.0.0`;
- Template Lifecycle: `1.0.0 → 2.0.0`;
- Artifact Contract: `1.0.0 → 2.0.0`;
- Template Contract: novo `1.0.0`.

Como o código funcional ainda não existe, a mudança major é adotada antes de criar consumidores. Mesmo assim, foram documentadas regras de migração e tratamento de registros legados.

## 5. Ownership DDD

- `AI`: PromptBundle e AIBackend;
- `Catalog`: EditCase, Template e TemplateLifecycle;
- `Storage`: Artifact;
- `05-contracts`: release registry gerado/sincronizado.

Nenhum contrato transfere ownership de aggregate. Consumers usam snapshot, ID opaco, evento ou port publicado.

## 6. Evidências

- suíte: `05-contracts/PHASE_E_SPECIFICATION_SUITE.md`;
- matriz: `10-audit/PHASE_E_SPECIFICATION_MATRIX.csv`;
- schemas: 22 no release registry, sendo 7 recursos mecânicos diretamente associados às 6 especificações da Fase E;
- fixtures válidos/inválidos: 22/22;
- YAML: `05-contracts/examples/yaml/prompt-bundle.yaml`;
- cenários: `05-contracts/examples/scenarios/`;
- Protocol: `05-contracts/reference/ai_backend_protocol.py`;
- validator: `10-audit/validate_phase_e.py`;
- resultado: `10-audit/phase-e-validation.json`.

## 7. Riscos residuais

1. Schemas não substituem testes semânticos contra storage, Catalog, Router e backends reais.
2. RFC8785/JWS/COSE ainda precisam de bibliotecas escolhidas e golden vectors na implementação.
3. Estimativas de custo/latência dependerão de telemetria real.
4. Profiles de COG/Vector/Report exigirão ferramentas concretas e hardening de parsers.
5. Qwen, LaMa, SAM e ControlNet só serão declarados suportados após adapters e conformance harness reais.

Esses riscos não bloqueiam a aprovação da especificação, mas bloqueiam alegações de capacidade implementada.

## 8. Próxima etapa

A próxima etapa de implementação continua sendo A0.1, seguida por A0.2/A0.3 e A0.4. A Fase E reduz ambiguidade do A0.3, mas não altera a regra `IMPLEMENTATION: BLOCKED UNTIL A0 PASS`.

## 9. Revalidação v2

Uma auditoria independente posterior encontrou lacunas entre a qualidade documental e a conformidade executável. Todas foram corrigidas sem alterar as seis decisões contratuais principais. O parecer vigente e detalhado está em `10-audit/PHASE_E_REVALIDATION_REPORT_V2.md`. A suíte agora inclui wire schema do AIBackend, dez mensagens completas, corpus dos oito perfis de Artifact, gates condicionais de lifecycle/assinatura, hashes verificados e validator fortalecido.
