# Segurança, privacidade e LGPD — baseline de CTO

- **Status:** `APPROVED AS GOVERNANCE BASELINE`
- **Data:** 2026-07-16
- **ADR:** ADR-080
- **Observação:** não constitui parecer jurídico nem declaração de conformidade

## 1. Escopo de dados pessoais

O produto trata, no mínimo, dados de conta, memberships, identificadores de sessão, IP/device telemetry, atores de auditoria e suporte. Prompts, geometrias, rótulos, uploads, imagens e metadados podem conter dados pessoais ou sensíveis conforme conteúdo, contexto e possibilidade de identificação. O sistema não presume que “dado geoespacial” é anônimo.

## 2. Papéis

- controlador, operador, suboperador e encarregado são definidos por contrato e operação, não pelo código;
- cada deployment mantém owner jurídico e técnico, canal do titular e lista de operadores/suboperadores;
- operador informa incidente ao controlador sem demora injustificada e fornece evidências necessárias;
- acesso administrativo e suporte são autorizados, temporários e auditados.

## 3. Registro de tratamento

Cada finalidade registra: categoria de dado/titular, origem, finalidade, hipótese legal, necessidade, compartilhamento, localização/transferência, retenção, controles, owner, sistema e destino de descarte. Nova finalidade ou uso de dados para treinamento exige revisão específica; uso secundário silencioso é proibido.

## 4. Privacy by design

- minimização e campos allowlisted;
- tenant isolation e least privilege;
- criptografia em trânsito/repouso e rotação de chaves;
- pseudonimização quando identidade direta não é necessária;
- retenção e exclusão verificáveis, incluindo tombstones em restore;
- prompts/logs/traces não recebem conteúdo pessoal completo por padrão;
- export/download usa policy, classificação, expiração e auditoria;
- dados de produção não entram em ambiente de desenvolvimento sem processo aprovado.

## 5. Titulares

O deployment deve suportar recepção, verificação de identidade, triagem e resposta a solicitações aplicáveis de confirmação/acesso, correção, informação sobre compartilhamentos, portabilidade, eliminação/anonimização/bloqueio e revisão de tratamento automatizado. Exceções legais, legal hold e impossibilidade técnica são decididas e registradas pelo controlador.

## 6. RIPD

A decisão de elaborar RIPD é obrigatoriamente registrada antes de tratamento de alto risco. O RIPD contém tipos de dados, operações/finalidades, metodologia, segurança, necessidade/proporcionalidade, riscos aos titulares, salvaguardas, retenção, compartilhamentos e transferências. A baseline segue a orientação oficial da ANPD de avaliar RIPD quando o tratamento puder gerar alto risco.

## 7. Incidentes

- clock inicia no conhecimento do incidente pelo controlador;
- triagem identifica confirmação, dados pessoais, titulares, risco/dano, contenção e evidência;
- incidente comunicável possui owner executivo/jurídico e comunicação à ANPD e titulares no prazo regulamentar vigente;
- baseline atual considera três dias úteis para comunicação e até vinte dias úteis para complementação fundamentada quando aplicável, conforme Resolução CD/ANPD nº 15/2024;
- cadeia de custódia, decisões, mensagens e mitigação são preservadas;
- simulação de incidente ocorre ao menos anualmente e antes de lançamento com dados restritos.

## 8. Transferência e fornecedores

Transferência internacional e suboperadores exigem inventário, base/mecanismo válido, avaliação de segurança, cláusulas, localização, retenção e exit plan. O uso de serviço de IA externo é `DENY` por padrão para conteúdo restrito até decisão de policy e contrato.

## 9. Segurança

Threat model usa, no mínimo: spoofing, tampering, repudiation, information disclosure, denial of service, privilege escalation, SSRF, cross-tenant access, supply-chain compromise, prompt/data exfiltration, model poisoning e insecure deserialization. Controles incluem MFA, secret manager, egress policy, SBOM/provenance, scanning, hardening, backup imutável, logging sanitizado e resposta a incidente.

## 10. Fontes normativas consultadas

- Lei nº 13.709/2018 — LGPD, texto compilado;
- ANPD — orientações sobre Relatório de Impacto à Proteção de Dados Pessoais;
- Resolução CD/ANPD nº 15/2024 — Comunicação de Incidente de Segurança;
- Resolução CD/ANPD nº 18/2024 — atuação do encarregado;
- Resolução CD/ANPD nº 19/2024, com alterações vigentes — transferência internacional.

<!-- PHASE_G_V2_SECURITY_START -->
## 11. Labels de handling, residência e soberania

Labels internas: `PUBLIC`, `INTERNAL`, `PERSONAL`, `SENSITIVE_PERSONAL` e `RESTRICTED`. Elas orientam controles do produto e **não substituem classificação oficial da organização ou legislação específica**. Cada deployment registra país/região de banco, objetos, backups, logs, suporte e subprocessadores; localização/controle de chaves; egress; transferências e decisão sobre IA externa. `RESTRICTED` bloqueia provider/IA externa e egress não aprovado por padrão.

## 12. Entradas geoespaciais e modelos não confiáveis

Uploads e fontes remotas são tratados como hostis: limites de tamanho/pixels/bandas/metadata, timeout, leitura por janela, archive traversal, symlink/path traversal, decompression/zip bombs, XML entity, SSRF, driver allowlist GDAL, parser sandbox e quotas de CPU/RAM/disk. Checkpoints/modelos exigem hash, licença, origem e formato seguro; desserialização executável/pickle não confiável é proibida sem sandbox e aprovação explícita.

## 13. Vulnerability management

Nenhum lançamento ocorre com vulnerabilidade explorável `CRITICAL` ou `HIGH` em caminho exposto sem exceção temporária assinada. Baseline: critical — triagem/containment em 24 h e correção/mitigação em até 7 dias; high — 30 dias; medium — 90 dias. Exceção possui compensating control, owner e validade. Secrets/key compromise executa revoke/rotate drill.

## 14. Atualidade normativa

A baseline foi reconferida em 2026-07-16 nas páginas oficiais da ANPD. O prazo de três dias úteis e complementação fundamentada em até vinte dias úteis permanece associado à Resolução CD/ANPD nº 15/2024. A Resolução nº 19/2024 consta vigente com retificação de 18/08/2025. Mudança normativa aciona `GWP-014` e expira a evidência jurídica/operacional aplicável.
<!-- PHASE_G_V2_SECURITY_END -->
