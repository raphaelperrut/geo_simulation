# Modelo normativo de identidade

**ADRs:** ADR-007, ADR-014 e ADR-015.

- `Principal`: identidade autenticada usada pelos casos de uso;
- `UserIdentity`: vínculo interno entre subject OIDC e usuário;
- `OrganizationMembership`: vínculo temporal entre Principal, tenant, organização e roles;
- service accounts: principals não humanos com client credentials, escopo mínimo, rotação e auditoria;
- papel de plataforma: `platform_admin`;
- papéis de organização/projeto: `owner`, `admin`, `project_manager`, `editor`, `analyst`, `viewer`;
- API valida issuer, audience, assinatura, expiração e tenant; autorização é server-side por tenant, organização, projeto, recurso e ProviderPolicy.

`owner` controla ciclo de vida e delegação da organização; `admin` administra membros/configuração sem transferir ownership; `project_manager` administra projetos; `editor` cria edições; `analyst` executa análises e revisões; `viewer` é leitura. Capacidades, não nomes de papel isolados, governam autorização fina.

Identidade e scoping existem desde a primeira migration. A UI administrativa do Sprint 2.9 apenas gerencia estruturas já presentes.
