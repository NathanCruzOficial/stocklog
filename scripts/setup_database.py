from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from stocklog_db.manager import DatabaseManager


def main():
    manager = DatabaseManager(ROOT)
    print("Verificando e ativando o banco do StockLog...")
    _, settings = manager.ensure_managed_database()

    # Nunca imprime a senha nem a URL completa.
    print("\nBanco configurado e pronto para uso.")
    print(f"Host: {settings.host}")
    print(f"Porta: {settings.port}")
    print(f"Banco: {settings.database}")
    print(f"Usuário: {settings.username}")
    print("Conexão configurada em: backend/.env")
    print("Credenciais locais: config/docker.env (não compartilhe esse arquivo).")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"\nErro: {error}", file=sys.stderr)
        raise SystemExit(1)
