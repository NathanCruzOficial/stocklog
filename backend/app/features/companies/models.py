"""Dados cadastrais de uma empresa do StockLog."""

from typing import TYPE_CHECKING  # Importa o tipo do vínculo só para análise estática.

from sqlalchemy import String  # Tipo SQL usado nos campos cadastrais.
from sqlalchemy.orm import (  # Mapeamento e vínculo ORM.
    Mapped,
    mapped_column,
    relationship,
)

from app.db.base import Base  # Campos comuns e configuração declarativa do banco.

if TYPE_CHECKING:
    from app.features.memberships.models import CompanyMembership


class Company(Base):
    """Empresa cujos usuários e permissões são consultados pelos vínculos."""

    __tablename__ = "companies"

    name: Mapped[str] = mapped_column(String(150), nullable=False)
    document: Mapped[str] = mapped_column(String(14), unique=True, nullable=False)
    zip_code: Mapped[str | None] = mapped_column(String(8))
    street: Mapped[str | None] = mapped_column(String(150))
    number: Mapped[str | None] = mapped_column(String(20))
    complement: Mapped[str | None] = mapped_column(String(100))
    neighborhood: Mapped[str | None] = mapped_column(String(100))
    city: Mapped[str | None] = mapped_column(String(100))
    state: Mapped[str | None] = mapped_column(String(2))
    memberships: Mapped[list["CompanyMembership"]] = relationship(back_populates="company", cascade="all, delete-orphan")
