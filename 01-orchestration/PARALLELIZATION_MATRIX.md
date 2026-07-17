# Matriz de paralelização

| Tipo de trabalho | Paralelo? | Condição |
|---|---:|---|
| Frontend e backend | Sim | contrato congelado ou mock explicitamente contratual |
| Testes e implementação | Sim | critérios de aceite estáveis |
| Duas migrations | Não | serializar para evitar conflito |
| Dois adapters de IA | Sim | interface normalizada aprovada |
| Raster core e UI | Sim | formato de tile/overlay definido |
| ADR e implementação dependente | Não | ADR primeiro |
| Documentação e código | Sim | revalidar ao final |
| Release e mudanças estruturais | Não | congelamento de release |
| Contextos distintos | Sim | contratos/eventos versionados e nenhum schema/import compartilhado |
| Mesmo aggregate/schema de contexto | Não | owner único serializa a mudança |
| Process manager + participante | Sim | contrato congelado; Processing não altera aggregate participante |
