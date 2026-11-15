# ADR-083 — Governança proporcional para automação

- **Status:** Accepted
- **Data:** 2026-11-15
- **Decisores:** Owner humano (decisões explícitas da tarefa vmpipe e0f401b2597b)
- **Fase:** Arquitetura — emenda controlada pós-Fase G
- **Escopo:** PLATFORM
- **Classe:** Governança documental e automação proporcional ao risco
- **Issues:** FOUND-0011, FOUND-0013
- **Depende de:** ADR-064, ADR-074
- **Supersede / Amends:** Amends ADR-064 e ADR-074 somente no procedimento documental; preserva segurança e gates de CI.
- **Registro:** 03-architecture/DECISION_REGISTER.md

## Contexto

Aplicar o preflight completo a toda execução automatizada cria gargalos em
correções documentais reversíveis. Divergências entre planos e contagens fixas
podem interromper a reconciliação sem reduzir risco. O Owner autorizou esta
mudança de governança para organizar a automação sem torná-la gargalo.

## Drivers

- adequar o esforço ao risco e ao escopo autorizado;
- preservar controles de segurança e evidência factual;
- manter matrizes, contratos e validações coerentes na mesma entrega.

## Opções avaliadas

1. Exigir o preflight completo em toda mudança, inclusive automação documental.
2. Eliminar os gates de validação da automação.
3. Reconhecer a classe vmpipe com procedimento proporcional e gates preservados.

## Decisão

Adotar a opção 3. O pipeline vmpipe é classe de exceção de automação, a exemplo
de `dependabot/**`: dispensa o preflight completo de doze passos e pode limpar
seus próprios worktrees, inspecionando paths e preservando arquivos valiosos e
evidências. Não autoriza limpeza de worktrees alheios, remoção forçada ou
unlock automático. A publicação mantém os formatos de branch e título de PR
exigidos pelo CI; a exceção não altera esses formatos.

O `FAIL_CLOSED` operacional aplica-se somente a segurança/segredos/permissões,
remoção de funcionalidade, `.github/workflows` e decisões novas de produto ou
arquitetura. Nos demais conflitos documentais prevalece issue > file plan >
test plan: corrigir o documento divergente e revalidar, em vez de parar para
pedir confirmação. Contratos e invariantes de segurança continuam vigentes.

O file plan inclui configurações, manifestos, locks, Makefile e testes
necessários aos critérios, com ampliação registrada por path e owner. A leitura
obrigatória limita-se à issue, critérios, planos, dependências diretas,
política de escrita e ADRs/contratos afetados, além de AGENTS.md.

Contagens esperadas são derivadas de matrizes e registros correntes. A matriz
`10-audit/PHASE_D_ADR_MATRIX.csv` é a fonte corrente dos ADRs; validators
conferem continuidade, catálogo, status e baseline publicada contra seus dados.
`PLANNED_NOT_CREATED` permite criar o arquivo e atualizar a matriz para
`EXISTS` no mesmo PR, com regeneração dos derivados na mesma parte.

## Consequências

- menos interrupções por divergências documentais corrigíveis;
- reconciliação de planos, matrizes e artefatos integra a entrega;
- exige validar resultados e hashes novamente após mudanças;
- exceção operacional não cria aprovação independente nem promoção de produto.

## Invariantes e restrições

- preservar regras de segurança, formatos de branch/título de PR e workflows;
- não inventar requisito, evidência, aprovação ou integração;
- falhas de testes não são PASS e impedem declarar CI verde;
- não autorizar force-push, merge automático ou reescrita de histórico.

## Migração e rollback

Atualizar AGENTS.md, política de worktree, catálogo, registro e matrizes no
mesmo PR. Executar `sync_contract_registry.py`, validators de fase e
`validate_final_readiness.py --update`, conforme CONTRIBUTING.md. Antes da
integração, reverter somente o diff isolado; após integração, usar branch e PR
com `git revert` revisado, preservando evidência. Não há migration de dados ou
mudança de contrato público runtime.

## Evidências e validação

- decisões explícitas do Owner na tarefa vmpipe e0f401b2597b;
- pytest e nove verificações de CI, com resultados reais no handoff;
- matrizes e registros reconciliados; hashes derivados de execuções reais;
- diff sem alterações em `.github/workflows` ou regras de segurança.

## Rastreabilidade

FOUND-0011 (branch/worktree), FOUND-0013 (operação de agentes), ADR-064,
ADR-074, AGENTS.md, CONTRIBUTING.md e PHASE_D_ADR_MATRIX.csv. PLATFORM é
capacidade transversal, não Bounded Context. Esta decisão não promove sprint,
piloto ou produção.
