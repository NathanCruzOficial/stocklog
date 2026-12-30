from __future__ import annotations

from dataclasses import dataclass
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


@dataclass
class ValidationResult:
    ok: bool
    message: str
    server_version: str | None = None
    database: str | None = None
    current_user: str | None = None


class ConnectionValidator:
    """Testa conectividade e requisitos básicos, sem alterar o banco."""

    @staticmethod
    def make_url(host: str, port: int, database: str,
                 username: str, password: str, sslmode: str = "prefer") -> URL:
        return URL.create(
            "postgresql+psycopg",
            username=username,
            password=password,
            host=host,
            port=port,
            database=database,
            query={"sslmode": sslmode},
        )

    def validate(self, url: URL, min_version: int = 14,
                 max_version: int = 17) -> ValidationResult:
        engine = create_engine(url, pool_pre_ping=True, connect_args={"connect_timeout": 8})
        try:
            with engine.connect() as connection:
                row = connection.execute(text("""
                    SELECT current_setting('server_version_num')::integer AS version_num,
                           version() AS version_text,
                           current_database() AS database_name,
                           current_user AS username
                """)).mappings().one()

                major = int(row["version_num"]) // 10000
                if not min_version <= major <= max_version:
                    return ValidationResult(
                        False,
                        f"Versão PostgreSQL {major} não suportada. "
                        f"Versões aceitas: {min_version} a {max_version}.",
                        row["version_text"], row["database_name"], row["username"],
                    )

                return ValidationResult(
                    True, "Conexão validada.",
                    row["version_text"], row["database_name"], row["username"],
                )
        except Exception as exc:
            # Não registre a URL completa: ela contém a senha.
            return ValidationResult(False, f"Falha na conexão: {exc.__class__.__name__}: {exc}")
        finally:
            engine.dispose()
