# Modelo operacional do Codex

**Versão:** 2.0  
**Data:** 2026-07-16

## 1. Princípio central

Use o Codex como agente de engenharia subordinado ao repositório, não como fonte de requisitos. A fonte de verdade é a cadeia:

```text
START_HERE → status → issue → dependências → ADRs → contratos → file plan → test plan → implementação → evidência → review
```

O Codex lê `AGENTS.md` antes de trabalhar e pode receber regras adicionais em diretórios mais específicos. Mantenha instruções permanentes em `AGENTS.md`; mantenha o prompt da tarefa curto, concreto e ligado a uma única issue.

## 2. Superfície recomendada

No Windows, você pode usar:

- Codex CLI no PowerShell/Windows Terminal;
- extensão no VS Code;
- aplicativo Codex para coordenar tarefas e worktrees;
- Codex web/cloud para tarefas isoladas em repositório conectado.

Instalação oficial do CLI no Windows:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://chatgpt.com/codex/install.ps1 | iex"
```

Alternativa:

```powershell
npm install -g @openai/codex
```

Depois:

```powershell
codex
```

Entre com sua conta ChatGPT. Execute o Codex na raiz do Git para que ele descubra `AGENTS.md` e os documentos do projeto.

## 3. Uma tarefa por unidade independente

Título sugerido:

```text
[SPRINT-ID][ISSUE-ID][DOMÍNIO] resultado verificável
```

A tarefa deve declarar:

- objetivo;
- arquivos permitidos e proibidos;
- dependências;
- ADRs/contratos;
- critérios de aceite;
- comandos de validação;
- artefatos/evidências;
- rollback.

## 4. Ciclo padrão com Codex

### Etapa 1 — Preparar a branch

```powershell
git switch main
git pull --ff-only
git switch -c foundation/FOUND-0001-monorepo-layout
```

### Etapa 2 — Abrir uma sessão de planejamento

Prompt:

```text
Estamos executando FOUND-0001 no Sprint A0.1.
Leia AGENTS.md, 00-governance/START_HERE.md, 09-status/PROJECT_STATUS.md,
08-delivery/issues/FOUND-0001.md, 08-delivery/file-plans/FOUND-0001.md,
08-delivery/test-plans/FOUND-0001.md, ADR-011 e 03-architecture/MONOREPO_LAYOUT.md.
Não altere arquivos. Produza um plano executável, liste invariantes, riscos,
arquivos autorizados, comandos de validação e dúvidas bloqueantes.
```

Revise o plano. Não autorize o agente a ampliar o escopo.

### Etapa 3 — Implementar

```text
Implemente o plano aprovado de FOUND-0001.
Altere somente os arquivos autorizados no file plan ou pare e proponha atualização formal do plano.
Não implemente funcionalidades de produto.
Preserve todos os documentos existentes e não marque critérios como PASS sem execução.
Execute os validadores documentais e os checks que forem materializados.
Ao final, mostre o diff lógico, comandos, resultados, riscos e rollback.
```

### Etapa 4 — Revisar o diff

Use outra sessão/thread ou subagente:

```text
Atue como reviewer independente de FOUND-0001.
Compare a branch com main e leia issue, ADR-011, MONOREPO_LAYOUT, file plan e test plan.
Procure violações de escopo, boundaries, ownership, reprodutibilidade, segurança e manutenção.
Classifique achados como BLOCKER/HIGH/MEDIUM/LOW e cite arquivo/linha.
Não edite nada.
```

### Etapa 5 — Corrigir e validar

Peça ao Codex para corrigir apenas achados aceitos e executar os comandos. Você deve inspecionar o diff e os outputs reais.

### Etapa 6 — Evidência

```text
Com base nos comandos realmente executados e no commit atual, prepare o conteúdo de
10-audit/evidence/FOUND-0001/A0.1/review.json.
Não invente resultado. Qualquer teste não executado deve permanecer NOT_EXECUTED.
Inclua criterion_id, commit, ambiente, comando, exit code, hashes, reviewer, riscos e rollback.
```

### Etapa 7 — Commit e PR

```powershell
git status
git diff --check
git add <arquivos revisados>
git commit -S -m "build(platform): bootstrap monorepo [FOUND-0001]"
git push -u origin foundation/FOUND-0001-monorepo-layout
gh pr create --draft --title "build(platform): bootstrap monorepo [FOUND-0001]" --fill
```

Converta a PR de draft somente após checks verdes e checklist completo.

## 5. Uso de permissões

Comece com permissões restritas. No CLI, use `/permissions` para inspecionar ou ajustar o que o Codex pode fazer. Não conceda execução irrestrita para tarefas de leitura/review. Aumente permissões somente para comandos necessários e conhecidos.

## 6. Paralelização

Depois de `FOUND-0001`:

- use uma branch/worktree por issue;
- paralelize apenas issues sem dependência e sem colisão de arquivos;
- contratos e migrations são serializados;
- o agente principal coordena, e subagentes podem revisar partes independentes;
- não permita que dois agentes alterem `pyproject.toml`, `Makefile`, `CODEOWNERS`, schemas ou migration central simultaneamente.

## 7. Prompts por objetivo

### Diagnóstico de CI

```text
Analise somente a falha de CI desta PR. Reproduza localmente quando possível, identifique causa raiz,
proponha a menor correção e não desabilite checks nem transforme erro em skip.
```

### Segurança

```text
Faça uma revisão de segurança do diff contra ADR-036, ADR-061, ADR-064 e o standard de privacidade.
Priorize secrets, command injection, SSRF, path traversal, uploads, permissões, tenant isolation e logs sensíveis.
```

### Contratos

```text
Verifique compatibilidade backward, schema, exemplos válidos/inválidos, versionamento, migration e rollback.
Não aprove mudança breaking sem ADR/versão/gate.
```

### Sprint review

```text
Revise o sprint pelo encadeamento Sprint → Issue → Dependências → Arquivos → API → Banco → Frontend → Geo → IA → Testes → Artefatos → Critérios → Review.
Use N/A somente com justificativa semântica.
```

## 8. O que nunca delegar sem decisão humana

- aceitar nova ADR;
- aprovar mudança de segurança/LGPD;
- autorizar migration destrutiva;
- promover piloto ou produção;
- selecionar licença jurídica;
- declarar benchmark/custo/SLO;
- aceitar risco BLOCKER/HIGH;
- fazer merge com checks vermelhos;
- usar dados reais/restritos em ambiente de agente sem autorização.

## 9. Critério de qualidade da sessão

Uma boa sessão do Codex:

- leu os arquivos certos;
- permaneceu em uma issue;
- explicou invariantes antes de editar;
- produziu diff pequeno e rastreável;
- executou testes reais;
- não inventou evidência;
- apresentou riscos e rollback;
- deixou o repositório mais verificável.

## 10. Referências oficiais

- [OpenAI — Codex CLI](https://developers.openai.com/codex/cli)
- [OpenAI — AGENTS.md](https://developers.openai.com/codex/agent-configuration/agents-md)
- [OpenAI — melhores práticas](https://developers.openai.com/codex/learn/best-practices)
- [OpenAI — comandos do Codex](https://developers.openai.com/codex/developer-commands)
