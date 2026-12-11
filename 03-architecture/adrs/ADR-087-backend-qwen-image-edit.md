# ADR-087 — Backend Qwen Image Edit

- **Status:** Accepted
- **Data:** 2026-12-11
- **Decisores:** Owner (@raphaelperrut)
- **Fase:** Arquitetura — emenda controlada pós-Fase G
- **Escopo:** AI
- **Classe:** AI / model policy
- **Issues:** GEO-1201
- **Depende de:** ADR-033, ADR-081, ADR-062, ADR-070
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A GEO-1201 seleciona a versão do editor de imagem do sprint 1.9. O PC alvo
informado pelo Owner tem NVIDIA RTX 4060 Laptop, 8188 MiB de VRAM, driver
572.83 e CUDA 12.8. A RAM disponível ainda precisa ser medida. A VM do projeto
tem 4 vCPU, 11 GiB de RAM e nenhuma GPU e fica fora do teste de execução.

## Drivers

- Licença compatível com SaaS e proveniência verificável dos pesos e do loader.
- Edição de pixels separada do planejamento semântico conforme ADR-081.
- Perfil de memória e qualidade a comprovar no hardware alvo.

## Opções avaliadas

- **Qwen-Image-Edit-2511:** escolhido. Base de aproximadamente 20 bilhões de
  parâmetros, repositório de 57,7 GB e pipeline `QwenImageEditPlusPipeline`
  conforme a seleção documentada pelo Owner em 2026-12-10. O cabeçalho do
  model card oficial declara Apache-2.0. [Model card](https://huggingface.co/Qwen/Qwen-Image-Edit-2511) · [Arquivos oficiais](https://huggingface.co/Qwen/Qwen-Image-Edit-2511/tree/main)
- **Qwen-Image-2.1:** rejeitado. Lançamento de setembro de 2026 com componente
  visual de 7B segundo a avaliação do Owner. A Qwen Research License limita o
  uso a pesquisa e avaliação e exige licença separada para uso comercial.
  Reavaliar somente se a licença mudar. [Model card e licença](https://huggingface.co/Qwen/Qwen-Image-2.1#license)
- **Qwen-Image-Edit e Qwen-Image-Edit-2509:** candidatos a fallback. Cada
  versão exige verificação própria de licença e admissão explícita.

## Decisão

Adotar `Qwen/Qwen-Image-Edit-2511` sob Apache-2.0 para `image.edit.v1`.
A allowlist valida separadamente `license` e `runtime_engine.license` do
loader (Diffusers ou um eventual loader GGUF). A política admite Apache-2.0
e nega explicitamente Qwen Research License. Licenças desconhecidas são
negadas por padrão. [Licença do Diffusers](https://github.com/huggingface/diffusers/blob/main/LICENSE)

A escolha tem status `VIABILIDADE_A_PROVAR`.

| Camada | VRAM | Evidência | Observação |
|---|---:|---|---|
| BF16 | ≥24 GB | ESTIMATIVA | Pesos oficiais na precisão original. |
| FP8 | ~16 GB | ESTIMATIVA | Quantização de terceiros exige registro de derivado. |
| GGUF Q4 | ~11–12 GB | ESTIMATIVA | Acima dos 8188 MiB disponíveis. |
| GGUF Q2_K | ~8 GB | ESTIMATIVA | Arquivo de ~7 GB, qualidade reduzida e offload de encoder e VAE para RAM. |

As faixas são estimativas comunitárias fornecidas pelo Owner, sem medição
do projeto. A camada Q2_K é o mínimo estimado para experimentar com 8 GB,
abaixo do perfil ideal. O orçamento de RAM para offload permanece a medir na
GEO-1202. Registrar RAM disponível e pico durante o teste com encoder e VAE
em RAM para decidir se o perfil cabe no PC.

## Consequências

- GEO-1202 deve fixar a revisão e o SHA-256 do checkpoint ao obtê-lo no PC e
  rodar um teste de fumaça real com latência, pico de VRAM, pico de RAM e qualidade.
- Se o teste falhar, avaliar GPU alugada ou API atrás do mesmo port do adapter.
  Uma API cria superfície externa e pode transferir imagens e prompts para
  fora do perímetro. Seu uso exige decisão prévia de governança de dados.

## Invariantes e restrições

- O manifesto da seleção admite somente pesos oficiais Qwen. Quantizações de
  terceiros em FP8 ou GGUF herdam Apache-2.0 dos pesos desta versão e são
  registradas separadamente como derivados, com origem atribuível registrada,
  referência aos pesos oficiais e SHA-256 próprio. Espelhos anônimos do
  Hugging Face são recusados.
- `PENDING_CHECKPOINT_PIN` mantém `checkpoint_hash=null`,
  `checkpoint_hash_attestation=UNVERIFIED`, `execution_eligible=false` e
  maturidade `EXPERIMENTAL`. O Model Manifest v2 exige revisão imutável e
  hash verificado, além de benchmark elegível do projeto, para admissão.
- Estimativas comunitárias nunca são registradas como `PROJECT_VERIFIED`.
- Gates server-side de licenciamento e attestation das fontes continuam
  independentes do backend. A licença dos pesos e qualquer fallback mantêm
  as restrições de uso dos pixels determinadas pelo ADR-062.

## Migração e rollback

Mudança de política e documentação, sem migração. Antes da integração, o
vmpipe pode descartar o diff isolado da GEO-1201. Após integração, reverter
o commit isolado por PR revisado e preservar a evidência histórica.

## Evidências e validação

- Testes de conformidade cobrem limite da allowlist, negativa por padrão,
  proveniência de derivados, estimativas e bloqueio de execução.
- A GEO-1202 mede viabilidade no PC. A GEO-1201 registra seleção e política.

## Rastreabilidade

- [GEO-1201](../../08-delivery/issues/GEO-1201.md) · [GEO-1202](../../08-delivery/issues/GEO-1202.md)
- [Model Manifest v2](../../contexts/ai/contracts-public/MODEL_MANIFEST.md) · [Evidência GEO-1201](../../10-audit/evidence/GEO-1201/1.9/model-manifest.json)
