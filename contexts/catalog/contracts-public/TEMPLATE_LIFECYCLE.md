# Template Lifecycle Specification v2

- **Status:** `APPROVED — PHASE E`
- **Versão normativa:** `2.0.0`
- **Owner semântico:** Bounded Context `Catalog`
- **JSON Schema:** [`schemas/template-lifecycle.schema.json`](schemas/template-lifecycle.schema.json)
- **Template content contract:** [`TEMPLATE_CONTRACT.md`](TEMPLATE_CONTRACT.md)
- **ADR:** ADR-027

## 1. Escopo

Este contrato governa estados, transições, aprovação, compilação, publicação, depreciação, bloqueio e retirada de versões de template. A estrutura de slots, fragments, herança, composição, hints, checks e outputs pertence ao Template Contract.

## 2. Estados

`DRAFT → EXPERIMENTAL → REVIEW → APPROVED → DEPRECATED → RETIRED`; `BLOCKED` interrompe qualquer estado ativo.

- versões `DRAFT` podem ser alteradas antes de receber version/hash de publicação;
- ao entrar em `EXPERIMENTAL`, a versão torna-se imutável e correções criam nova versão;
- `REVIEW` congela evidence set;
- `APPROVED` exige conformance, benchmark, policy e assinatura;
- `DEPRECATED` mantém resolução para consumidores existentes e indica substituto/janela;
- `RETIRED` impede novos PromptBundles;
- `BLOCKED` impede seleção/compilação conforme escopo do incidente e exige `blocked_reason` não vazio.

## 3. Gates de promoção

Promoção exige, conforme estado:

- owner e approvers;
- Template Contract válido;
- Edit Case compatível;
- fixtures/golden PromptBundle;
- capability/backend elegível;
- benchmark/quality profile;
- license/policy/sensitivity;
- threat review para templates sensíveis;
- migration e rollback;
- evidence artifacts;
- assinatura/hash.

## 4. Compatibilidade

Mudança incompatível incrementa major. Alterar prompt de modo observável, slot obrigatório, output oficial, quality threshold bloqueante, policy ou merge semantics exige nova versão e revisão. Versão publicada nunca é sobrescrita.

## 5. Templates sensíveis

Templates `SENSITIVE` ou `RESTRICTED` exigem owner, human review configurado, synthetic metadata, tenant/audience scope, export policy, logs redigidos e aprovação explícita. Feature flag isolada não promove template.

## 6. Rollback

Rollback bloqueia a versão problemática e restaura o default para uma versão ainda aprovada ou publica corrective version. Histórico e bundles existentes não são apagados. O Registry e eventos informam a mudança.

## 7. Conformance

Testes devem cobrir todas as transições, gates ausentes, immutability, deprecation window, block/unblock, retirement, rollback e compatibilidade com o Template Contract/PromptBundle.


## 8. Regras mecanicamente impostas

O JSON Schema v2 impõe gates mínimos por estado: `APPROVED` exige reviews `PASS`, evidência, `effective_from` e rehearsal de rollback; `DEPRECATED` exige datas de depreciação/retirada; `RETIRED` exige `retire_at`; `BLOCKED` exige `blocked_reason`. Gates externos, como validade criptográfica da assinatura, continuam sendo validações referenciais.
