# Guia prático de ADRs

**Versão:** 1.0  
**Data:** 2026-07-16  
**Baseline:** ADR-001 a ADR-080; 79 `Accepted`, 1 `Superseded`.

## 1. O que é uma ADR

Uma Architecture Decision Record registra uma decisão arquitetural que possui consequência duradoura: contexto, problema, alternativas, decisão, impactos, riscos, migração e rollback. Ela evita que decisões críticas fiquem apenas em conversas, memória individual ou código sem justificativa.

## 2. Por que as ADRs são especialmente importantes neste sistema

Este projeto mistura geoespacial, SaaS multi-tenant, processamento assíncrono e modelos de IA. Sem ADRs, escolhas locais podem quebrar propriedades sistêmicas, por exemplo:

- uma rota FastAPI pode ignorar tenant scope;
- um worker pode sobrescrever um raster-fonte;
- um modelo pode ser trocado sem hash/licença/benchmark;
- um cache pode virar source of truth;
- uma migration pode não ter rollback;
- um frontend pode criar uma regra autoritativa divergente;
- um serviço pode introduzir lock-in incompatível com a estratégia de saída.

As ADRs são o vínculo entre intenção e código. Elas também reduzem retrabalho: o Codex e os desenvolvedores não precisam rediscutir a stack e as invariantes em cada issue.

## 3. Hierarquia prática

1. requisito aprovado define **o que** deve ser atendido;
2. ADR define **como e por quê** a arquitetura resolve o problema;
3. contrato define **a forma verificável de interação**;
4. issue define **o incremento executável**;
5. teste/evidência prova **que a implementação obedece** aos itens anteriores.

Nenhuma ADR isolada autoriza feature não prevista nos requisitos.

## 4. ADRs que você consultará desde o primeiro dia

| Grupo | ADRs principais | Aplicação prática |
|---|---|---|
| Monorepo e boundaries | 011, 012, 041, 042, 074 | layout, direção de dependências, contexts, ownership e toolchain |
| Tenancy e autorização | 007, 014, 015, 061, 072 | Keycloak, escopo, classificação e ciclo do tenant |
| Persistência e execução | 016–019, 031, 055–057, 060 | UoW/outbox, jobs, idempotência, sagas, locking e quotas |
| Artefatos e geo | 020–024, 059, 071, 075–076 | imutabilidade, COG, CRS/grid, uploads, vetor e delivery |
| IA | 006, 010, 025–030, 033, 070 | prompt, backend, capability, routing, modelo e inference |
| API/frontend | 001, 004–005, 037, 066–067, 073 | mapa, estado, canvas, API-first, progresso e cliente web |
| Qualidade/operação | 034–036, 063–065, 068, 077–080 | observabilidade, segurança, CI/CD, deploy, custo, portabilidade, SRE e LGPD |

## 5. Quando uma nova ADR é obrigatória

Crie proposta de ADR antes do código quando a mudança:

- troca tecnologia ou padrão aprovado;
- altera boundary ou ownership de dados;
- cria dependência cross-context relevante;
- modifica contrato público ou semântica de evento;
- altera modelo de persistência, concorrência ou consistência;
- introduz fornecedor/serviço com lock-in material;
- muda topologia, segurança, privacidade, retenção ou DR;
- altera estratégia de IA, modelo, runtime ou roteamento;
- estabelece uma regra que afetará mais de uma issue/sprint.

Não crie ADR para detalhes reversíveis e locais, como nome de variável ou pequena refatoração interna.

## 6. Procedimento de mudança

1. abra issue `type:adr` com problema e decisão necessária;
2. marque `needs-adr` nas issues bloqueadas;
3. crie branch `adr/ADR-NNN-tema`;
4. copie o template vigente;
5. descreva alternativas reais, incluindo “não fazer nada”;
6. registre consequências positivas e negativas;
7. inclua migration, compatibilidade e rollback;
8. faça review por arquitetura e owners afetados;
9. somente após `Accepted`, atualize contratos, planos e issues;
10. se substituir decisão existente, crie ADR sucessora e marque a anterior `Superseded`; nunca reescreva a história.

## 7. Como o Codex deve usar ADRs

Antes de editar:

```text
Leia a issue, o plano de arquivos, o plano de testes e todas as ADRs listadas em “Referências obrigatórias”.
Resuma as invariantes arquiteturais que restringem a implementação.
Não faça mudanças ainda. Aponte qualquer conflito entre issue, ADR e contrato.
```

Durante a revisão:

```text
Compare o diff com as ADRs aplicáveis. Liste violações por severidade, com arquivo e linha.
Verifique boundaries, ownership, tenant scope, idempotência, imutabilidade, contratos, migration e rollback.
Não aprove por aparência; exija testes e evidências.
```

## 8. Antipadrões

- “O ADR está aceito, portanto já está implementado.”
- alterar o ADR antigo para parecer que a decisão sempre foi outra;
- citar dezenas de ADRs sem explicar quais invariantes afetam a issue;
- criar ADR após o código apenas para legitimar uma escolha já feita;
- usar ADR para esconder requisito novo;
- aprovar ADR sem owner, migration ou rollback quando há estado persistente.

## 9. Evidência esperada em PR

Toda PR deve listar ADRs consultadas e explicar:

- como cada uma foi obedecida;
- se houve interpretação ou tradeoff;
- quais testes verificam a decisão;
- se existe impacto de migration/rollback;
- se uma nova ADR é necessária.
