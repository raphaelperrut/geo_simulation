\
param(
  [Parameter(Mandatory=$true)][string]$Repository,
  [ValidateSet("Solo","Team")][string]$Mode = "Solo",
  [switch]$Apply
)

$ErrorActionPreference = "Stop"

function Run-Or-Print([string]$Command) {
  if ($Apply) {
    Write-Host "> $Command" -ForegroundColor Cyan
    Invoke-Expression $Command
  } else {
    Write-Host "DRY-RUN> $Command" -ForegroundColor Yellow
  }
}

if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
  throw "GitHub CLI (gh) não encontrado."
}

if ($Apply) { gh auth status }

Run-Or-Print "gh repo edit $Repository --enable-issues=true --enable-projects=true --enable-wiki=false --enable-discussions=false --delete-branch-on-merge=true --enable-squash-merge=true --enable-merge-commit=false --enable-rebase-merge=false"

$labels = @(
  @{n="type:foundation"; c="5319e7"; d="Fundação arquitetural"},
  @{n="type:feature"; c="1d76db"; d="Funcionalidade"},
  @{n="type:bug"; c="d73a4a"; d="Defeito"},
  @{n="type:spike"; c="a371f7"; d="Pesquisa técnica timeboxed"},
  @{n="type:adr"; c="6f42c1"; d="Decisão arquitetural"},
  @{n="type:security"; c="b60205"; d="Segurança"},
  @{n="type:docs"; c="0075ca"; d="Documentação"},
  @{n="type:chore"; c="cfd3d7"; d="Manutenção"},
  @{n="priority:p0"; c="b60205"; d="Crítico"},
  @{n="priority:p1"; c="d93f0b"; d="Alto"},
  @{n="priority:p2"; c="fbca04"; d="Normal"},
  @{n="priority:p3"; c="0e8a16"; d="Baixo"},
  @{n="area:platform"; c="0052cc"; d="Platform"},
  @{n="area:backend"; c="0366d6"; d="Backend/API"},
  @{n="area:frontend"; c="c5def5"; d="Frontend"},
  @{n="area:geo"; c="0e8a16"; d="Geospatial"},
  @{n="area:ai"; c="7057ff"; d="AI/ML"},
  @{n="area:data"; c="006b75"; d="Data/storage/database"},
  @{n="area:devops"; c="1d76db"; d="CI/CD/infra"},
  @{n="area:security"; c="b60205"; d="Security"},
  @{n="area:privacy"; c="d4c5f9"; d="Privacy/LGPD"},
  @{n="area:docs"; c="0075ca"; d="Documentation"},
  @{n="needs-adr"; c="f9d0c4"; d="Depende de ADR"},
  @{n="needs-evidence"; c="e4e669"; d="Evidência pendente"},
  @{n="breaking-change"; c="b60205"; d="Mudança incompatível"},
  @{n="blocked"; c="000000"; d="Bloqueada"},
  @{n="risk:high"; c="d93f0b"; d="Risco alto"},
  @{n="risk:blocker"; c="b60205"; d="Risco bloqueador"}
)

foreach ($l in $labels) {
  $cmd = "gh label create `"$($l.n)`" --repo $Repository --color $($l.c) --description `"$($l.d)`" --force"
  Run-Or-Print $cmd
}

$milestones = @("A0.1","A0.2","A0.3","A0.4")
foreach ($m in $milestones) {
  $existsCmd = "gh api repos/$Repository/milestones --paginate --jq '.[] | select(.title==`"$m`") | .number'"
  if ($Apply) {
    $existing = Invoke-Expression $existsCmd
    if (-not $existing) {
      Run-Or-Print "gh api repos/$Repository/milestones -f title=$m -f description=`"Sprint fundacional $m`""
    } else {
      Write-Host "Milestone $m já existe."
    }
  } else {
    Write-Host "DRY-RUN> criar milestone $m se ausente" -ForegroundColor Yellow
  }
}

Write-Host "\nPróximos passos manuais:" -ForegroundColor Green
Write-Host "1. Corrigir OWNER/REPOSITORY em .github/ISSUE_TEMPLATE/config.yml."
Write-Host "2. Copiar .github/CODEOWNERS.example para .github/CODEOWNERS e substituir handles."
Write-Host "3. Criar ruleset main-protection conforme 04-engineering/GITHUB_REPOSITORY_OPERATING_MODEL.md."
Write-Host "4. Ativar secret scanning, push protection e Dependabot quando disponíveis."
Write-Host "5. Modo selecionado: $Mode."
