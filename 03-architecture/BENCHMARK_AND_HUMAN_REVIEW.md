# Política de benchmark e revisão humana

Benchmarks separam métricas técnicas, semânticas e operacionais. O conjunto mínimo inclui outside-mask, alpha leakage, edge quality, prompt adherence, runtime, VRAM, mudança fora do contexto permitido, preservação estrutural, consistência de escala, textura repetitiva, sombras incoerentes, continuidade em bordas, estabilidade entre seeds, revisão humana cega e taxa de rejeição.

Resultados são segmentados por template, backend, model manifest, resolução, tipo de máscara e classe de cena. Revisores cegos não veem backend/seed. Publicação de template estável falha quando regressão ultrapassa limiar aprovado.
