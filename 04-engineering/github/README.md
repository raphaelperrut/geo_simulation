# Automação GitHub

- `bootstrap_repository.ps1`: configura opções, labels e milestones. Dry-run por padrão; use `-Apply` após revisar.
- `import_sprint_issues.py`: importa somente as issues do sprint selecionado. Dry-run por padrão; use `--apply`.

As automações não criam rulesets, environments, secrets ou CODEOWNERS automaticamente porque essas ações dependem de plano GitHub, usuários/equipes válidos e decisão de governança.
