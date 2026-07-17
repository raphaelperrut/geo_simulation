# Resolução de sobreposições e redundâncias — Fase B

## Ocorrências repetidas no roadmap

A repetição histórica é preservada, mas somente uma responsabilidade de implementação é atribuída.
### GEO-0004

- Sprint 0.1 é owner de implementação da CI; Sprint 0.2 apenas valida em ambiente reproduzível e não recria workflows.

### GEO-0005

- Sprint 0.1 registra a decisão API-first; Sprint 0.3 verifica conformidade e documentação, sem novo ADR concorrente.

### GEO-0201

- Sprint 0.1 cria scaffold mínimo; Sprint 0.2 valida health/doctor; Sprint 1.2 implementa API persistente, versionada e contratos finais. Cada etapa entrega evidência distinta.

### GEO-0202

- Sprint 0.1 sobe dependência local; Sprint 0.2 valida PostGIS/migrations; Sprint 1.2 cria schema de negócio e repositórios. Não duplicar migrations.

### GEO-2304

- Sprint 1.11 entrega pacote mínimo de auditoria do MVP; Sprint 2.8 o estende com comparação/relatório avançado mantendo compatibilidade e sem segundo formato concorrente.

### GEO-2406

- Sprint 2.2 entrega registry, persistência, busca e versionamento; Sprint 2.9 entrega UX, favoritos/recentes e histórico por usuário/projeto sobre a mesma API.

### GEO-2705

- Sprint 0.2 cria smoke harness parcial; Sprint 1.11 completa matriz geoespacial e integra ao release gate.

### GEO-2902

- Sprint 2.11 entrega otimização suficiente para RC; Sprint 3.4 mede e estende para workloads grandes, sem reimplementar tile service.

### GEO-2903

- Sprint 2.11 entrega políticas de fila para RC; Sprint 3.4 calibra concorrência/timeout para escala e mantém o mesmo scheduler.

### GEO-2905

- Sprint 2.11 entrega registro local seguro e windowed; Sprint 3.4 valida/otimiza para assets de escala, sem endpoint duplicado.

### GEO-2906

- Sprint 2.11 entrega endpoints e policy/audit; Sprint 3.4 valida cache, tiling e performance em escala sobre os mesmos registros.

### GEO-2907

- Sprint 2.11 entrega baseline funcional de tiling/overlap para RC; Sprint 3.4 amplia escala, benchmark e mosaicagem robusta, preservando contratos.

## Redundâncias sem repetição de ID

- **GEO-3103/GEO-3105:** implementação no Beta e revalidação/hardening no gate operacional.
- **GEO-0306/GEO-2201:** componente cartográfico versus integração ao fluxo de resultado.
- **GEO-1604/GEO-2404:** decisão de uma geração versus UX de múltiplas variações.

Nenhum item é removido; o segundo requisito reutiliza o primeiro e possui evidência distinta.


## Regra transversal A0 `FOUND-*` × produto `GEO-*`

Issues `FOUND-*` materializam contratos, boundaries, schemas, policies e gates arquiteturais; issues `GEO-*` implementam ou operacionalizam capacidades do produto depois de A0. Não há segunda autoridade normativa nem implementação duplicada. Em particular:

- `FOUND-0044` define o contrato/taxonomia de erros; `GEO-2606` integra códigos, mensagens e recuperação aos fluxos do produto.
- `FOUND-0045` define o pacote diagnóstico; `GEO-2605` implementa geração, sanitização e entrega operacional do bundle.
- `FOUND-0046` define convenções de logs; `GEO-2601` instrumenta serviços, workers e correlação ponta a ponta.
- `FOUND-0051` fixa API-first/versionamento; `GEO-0005` documenta a decisão no roadmap e `GEO-0207` materializa os contratos HTTP do produto.
- `FOUND-0015/0016` definem identidade/tenancy; `GEO-0101`, `GEO-2501` e `GEO-2502` implementam entidades e UX/administração sem recriar o modelo.

A matriz de issues deve interpretar qualquer semelhança cross-phase por esta regra: A0 é definição/conformance; produto é implementação/integração.
