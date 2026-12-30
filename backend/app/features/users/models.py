"""Conta global usada para entrar no StockLog."""

from typing import TYPE_CHECKING  # Evita importação circular usada só nas anotações.

from sqlalchemy import String  # Tipo SQL usado nas colunas de texto.
from sqlalchemy.orm import (  # Mapeamento e vínculo ORM.
    Mapped,
    mapped_column,
    relationship,
)

from app.core.security import hash_password  # Gera o hash antes de a senha ser persistida.
from app.db.base import Base  # Campos comuns e configuração declarativa do banco.

if TYPE_CHECKING:
    from app.features.memberships.models import CompanyMembership

class User(Base):
    """Identidade global; empresas e cargos ficam nos vínculos de empresa."""

    __tablename__ = "users"

    name: Mapped[str] = mapped_column(String(150), nullable=False)
    cpf: Mapped[str] = mapped_column(String(11), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(254), unique=True, nullable=False)
    password_hash: Mapped[str | None] = mapped_column(String(255))
    memberships: Mapped[list["CompanyMembership"]] = relationship(back_populates="user", cascade="all, delete-orphan")  # noqa: E501

    def __init__(self, name: str, cpf: str, email: str, password: str):  # noqa: E501
        """Cria a conta sem exigir empresa; o hash pode ser definido na ativação."""
        super().__init__()
        self.name = name
        self.cpf = cpf
        self.email = email
        self.password_hash = hash_password(password)
