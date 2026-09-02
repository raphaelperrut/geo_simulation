# Fase E — Relatório de Revalidação v2

- **Produto:** GeoSaaS de simulação, edição e análise geoespacial assistida por IA
- **Data:** 2026-07-15
- **Entrada:** pacote `Fase_E_Especificacoes_Aprovada_v1`
- **Status:** `COMPLETE / REVALIDATED / APPROVED`
- **Parecer:** aprovada após correção de 8 lacunas de conformidade; implementação funcional continua `NOT_STARTED` e bloqueada até A0 PASS

## 1. Parecer executivo

A especificação original atendia materialmente aos temas solicitados e possuía documentação extensa, ownership DDD e schemas válidos. A revalidação, entretanto, identificou diferenças entre “estar documentado” e “ser mecanicamente verificável”. Foram corrigidos todos os achados sem reduzir escopo nem declarar capacidades funcionais inexistentes.

A Fase E passa a possuir seis especificações normativas, 22 JSON Schemas Draft 2020-12, 22 fixtures válidos, 22 inválidos, dez mensagens wire do AIBackend, 16 fixtures de perfil de Artifact, exemplo YAML com hash recalculado, golden vector e oito testes negativos semânticos.

## 2. Achados e resoluções

| ID | Achado | Severidade | Correção | Status |
|---|---|---:|---|---|
| E-RV-01 | `AI_BACKEND.md` definia entradas/saídas, mas só havia schema do descriptor | BLOCKER | criado `ai-backend-invocation.schema.json` com request/response dos cinco métodos | RESOLVED |
| E-RV-02 | existiam apenas 6 dos 10 cenários necessários e não eram validados | HIGH | adicionadas as 10 mensagens completas e validação obrigatória de todas | RESOLVED |
| E-RV-03 | Artifact Contract declarava 8 perfis, mas somente COG possuía fixture | HIGH | corpus com 8 válidos + 8 inválidos, um par por perfil | RESOLVED |
| E-RV-04 | `signature_required=true` não exigia referência de assinatura em quatro schemas | HIGH | condicionais adicionadas a AIBackend, EditCase, Template e Artifact | RESOLVED |
| E-RV-05 | gates de lifecycle estavam no Markdown, mas não nos schemas | HIGH | condições para APPROVED, DEPRECATED, RETIRED, BLOCKED e AVAILABLE | RESOLVED |
| E-RV-06 | validator não aplicava `FormatChecker` e YAML aceitava chaves duplicadas | MEDIUM | validação de formatos e loader YAML com unicidade de chaves | RESOLVED |
| E-RV-07 | `covered_fields` omitia campos críticos e hashes dos exemplos eram placeholders | BLOCKER | cobertura crítica obrigatória, hashes reais JSON/YAML e golden vector | RESOLVED |
| E-RV-08 | conformance do Protocol verificava apenas métodos async e não negative semantics | MEDIUM | exatamente cinco métodos públicos + oito mutations obrigatoriamente rejeitadas | RESOLVED |

## 3. Escopo confirmado

### 3.1 Prompt Bundle

Mantém documento técnico extenso com estrutura JSON/YAML, SemVer, assinatura, SHA-256/JCS, herança simples, composição determinística, Template compilation, validação em camadas e backward compatibility. A revalidação tornou a integridade demonstrável: a própria política de cobertura entra no hash, os fixtures possuem digests calculados e há golden vector independente.

### 3.2 Edit Case Registry

Estados, ciclo de vida, workflow, schema funcional, validação, versionamento, rollback e artifacts permanecem definidos. O schema agora fecha semanticamente `APPROVED`, `DEPRECATED`, `RETIRED` e `BLOCKED`, além de assinatura requerida.

### 3.3 AI Router / AIBackend

O port continua exatamente `supports() → estimate() → execute() → validate() → publish()`. O descriptor e o binding Python são complementados por wire schema único para as dez mensagens. Qwen, LaMa, SAM e ControlNet continuam adapters, nunca variantes do domínio.

### 3.4 Template Contract e Lifecycle

O Template Contract permanece separado do lifecycle. Slots, fragments, herança, composição, compilação, outputs, policy e conformance são cobertos; lifecycle passa a exigir gates mínimos mecanicamente verificáveis, inclusive `blocked_reason`.

### 3.5 Artifact Contract

COG, GeoTIFF, Mask, Vector, Audit, Report, Thumbnail e Preview estão discriminados no schema e agora possuem conformance individual. `AVAILABLE` exige validação `PASSED`; COG exige media type canônico; Mask exige referência geoespacial; assinatura requerida exige referência.

Emenda vigente ADR-082: Artifact Contract v2.1 mantém os oito perfis e adiciona
conformance de provenance sintética. Visual AI-modified publicável exige
marking/C2PA/hard binding/soft binding/self-verification/DeliveryManifest
válidos; raster analítico é aceito sem watermark em pixels.

## 4. Evidências executáveis

- `05-contracts/schemas/ai-backend-invocation.schema.json`;
- `05-contracts/examples/scenarios/*-{request,response}.json`;
- `05-contracts/examples/scenarios/artifact-profiles/{valid,invalid}/`;
- `05-contracts/examples/conformance/prompt-bundle-hash-vector.json`;
- `10-audit/validate_phase_e.py`;
- `10-audit/phase-e-validation.json`;
- `10-audit/PHASE_E_SPECIFICATION_MATRIX.csv`.

## 5. Resultado quantitativo

- especificações: 6;
- schemas: 22;
- fixtures gerais válidos/inválidos: 22/22;
- mensagens AIBackend: 10/10;
- perfis Artifact com pares positivo/negativo: 8/8;
- negative mutations semânticas: 8/8 rejeitadas;
- validators legados A–D: PASS;
- validator E revalidado: PASS;
- ciclos ou regressões introduzidos: 0.

## 6. Riscos residuais

Os contratos estão prontos para orientar A0, mas bibliotecas criptográficas/JCS, adapters de modelos, storage real, parsers geoespaciais, telemetria e quality gates ainda precisam ser implementados e testados contra bytes reais. Nenhum fixture constitui evidência de capacidade produtiva.

## 7. Parecer final

**Fase E aprovada e revalidada.** Não restam pendências documentais ou de conformance identificadas no escopo solicitado. A próxima etapa permanece A0.1; nenhuma feature funcional foi iniciada ou liberada por esta revisão.
