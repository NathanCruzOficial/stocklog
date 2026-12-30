from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from stocklog_db.manager import DatabaseManager  # noqa: E402


def main() -> None:
    manager = DatabaseManager(ROOT)
    if manager.clear_backend_connection():
        print("Conexão removida de backend/.env.")
        print("O PostgreSQL e os dados foram mantidos.")
    else:
        print("Nenhuma DATABASE_URL foi encontrada em backend/.env.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"Erro ao limpar a conexão: {error}", file=sys.stderr)
        raise SystemExit(1)
