# Resolução das alternativas tecnológicas do roadmap

Os arquivos de sprint preservam o texto original. Para implementação, prevalece o baseline:

- “MapLibre ou OpenLayers” → MapLibre GL JS.
- “Zustand/Redux” → TanStack Query + Zustand.
- “MinIO/S3 opcional” → contrato S3; MinIO local.
- “Redis opcional” → Redis obrigatório para Celery na topologia inicial.
- “Celery/RQ/Arq” → Celery.
- “ComfyUI API ou Diffusers” → Diffusers; ComfyUI apenas experimental.
- “auth provider/JWT” → Keycloak OIDC; JWT validado pela API.
- “rio-cogeo opcional” → rio-cogeo para COG.
- “Fiona” → Pyogrio preferencial; Fiona apenas compatibilidade.
- “Kubernetes/Compose” → Compose endurecido inicialmente.

Em caso de conflito entre trecho extraído e baseline, o baseline/ADR aceito prevalece.
