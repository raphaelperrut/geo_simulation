# Política de segurança

## Relato

Não abra issue pública contendo vulnerabilidade, credencial, dado pessoal ou informação operacional sensível. Use o canal privado definido pelo Owner do repositório ou o recurso de private vulnerability reporting quando habilitado.

## Escopo

Inclui código, workflows, containers, dependências, modelos, dados, uploads, autenticação, autorização, multi-tenancy, object storage, filas e infraestrutura.

## Regras

- nunca enviar secrets ao repositório;
- não usar dados reais/restritos em reproduções sem autorização;
- preservar evidência técnica de forma minimizada;
- comunicar imediatamente risco de isolamento entre tenants;
- não publicar exploit funcional fora do canal autorizado;
- mudanças de segurança exigem review independente e rollback.

A política detalhada está em `06-quality/PRIVACY_SECURITY_LGPD_STANDARD.md`.
