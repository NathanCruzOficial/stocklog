from __future__ import annotations

from dataclasses import dataclass
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import URL


@dataclass
class SchemaResult:
    status: str  # "empty", "current", "behind", "unknown", "incompatible"
    message: str
    current_revision: str | None = None


class SchemaValidator:
    """Inspeção não destrutiva da estrutura/migrações do banco.

    expected_tables deve conter tabelas essenciais reais do seu projeto.
    Não preencha com nomes presumidos: informe os nomes existentes no StockLog.
    """

    def inspect(self, url: URL, expected_tables: set[str] | None = None) -> SchemaResult:
        engine = create_engine(url, pool_pre_ping=True, connect_args={"connect_timeout": 8})
        try:
            with engine.connect() as conn:
                inspector = inspect(conn)
                tables = set(inspector.get_table_names())
                tables.discard("alembic_version")

                if not tables:
                    return SchemaResult("empty", "Banco vazio; pode receber a instalação inicial.")

                if expected_tables:
                    missing = expected_tables - tables
                    if missing:
                        return SchemaResult(
                            "incompatible",
                            "Estrutura incompatível. Tabelas ausentes: " + ", ".join(sorted(missing)),
                        )

                if "alembic_version" not in inspect(conn).get_table_names():
                    return SchemaResult(
                        "unknown",
                        "Há tabelas no banco, mas não existe histórico Alembic. "
                        "Não execute migrações automaticamente neste banco.",
                    )

                revision = conn.execute(
                    text("SELECT version_num FROM alembic_version LIMIT 1")
                ).scalar()

                if not revision:
                    return SchemaResult("unknown", "Histórico Alembic vazio ou inválido.")

                return SchemaResult(
                    "unknown",
                    f"Histórico Alembic encontrado (revisão {revision}). "
                    "Compare com as revisões do projeto antes de liberar a aplicação.",
                    revision,
                )
        except Exception as exc:
            return SchemaResult("unknown", f"Não foi possível inspecionar o esquema: {exc.__class__.__name__}.")
        finally:
            engine.dispose()
