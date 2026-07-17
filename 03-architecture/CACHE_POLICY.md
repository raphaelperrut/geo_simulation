# Política normativa de cache

Todo cache declara: cache key canônica, escopo de tenant, TTL, invalidação, limite, ProviderPolicy, classificação de sensibilidade e métricas.

| Cache | Chave mínima | Regra |
|---|---|---|
| tiles | tenant + artifact hash + z/x/y + render params | descartável; COG é fonte canônica |
| previews | tenant + artifact hash + profile | TTL curto; sem ampliar direitos da fonte |
| patches | tenant + input hash + window + CRS | só quando ProviderPolicy permite |
| model cache | model manifest + checkpoint_hash + runtime | nunca usa `latest` |
| remote responses | provider policy snapshot + normalized URL + headers permitidos | limitado por `maximum_cache_ttl` |
| COG range | tenant + artifact hash + byte range | não compartilha dados cross-tenant |
| capabilities | registry version + backend health epoch | invalida em mudança de manifest/health |

Caches não são evidência autoritativa, não contêm secrets e são elimináveis sem perda de estado de negócio.
