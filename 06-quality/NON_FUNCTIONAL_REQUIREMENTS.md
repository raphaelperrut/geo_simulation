# Requisitos não funcionais aprovados — Fase B

## SLO operacional interno

Não constitui SLA comercial.

| Métrica | Piloto | Produção |
|---|---:|---:|
| Disponibilidade mensal do plano de controle | 99,0% | 99,5% |
| API não pesada p95 | ≤ 750 ms | ≤ 500 ms |
| Aceite de submissão de job p95 | ≤ 2 s | ≤ 2 s |
| Tile/preview warm p95 | ≤ 2 s | ≤ 1,5 s |
| Primeiro evento de progresso | ≤ 5 s | ≤ 5 s |
| RPO | ≤ 24 h | ≤ 1 h |
| RTO | ≤ 8 h | ≤ 4 h |

Carga de referência: 25 usuários concorrentes no piloto e 100 em produção, sem contar inferência GPU; perfil exato deve acompanhar o benchmark.

## Qualidade geoespacial

- CRS, eixo, transform, shape, bounds, resolução, nodata, dtype e semântica de pixel válidos em 100% dos artefatos publicáveis;
- alinhamento do output com a grade-fonte: erro ≤ 0,5 pixel;
- pixels fora da máscara mais feather/dilatação declarados não podem ser alterados no produto composto, tolerância de 1 LSB apenas após codificação;
- área nodata fora da AOI não pode aumentar;
- COG publicável passa validador e leitura por janela;
- export vetorial preserva CRS e geometria válida ou registra reparo explícito.

## Qualidade de IA

- invariantes técnicos e policy gates: 100% de aprovação;
- cada template/backend aprovado requer ao menos 30 casos representativos no scorecard;
- baseline semântica: ≥ 80% das avaliações cegas como “aceitável sem retrabalho crítico” e zero falha crítica de política/lineage;
- output reprovado não é publicado automaticamente; revisão humana permanece disponível;
- experimental não entra no release gate do núcleo.
- **KIMI-NFR-01:** `kimi-k3-in-c` permanece `EXPERIMENTAL` até benchmark real
  do projeto medir latência, throughput, RAM, storage, cold start e custo
  operacional; medições upstream isoladas não promovem o backend.
- **PROV-NFR-01:** watermark em visual imagery preserva CRS, transform,
  dimensions, band semantics, nodata, alpha e footprint; algoritmo/profile só
  é promovido após benchmark real de imperceptibilidade e qualidade.
- **PROV-NFR-02:** robustez do detector/soft binding é benchmarkada contra
  recompressão/re-encoding, resize e crop no profile declarado; thresholds não
  são definidos sem medição factual.
- **PROV-NFR-03:** verificação aplica privacy/retention vigentes, minimiza system
  provenance retornada e não expõe personal provenance data desnecessária.

## UX e erros

- ações locais de desenho/swap/opacidade respondem em até 100 ms p95 no workstation de referência e mantêm ≥ 30 FPS em overlay 2048×2048;
- erro amigável contém código estável, resumo, ação de recuperação e correlation id; não expõe stack trace, segredo ou token;
- fluxos críticos são operáveis por teclado, possuem labels e contraste verificável;
- estados vazios, loading, timeout, cancelamento e retry são explicitamente representados.

## Segurança e isolamento

- zero tolerância a leitura/escrita cross-tenant em testes negativos;
- secrets fora do repositório e redigidos de logs/bundles;
- RemoteSourceGateway bloqueia redes internas, esquemas não permitidos, redirects inseguros e payloads acima do limite;
- imagens, dependências e modelos têm hash/manifest/SBOM e scanning aplicável;
- produção falha fechada se mock/fake estiver ativo no fluxo principal.

## Quotas e retenção

- default piloto por organização: 2 GPU concorrentes, 8 CPU concorrentes, 50 jobs em fila, 250 GiB storage, 100 milhões de pixels/dia;
- temporários/previews: 24 h; intermediários de job bem-sucedido: 7 dias; falhos/diagnóstico: 30 dias;
- logs: 90 dias; traces: 30 dias; auditoria sanitizada: 5 anos; backups: 35 dias; legal hold: sem TTL;
- dados de projeto permanecem enquanto ativos e entram em janela de exclusão de 30 dias após solicitação autorizada, respeitando legal hold e backups.

## Observabilidade e recuperação

- correlation/trace/workflow/operation/job/attempt ids propagados;
- alertas para erro 5xx, fila, GPU, storage, falha de outbox, GC e restore;
- restore integrado trimestral e antes de promoção relevante de infraestrutura;
- release exige rollback e replay idempotente demonstrados.
