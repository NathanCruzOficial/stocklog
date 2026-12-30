from pathlib import Path
import sys

import uvicorn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from stocklog_db.manager import DatabaseManager  # noqa: E402
from app.core.config import get_settings  # noqa: E402


if __name__ == "__main__":
    # Provisiona banco e migrações somente na primeira configuração.
    if not get_settings().DATABASE_URL:
        print("Primeira inicialização: configurando o banco de dados...")
        DatabaseManager(ROOT).ensure_managed_database()
        get_settings.cache_clear()

    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )
