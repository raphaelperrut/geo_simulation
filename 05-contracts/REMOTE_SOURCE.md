# Remote Source Gateway Contract v1

- **Status:** `APPROVED`
- **Versão normativa:** `1.0.0`
- **JSON Schema:** [`schemas/remote-source.schema.json`](schemas/remote-source.schema.json)
- **ADR:** ADR-024

## Controle de SSRF

Toda URL de WMS, WMTS, XYZ ou COG HTTP passa exclusivamente pelo `RemoteSourceGateway`. É proibido usar `requests.get()` ou cliente HTTP equivalente diretamente sobre URL fornecida pelo usuário.

O gateway bloqueia IP privado, loopback, link-local, metadata services e esquemas não HTTP(S); faz resolução DNS controlada, revalida após cada redirect, limita redirects, resposta e tempo, sanitiza headers e pode exigir egress proxy. Allowlist, denylist, decisão de política e auditoria são obrigatórias.
