# Capacidade, custo, GPU e FinOps

- **Status:** `APPROVED AS PLANNING BASELINE`
- **Data:** 2026-07-16
- **ADR:** ADR-077 e ADR-079
- **Limite:** preços reais e throughput permanecem `UNPRICED/UNBENCHMARKED` até medição e cotação

## 1. Modelo de demanda

Toda previsão usa as dimensões abaixo, sem reduzir carga a “usuários simultâneos”:

| Dimensão | Unidade | Fonte |
|---|---:|---|
| usuários ativos concorrentes | usuários | telemetria/forecast |
| submissões | jobs/min | API/usage ledger |
| pixels de entrada e saída | MPx/dia | Artifact/ComputeBudget |
| tempo GPU | GPU-s/job e GPU-s/MPx | benchmark |
| pico de VRAM | MiB/job | backend estimate + medição |
| tempo CPU | CPU-s/job | worker metrics |
| amplificação temporária | bytes temporários/byte fonte | pipeline benchmark |
| armazenamento durável | GiB/mês | Artifact Registry |
| egress | GiB/mês | delivery/tiles/export |
| idade de fila | segundos | broker + estado autoritativo |

A baseline existente continua válida para piloto: 25 usuários concorrentes, 2 jobs GPU concorrentes, 8 CPU, 50 jobs em fila, 250 GiB e 100 milhões de pixels/dia. Esses limites são quotas iniciais, não prova de capacidade.

## 2. Fórmulas normativas

```text
GPU_h_month = successful_jobs × avg_gpu_seconds / 3600 × (1 + retry_waste_ratio)
CPU_h_month = successful_jobs × avg_cpu_seconds / 3600
Storage_GiB_month = durable_average + temporary_average + backup_average
TCO_month = fixed_platform + gpu_h×gpu_rate + cpu_h×cpu_rate
            + storage×storage_rate + egress×egress_rate
            + observability + backup + licenses + allocated_operations
Cost_successful_job = TCO_attributed / successful_jobs
Cost_successful_MPx = TCO_attributed / successful_output_MPx
```

Custos de retry, OOM, outputs rejeitados, cache miss e artefato órfão são contabilizados como desperdício, não ocultados no custo fixo.

## 3. Gate econômico

Produção é `NO_GO` enquanto qualquer item estiver desconhecido:

- preço efetivo por GPU-h/CPU-h/GiB/egress/backup;
- throughput e VRAM p50/p95 por backend, modelo, precisão, patch e resolução;
- taxa de sucesso, retry, OOM e rejeição de qualidade;
- crescimento de storage e custo de retenção/auditoria;
- custo operacional humano e janela de suporte;
- orçamento mensal e custo unitário máximo aprovado pelo Owner.

Após calibração, regressão superior a 20% no custo por MPx ou job, sem ganho aprovado de qualidade/SLO, bloqueia promoção.

## 4. Classes de GPU

| Classe | Uso | Regra |
|---|---|---|
| `DEV` | desenvolvimento e teste reduzido | não qualifica produção |
| `PILOT` | workloads aprovados dentro do envelope medido | exige headroom ≥20% de VRAM p95 |
| `PROD` | catálogo de backends/modelos homologados | exige benchmark, fallback e spare capacity |
| `BATCH_LARGE` | ROI/tiling extensivo | fila separada, deadline e orçamento explícito |

Nenhuma classe é definida apenas pelo nome comercial da placa. O `ModelManifest` registra device class, runtime, precisão e limites. O admission control rejeita execução se o p95 previsto mais headroom exceder VRAM/capacidade disponível.

## 5. SLI de capacidade

- `gpu_utilization`, `gpu_memory_used`, `gpu_oom_total`, `model_load_seconds`;
- `queue_depth`, `oldest_job_age`, `queue_wait_seconds`, `dispatch_failures`;
- `job_runtime_seconds`, `success_ratio`, `retry_ratio`, `cancel_latency`;
- `temporary_storage_amplification`, `orphan_bytes`, `gc_lag`;
- `cost_per_job`, `cost_per_mpx`, `waste_cost_ratio`.

## 6. Gatilhos de escala

- queue wait viola objetivo em duas janelas consecutivas;
- utilização sustentada acima de 85% sem headroom;
- OOM acima de 0,5% ou retry técnico acima de 2%;
- storage acima de 75% exige plano; acima de 85% bloqueia novos jobs não prioritários;
- banco/tiles/API violam SLO por saturação e não por erro funcional;
- RPO/RTO não são alcançáveis na topologia atual.

Gatilho não implica automaticamente Kubernetes; exige escolher a menor mudança que restaure SLO, isolamento, custo e recuperação.

## 7. Cenários obrigatórios de benchmark

- ROI pequeno interativo;
- ROI médio com preview/publicação;
- ROI grande com tiling/overlap/mosaicagem;
- concorrência multi-tenant;
- cache quente e frio;
- falha/OOM/retry/cancelamento;
- exportação e leitura por janela COG;
- degradação de storage, broker e backend GPU.

## 8. Saída do benchmark

Cada execução produz dataset, versão, model/checkpoint, GPU/runtime, parâmetros, número de repetições, percentis, custo calculado, qualidade, erros, logs e hash de evidência. Média isolada não aprova capacidade.

<!-- PHASE_G_V2_COST_START -->
## 9. TCO cloud versus on-premises — revalidação v2

O estudo apresenta três cenários `LOW/BASE/HIGH` e horizonte mínimo de 36 meses.

**Cloud:** compute/GPU on-demand, reservado e preemptível; storage por classe; snapshots/backup; egress; NAT/load balancer; observabilidade; support plan; licenças; impostos/contrato e operação humana.

**On-premises:** CAPEX anualizado de servidores/GPU/storage/rede/UPS; vida útil e valor residual; energia medida e PUE/cooling; espaço/rack; garantia/suporte; peças/spares; depreciação/obsolescência; indisponibilidade; operação humana e conectividade.

```text
Annualized_CAPEX = (purchase + installation + spares - residual_value) / useful_life_years
Energy_month = measured_kW × 24 × 30 × tariff × PUE
OnPrem_TCO = Annualized_CAPEX/12 + energy + cooling + space + network + support + operations
Cloud_TCO = compute + GPU + storage + backup + egress + edge + observability + support + operations
```

O relatório inclui sensibilidade de volume, taxa, utilização, retry/waste, retenção e egress; ponto de equilíbrio comprar×alugar; lead time de aquisição; capacidade de reposição e risco de obsolescência. Preço não medido permanece `UNKNOWN`, nunca zero.

## 10. Qualificação GPU ampliada

Medir cold/warm start, load/unload, residência simultânea de modelos, fragmentação de VRAM, batch/tiling, precisão/quantização, throughput e qualidade, compatibilidade driver/CUDA/PyTorch, energia/térmica/throttling, ECC quando aplicável, spare capacity, disponibilidade de hardware e prazo de reposição. O catálogo `PROD` exige envelope por backend+checkpoint+runtime+device class, não por nome comercial da placa.
<!-- PHASE_G_V2_COST_END -->
