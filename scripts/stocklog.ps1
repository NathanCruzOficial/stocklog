param(
    [Parameter(Position = 0)] [string] $Action = "help",
    [Parameter(Position = 1)] [string] $Target = ""
)

$script:StockLogRoot = Split-Path -Parent $PSScriptRoot

function Invoke-StockLogProgram {
    param(
        [Parameter(Mandatory)] [string] $Program,
        [Parameter()] [string[]] $Arguments = @()
    )

    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "$Program terminou com código $LASTEXITCODE."
    }
}

function Show-StockLogHelp {
    @"
Uso:
  stocklog install                  Instala as dependências do backend
  stocklog start                    Inicializa a API
  stocklog db setup                 Ativa o PostgreSQL e aplica migrações pendentes
  stocklog db stop                  Para o PostgreSQL sem apagar os dados
  stocklog db logs                  Mostra os logs do PostgreSQL
  stocklog db reset-connection      Remove DATABASE_URL de backend/.env
  stocklog help                     Mostra esta ajuda
"@
}

function stocklog {
    param(
        [Parameter(Position = 0)] [string] $Command = "help",
        [Parameter(Position = 1)] [string] $Subcommand = ""
    )

    Push-Location $script:StockLogRoot
    try {
        switch ($Command.ToLowerInvariant()) {
            "install" {
                if (Get-Command uv -ErrorAction SilentlyContinue) {
                    Invoke-StockLogProgram "uv" @("sync", "--project", "backend")
                } else {
                    Invoke-StockLogProgram "python" @("-m", "pip", "install", "-e", "backend")
                }
            }
            { $_ -in @("start", "run") } {
                Invoke-StockLogProgram "python" @("backend/run.py")
            }
            "db" {
                switch ($Subcommand.ToLowerInvariant()) {
                    { $_ -in @("setup", "start") } {
                        Invoke-StockLogProgram "python" @("scripts/setup_database.py")
                    }
                    "stop" {
                        if (-not (Test-Path "config/docker.env")) {
                            throw "Banco ainda não configurado. Rode: stocklog db setup"
                        }
                        Invoke-StockLogProgram "docker" @("compose", "--project-name", "stocklog", "--env-file", "config/docker.env", "--file", "deploy/docker/compose.yaml", "stop", "postgres")
                    }
                    "logs" {
                        if (-not (Test-Path "config/docker.env")) {
                            throw "Banco ainda não configurado. Rode: stocklog db setup"
                        }
                        Invoke-StockLogProgram "docker" @("compose", "--project-name", "stocklog", "--env-file", "config/docker.env", "--file", "deploy/docker/compose.yaml", "logs", "--tail=100", "postgres")
                    }
                    { $_ -in @("reset-connection", "clear-connection") } {
                        Invoke-StockLogProgram "python" @("scripts/clear_database_connection.py")
                    }
                    default { Show-StockLogHelp }
                }
            }
            default { Show-StockLogHelp }
        }
    } finally {
        Pop-Location
    }
}

if ($MyInvocation.InvocationName -ne ".") {
    stocklog $Action $Target
}
