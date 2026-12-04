# Testar o cache da AOI localmente no Windows

Use o PowerShell com o repositório e o toolchain do projeto instalados no Ubuntu (WSL2). A API usa operações POSIX para o cache em disco. Use uma pasta dedicada no filesystem do WSL2 e acesse a API pelo loopback, sem proxy reverso.

## Subir a API

Em `apps/web/.env.local`, configure `NEXT_PUBLIC_GEO_GOOGLE_SATELLITE_URL` em uma única linha com o template HTTPS de tiles que você usa no mapa. No PowerShell, ajuste os caminhos para o seu checkout e usuário.

```powershell
$repo = '/home/seu-usuario/geo_simulation'
$webEnv = "\\wsl.localhost\Ubuntu$($repo.Replace('/', '\'))\apps\web\.env.local"
$entry = Select-String -LiteralPath $webEnv -Pattern '^\s*NEXT_PUBLIC_GEO_GOOGLE_SATELLITE_URL\s*=' |
    Select-Object -Last 1
if (-not $entry) { throw 'Configure NEXT_PUBLIC_GEO_GOOGLE_SATELLITE_URL em apps/web/.env.local.' }
$template = ($entry.Line -split '=', 2)[1].Trim().Trim('"').Trim("'")

$env:API_HOST = '127.0.0.1'
$env:API_PORT = '8000'
$env:GEO_DEV_LOCAL_AUTH = '1'
$env:GEO_MOSAIC_ROOT = '/home/seu-usuario/.cache/geosim-0701'
$env:GEO_AOI_CACHE_SOURCES = ConvertTo-Json -Depth 3 -Compress -InputObject @{
    'geo-google-satellite' = @{
        url_template = $template
        provider_policy_id = 'provider-policy.google-satellite'
    }
}
$env:GEO_AOI_CACHE_OWNER_EXCEPTION_SOURCES = '["geo-google-satellite"]'
$vars = 'API_HOST:API_PORT:GEO_DEV_LOCAL_AUTH:GEO_MOSAIC_ROOT:GEO_AOI_CACHE_SOURCES:GEO_AOI_CACHE_OWNER_EXCEPTION_SOURCES'
$env:WSLENV = ($env:WSLENV, $vars | Where-Object { $_ }) -join ':'

wsl.exe -d Ubuntu -- mkdir -p $env:GEO_MOSAIC_ROOT
wsl.exe -d Ubuntu --cd $repo -- uv run --no-sync python -m apps.api.main
```

O log deve mostrar uma vez `modo de desenvolvimento local ATIVO; não usar em servidor`. `geo-google-satellite` é o ID da camada e a chave usada no cache. `provider-policy.google-satellite` identifica a política do provedor.

## Subir o web

Em outro PowerShell, ajuste o mesmo caminho e abra `http://127.0.0.1:3000` para conferir a camada Google Satellite.

```powershell
$repo = '/home/seu-usuario/geo_simulation'
wsl.exe -d Ubuntu --cd $repo -- corepack pnpm@11.15.0 --filter '@geo-simulation/web' exec next dev --hostname 127.0.0.1
```

## Conferir e limpar o cache

No PowerShell, envie o recorte direto à API. Repita o GET enquanto o status for `running`. Em `complete`, confira `expected`, `obtained` e `provenance.source_id`.

```powershell
$api = 'http://127.0.0.1:8000' # use a porta configurada em API_PORT
$preloads = "$api/projects/local/aoi-cache/preloads"
$body = @{
    source_id = 'geo-google-satellite'
    bbox = @(-43.22, -22.95, -43.21, -22.94)
    zoom = 12
} | ConvertTo-Json -Compress
$job = Invoke-RestMethod -Method Post -Uri $preloads -ContentType 'application/json' -Body $body
Invoke-RestMethod -Uri "$preloads/$($job.preload_id)"
```

Quando a pré-carga terminar, remova as entradas do tenant `dev-local` com `Invoke-RestMethod -Method Delete -Uri "$api/aoi-cache"`. Para remover também a pasta dedicada, pare a API e execute `wsl.exe -d Ubuntu -- rm -r -- $env:GEO_MOSAIC_ROOT` no PowerShell em que você definiu a variável.
