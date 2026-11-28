param([switch]$Worker)

$ErrorActionPreference = 'Stop'
$RepoRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
Set-Location $RepoRoot

function Invoke-TestCommand {
    param([string]$Exe, [string[]]$CommandArgs)

    & $Exe @CommandArgs

    if ($LASTEXITCODE -ne 0) {
        throw "$Exe exited with code $LASTEXITCODE. Resolve that error before continuing."
    }
}

if (-not (Test-Path '.env')) {
    Copy-Item '.env.example' '.env'
}

Get-Content '.env' | ForEach-Object {
    if ($_ -match '^\s*([A-Za-z_][A-Za-z0-9_]*)=(.*)$') {
        [Environment]::SetEnvironmentVariable(
            $Matches[1], $Matches[2], 'Process'
        )
    }
}

$LocalDatabase = 'postgresql+psycopg://learner:local-development-only@127.0.0.1:55432/language_learning'

if ($env:DATABASE_URL -ne $LocalDatabase) {
    throw 'Use the local DATABASE_URL from .env.example in a separate development clone.'
}

$env:APP_ENV = 'development'
$env:AUTH_MODE = 'development'
$env:DEMO_CONTENT = 'true'
$env:DEV_STARTER_CONTENT = 'true'
$env:AI_PROVIDER = 'mock'
$env:ENABLE_STRUCTURAL_AUDIO = 'false'

if ($Worker) {
    if (-not (Test-Path '.venv\Scripts\python.exe')) {
        throw 'Start this helper without -Worker first.'
    }

    Invoke-TestCommand -Exe uv -CommandArgs @(
        'run', 'python', '-m', 'services.workers'
    )
    exit
}

Invoke-TestCommand -Exe uv -CommandArgs @(
    'python', 'install', '3.12.14'
)

Invoke-TestCommand -Exe uv -CommandArgs @(
    'sync', '--frozen', '--python', '3.12.14'
)

Invoke-TestCommand -Exe uv -CommandArgs @(
    'run', 'python', 'scripts/content/build_dev_starter.py', '--check'
)

Invoke-TestCommand -Exe docker -CommandArgs @(
    'compose', 'up', '-d', '--wait', 'postgres', 'localstack'
)

Invoke-TestCommand -Exe uv -CommandArgs @(
    'run', 'alembic', '-c', 'services/api/alembic.ini', 'upgrade', 'head'
)

Invoke-TestCommand -Exe uv -CommandArgs @(
    'run', 'python', '-m', 'services.api.app.seed', '--demo'
)

Write-Host 'Starter practice is enabled: 50 packaged entries with generated listening audio.'
Write-Host 'Open Starter practice in the Debug iPhone app. Keep this window running.'

Invoke-TestCommand -Exe uv -CommandArgs @(
    'run', 'uvicorn', 'services.api.app.main:create_app',
    '--factory', '--host', '0.0.0.0', '--port', '8000'
)
