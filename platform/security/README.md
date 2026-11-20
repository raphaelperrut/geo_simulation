# Baseline de segurança e segredos

Security mantém a política de PLATFORM em [baseline.yaml](baseline.yaml), conforme
ADR-036, ADR-061 e ADR-063. A configuração versionada contém referências a
segredos. Credenciais reais ficam no secret manager/KMS ou equivalente e são
injetadas apenas no runtime que precisa delas. A autorização é server-side e
segue o escopo de serviço, ambiente, tenant, organização e projeto aplicável.
Alterações à política ou à allowlist exigem revisão conforme ADR-084.

Na raiz, execute `make security-baseline`. O alvo usa o Python fixado pelo
projeto e executa a verificação offline. O scanner lê a versão atual dos
arquivos regulares presentes no índice Git, inclusive edições locais e adições
já no índice. Ele ignora arquivos não rastreados, exclusões do working tree,
symlinks versionados e submódulos do índice e diretórios de dependências ou build. Para
verificar um arquivo novo, inclua-o no índice antes de rodar o alvo.

O scanner usa assinaturas conhecidas e heurísticas de entropia. Candidatos fora
da allowlist são violações. Cada exceção admite uma única linha revisada de um
arquivo específico, identificada pelo path relativo e pelo SHA-256 dos bytes
da linha sem CR/LF finais. Registre o motivo de cada exceção. Use a allowlist
somente para conteúdo comprovadamente público ou sintético.

| Código do scanner | Resultado |
|---|---|
| 0 | Varredura concluída sem violações |
| 1 | Um ou mais candidatos fora da allowlist |
| 2 | Erro de execução, raiz Git inválida ou baseline inválida |
| 3 | Baseline ausente |

O Make devolve falha quando o scanner retorna um código diferente de zero.
O diagnóstico usa a posição, começando em 1, na lista de `git ls-files -z`
e o número da linha. Os caminhos e valores encontrados ficam fora da saída.
Para distinguir os códigos diretamente, execute
`.venv/bin/python platform/security/check_secrets.py`.

A varredura cobre o working tree rastreado. Os padrões são heurísticos e não
atestam o histórico Git, conteúdo codificado ou controles de runtime.
Integração do alvo com CI será tratada em issue própria.

## Supply chain e SBOM

A política está em [license-policy.yaml](license-policy.yaml) (ADR-036, ADR-084).
Na raiz, execute `make supply-chain`. O alvo roda `generate_sbom.sh`, que usa o
Python e o uv fixados, sem rede e sem segredos. O gerador
[supply_chain.py](supply_chain.py) usa só a biblioteca padrão. Ele lê `uv.lock` e
`pnpm-lock.yaml` (todas as dependências transitivas), grava um SBOM CycloneDX 1.5 em
`build/sbom/sbom.cdx.json` e valida pinning e licenças.

- **Determinismo:** sem timestamp; `serialNumber` é um UUIDv5 da lista ordenada de
  componentes. Duas execuções sem mudança de dependências geram bytes idênticos.
- **Ferramenta como dependência crítica:** o hash SHA-256 de `supply_chain.py` fica
  pinado na política. Hash divergente aborta a execução. Ao alterar o gerador,
  atualize o pin na mesma mudança (`supply_chain.py --print-pin`).
- **Pinning:** ranges, `latest`, wildcards e fontes sem hash são violações em
  `pyproject.toml`, `package.json`, `pnpm-lock.yaml` e `uv.lock`.
- **Licenças:** allow/deny por SPDX ID com justificativa. GPL/AGPL em artefato
  distribuído é violação. Licença desconhecida ou fora da allow list falha fechado.
  `overrides` só cobre metadado indisponível offline e tem justificativa.
- **CVE:** a política define tiers por CVSS, SLA e escalonamento. Não há automação
  de scanning nesta entrega.

| Código | Resultado |
|---|---|
| 0 | SBOM gerado e política cumprida |
| 1 | Violação de pinning ou licença; a mensagem aponta o componente |
| 2 | Erro de execução, política ausente/inválida, lockfile ausente ou pin da ferramenta divergente |
| 127 | Ferramenta ausente (`uv` ou `supply_chain.py`) |

A ligação do alvo ao CI fica para uma issue própria.
