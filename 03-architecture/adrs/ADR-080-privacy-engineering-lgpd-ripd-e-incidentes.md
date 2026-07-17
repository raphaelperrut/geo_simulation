# ADR-080 — Privacy engineering, LGPD, RIPD e incidentes

- **Status:** Accepted
- **Data:** 2026-07-16
- **Decisores:** Owner, CTO/Tech Lead e Security/Legal
- **Fase:** G — CTO Review
- **Escopo:** PLATFORM
- **Classe:** Privacy and compliance architecture
- **Issues:** FOUND-0024, FOUND-0048, FOUND-0049, GEO-2502, GEO-2802, GEO-3105, GEO-3304
- **Depende de:** ADR-014, ADR-015, ADR-021, ADR-036, ADR-049, ADR-061, ADR-062, ADR-072
- **Supersede / Amends:** Amends ADR-036, ADR-061 e ADR-072
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

Retenção, segurança, classificação e offboarding existiam, mas LGPD aparecia de forma dispersa e sem inventário de tratamento, decisão de RIPD, fluxo de titular, papéis contratuais, transferência ou prazo operacional de incidente.

## Drivers

- aplicar privacy by design sem declarar conformidade prematura;
- separar dados técnicos de dados pessoais e sensíveis;
- tornar solicitações, incidentes e retenção executáveis;
- controlar fornecedores, transferências e uso de dados em IA.

## Opções avaliadas

- baseline de privacy engineering e governance gate
- tratar LGPD apenas em política jurídica externa
- presumir que imagens geoespaciais não são pessoais
- registrar conteúdo completo em logs/auditoria

## Decisão

Adotar `06-quality/PRIVACY_SECURITY_LGPD_STANDARD.md`. Cada deployment define papéis e registro de tratamento; conteúdo geoespacial é classificado pelo contexto. Tratamento de alto risco exige decisão documentada de RIPD. Incidentes seguem clock, triagem, evidência e comunicação conforme norma vigente. Serviço externo de IA é negado por padrão para conteúdo restrito.

## Consequências

- maior segurança jurídica e operacional;
- necessidade de owner, processo e documentação por deployment;
- algumas finalidades/integrações podem ser bloqueadas;
- conformidade depende de execução e contratos, não apenas software.

## Invariantes e restrições

- dados pessoais não entram em logs/prompts externos por padrão;
- finalidade secundária e treinamento exigem decisão explícita;
- controlador/operador não são inferidos automaticamente;
- exclusão respeita legal hold, backup e tombstones;
- incidente preserva cadeia de custódia e comunicação.

## Migração e rollback

Introduzir classificação e registro de tratamento de forma aditiva. Dados sem classificação são tratados no nível mais restritivo até revisão. Rollback não pode remover controles de acesso, retenção, auditabilidade ou obrigações de incidente.

## Evidências e validação

- data inventory e treatment register;
- decisão/RIPD quando aplicável;
- DSAR tabletop/E2E;
- incident tabletop e prazo medido;
- supplier/transfer register;
- privacy/security review independente.

## Rastreabilidade

- padrão: `06-quality/PRIVACY_SECURITY_LGPD_STANDARD.md`;
- fontes oficiais listadas no padrão;
- relatório: `10-audit/PHASE_G_CTO_REVIEW_REPORT.md`;
- alteração material exige ADR sucessor.

<!-- PHASE_G_V2_ADR080_START -->
## Revalidação da Fase G v2

Cada deployment mantém labels de handling e registro de residência/egress; elas não substituem classificação oficial. Conteúdo `RESTRICTED` nega IA externa por padrão. O threat model inclui arquivos geoespaciais, archives e modelos/checkpoints não confiáveis, com limits, driver allowlist, sandbox e safe serialization. Evidência de LGPD expira quando finalidade, dados, fornecedor, transferência ou norma muda.
<!-- PHASE_G_V2_ADR080_END -->
