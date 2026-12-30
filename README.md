# StockLog — provisionamento PostgreSQL

Este pacote fornece uma base para:
- iniciar um PostgreSQL 17 local com Docker Compose;
- gerar credenciais para o banco gerenciado;
- publicar a porta apenas em `127.0.0.1`, usando porta dinâmica;
- testar conexão com um PostgreSQL externo;
- inspecionar o histórico Alembic sem modificar o banco.

## Dependências

Instale as dependências do backend usando o ambiente Python do projeto. Com `uv`:

```bash
uv sync --project backend
```

## Pré-requisitos

- Docker Desktop instalado e iniciado;
- Docker Compose v2;
- versão do Python exigida em `backend/pyproject.toml`;
- PostgreSQL 14 a 17 para conexões externas (ajuste a política conforme a matriz oficial do StockLog).

## Comandos do projeto

O projeto inclui dispatchers para PowerShell e Bash. No PowerShell, na raiz do repositório, use a forma completa:

```powershell
.\scripts\stocklog.ps1 install
.\scripts\stocklog.ps1 start
.\scripts\stocklog.ps1 db setup
.\scripts\stocklog.ps1 db stop
.\scripts\stocklog.ps1 db logs
.\scripts\stocklog.ps1 db reset-connection
```

Para a forma curta no terminal PowerShell atual, carregue a função uma vez:

```powershell
. .\scripts\stocklog.ps1
stocklog install
stocklog start
stocklog db setup
stocklog db stop
stocklog db logs
stocklog db reset-connection
```

No Bash, o dispatcher fica em `scripts/stocklog`. Rode os comandos na raiz do repositório. A forma completa não precisa de configuração extra:

```bash
bash scripts/stocklog install
bash scripts/stocklog start
bash scripts/stocklog db setup
bash scripts/stocklog db stop
bash scripts/stocklog db logs
bash scripts/stocklog db reset-connection
```

Para usar a forma curta `stocklog ...` no terminal Bash atual, defina esta função uma vez depois de entrar na raiz do projeto:

```bash
stocklog() { bash "$PWD/scripts/stocklog" "$@"; }
stocklog install
stocklog start
stocklog db setup
stocklog db stop
stocklog db logs
stocklog db reset-connection
```

Comandos disponíveis nos dois terminais:

| Comando | Ação |
|---|---|
| `stocklog install` | Instala as dependências do backend com `uv`. |
| `stocklog start` | Inicia a API. Na primeira execução, configura o banco e aplica as migrações. |
| `stocklog db setup` | Ativa o PostgreSQL, grava a conexão e aplica migrações sem iniciar a API. |
| `stocklog db stop` | Para o PostgreSQL sem apagar o volume de dados. |
| `stocklog db logs` | Mostra as últimas 100 linhas do log do PostgreSQL. |
| `stocklog db reset-connection` | Remove `DATABASE_URL` de `backend/.env`; mantém o banco e os dados. |

Depois da configuração inicial, `stocklog start` não tenta reparar um banco indisponível. A API inicia e `/health/ready` informa o estado da conexão.

## Conectar a um banco externo

```python
from pathlib import Path

from stocklog_db.manager import DatabaseManager
from stocklog_db.settings import DatabaseSettings

manager = DatabaseManager(Path.cwd())
external = DatabaseSettings(
    mode="external",
    host="192.168.1.20",
    port=5432,
    database="stocklog",
    username="stocklog_app",
    password="senha-informada-pelo-usuário",
    sslmode="prefer",
)

connection_result, schema_result = manager.validate_external_database(external)
print(connection_result.message)

if schema_result:
    print(schema_result.status, schema_result.message)
```

A validação de esquema é deliberadamente conservadora. `unknown` não significa necessariamente incompatível: significa que a aplicação ainda precisa comparar a revisão encontrada com as revisões reais do Alembic do projeto.

## Migrações Alembic

Não execute `alembic upgrade head` automaticamente em um banco externo sem:
1. confirmar que o banco pertence ao StockLog;
2. verificar backup e permissões;
3. comparar a revisão atual com as revisões suportadas;
4. solicitar autorização explícita para aplicar alterações.

O script executa `alembic upgrade head` somente no banco local gerenciado pelo Docker. Bancos externos continuam exigindo revisão e autorização antes de qualquer migração.

## Segurança e limitações desta entrega

- `config/docker.env` e `backend/.env` contêm credenciais. Mantenha-os fora do Git e proteja os arquivos no Windows.
- Para uma distribuição comercial, substitua o armazenamento simples de senha pelo Windows Credential Manager/DPAPI.
- A validação de tabelas essenciais depende dos nomes reais das tabelas do StockLog; configure `expected_tables` após conferir seus modelos/migrações.
- Não use `docker compose down -v` em rotinas normais: `-v` remove o volume e pode apagar os dados.
