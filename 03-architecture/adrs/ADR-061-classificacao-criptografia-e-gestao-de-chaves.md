# ADR-061 — Classificação de dados, criptografia e gestão de chaves

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** PLATFORM
- **Classe:** Security / data protection
- **Issues:** FOUND-0048, FOUND-0049, GEO-2304, GEO-2803
- **Depende de:** ADR-014, ADR-015, ADR-020, ADR-036, ADR-049
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

Segredos e supply chain estavam cobertos, mas faltava decisão sobre classificação de conteúdo, criptografia em trânsito/repouso, chaves e propagação da classificação aos derivados.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- Classificação explícita + encryption at rest/in transit
- Confiar apenas no isolamento de rede
- Criptografar somente backups
- Uma chave compartilhada embutida na aplicação

## Decisão

- Cada Artifact/dataset relevante carrega classificação de acesso (`internal`, `restricted` ou policy-specific) e origem semântica separada (`observed`, `synthetic`, `derived`). Derivados não reduzem classificação sem decisão autorizada.
- Todo tráfego externo e entre componentes fora do host confiável usa TLS. Banco, object storage, backups e volumes de produção usam encryption at rest da plataforma.
- Segredos e chaves ficam em secret manager/KMS ou mecanismo equivalente de produção; aplicação recebe credenciais mínimas e rotacionáveis. Nenhuma chave é armazenada no repositório, imagem ou Artifact.
- Assinatura/hash garante integridade; criptografia não substitui authorization, tenancy ou audit.

## Consequências

- Proteção consistente e export gates melhores.
- Operação de rotação/backup de chaves.
- Classificação precisa ser propagada em workflows.
- Ambiente local usa substituto documentado, nunca segredo de produção.

## Invariantes e restrições

- Synthetic/observed não são confundidos com nível de sigilo.
- Derivado herda a classificação mais restritiva dos inputs/policy.
- Logs/audit não contêm material secreto.
- Perda de KMS é tratada no DR.

## Migração e rollback

Mudança de provider KMS preserva envelope/versionamento de chaves. Recriptografia é workflow auditado e não altera Artifact hash sem criar nova representação quando aplicável.

## Evidências e validação

- tests de propagation
- TLS/config checks
- secret scanning
- key rotation drill
- backup/restore com chaves

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
