# Quality Gate Contract v1

- **Status:** `APPROVED`
- **Versão normativa:** `1.0.0`
- **JSON Schema:** [`schemas/quality-gate.schema.json`](schemas/quality-gate.schema.json)
- **ADR:** ADR-032

Quality gates separam qualidade técnica, semântica e operacional. Além de outside-mask, leakage, edge quality, prompt adherence, runtime e VRAM, devem suportar mudança fora do contexto permitido, preservação estrutural, consistência de escala, textura repetitiva, sombras incoerentes, continuidade em bordas, estabilidade entre seeds, revisão humana cega e taxa de rejeição.

Override, quando permitido, registra ator, papel, justificativa e evidência. Nenhuma publicação sensível no MVP é automática sem política explícita.
