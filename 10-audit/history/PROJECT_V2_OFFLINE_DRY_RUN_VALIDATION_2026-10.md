# Project #2 — validação offline do cutover (2026-10-10)

> Status: PROPOSTA DOCUMENTAL, NÃO EXECUTAR MIGRAÇÃO. Sem alterações remotas no Project.

Inventário fornecido pelo Owner: 253 itens de 253 declarados; 230 issues canônicas correspondentes à matriz; 23 outros itens. Estados canônicos no snapshot: 219 Backlog, 10 Done, 1 Blocked. A projeção por closure sprint gerou 12 agrupamentos e reconheceu todos os 230 valores, sem divergência de IDs de item nem estado no snapshot.

A proposta **não** substitui `Closure Sprint`. Sugere um futuro campo de apresentação `Delivery Sprint`, separado do valor histórico de fechamento. A hipótese de 26 épicos funcionais ainda precisa de revisão por semântica de issue e validação de ownership.

O validador offline e a planilha de saída foram entregues ao Owner na conversa, não fazem parte da baseline da PR. Seu único objetivo é conferir cardinalidade, identidade, estado e agrupamento previsto, sem autenticação ou mutação no GitHub.

## Pendências antes de autorização
1. Confirmar consumidores de Closure Sprint nos scripts de sync, testes, documentos e relatórios; qualquer novo campo precisa ser compatível.
2. Revisar individualmente a atribuição das 230 issues aos 26 épicos, incluindo casos com duas ocorrências de entrega.
3. Validar contrato de rollback por ID de item/field ID e snapshot protegido.
4. Definir processo operacional para criar opções Delivery Sprint sem perder valores antigos.
5. Revisão de governança e aceite do Owner; somente depois preparar automação de escrita.

**Decisão: NO-GO para cutover; GO apenas para validação adicional.**
