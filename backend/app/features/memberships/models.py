"""Vínculo de um usuário com uma empresa e suas permissões."""

import uuid  # Tipo Python usado para representar os IDs das duas entidades.  # noqa: I001
from typing import TYPE_CHECKING  # Evita ciclos nos imports usados apenas nas anotações.  # noqa: E501

from sqlalchemy import CheckConstraint, ForeignKey, JSON, String, UniqueConstraint  # Tipos e regras da tabela.  # noqa: E501
from sqlalchemy.orm import Mapped, mapped_column, relationship  # Mapeamento de colunas e relações.  # noqa: E501

from app.db.base import Base  # Base comum com ID e datas de controle.

if TYPE_CHECKING:
    from app.features.companies.models import Company
    from app.features.users.models import User

ROLE_OWNER = "owner"
ROLE_EMPLOYEE = "employee"


class CompanyMembership(Base):
    """Associa uma conta a uma empresa, com papel e permissões próprios."""

    __tablename__ = "company_memberships"
    __table_args__ = (
        UniqueConstraint("user_id", "company_id", name="uq_membership_user_company"),
        CheckConstraint("role IN ('owner', 'employee')", name="ck_membership_role"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)  # noqa: E501
    company_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True, nullable=False)  # noqa: E501
    role: Mapped[str] = mapped_column(String(20), nullable=False, default=ROLE_EMPLOYEE)
    position: Mapped[str | None] = mapped_column(String(100))
    permissions: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    user: Mapped["User"] = relationship(back_populates="memberships")
    company: Mapped["Company"] = relationship(back_populates="memberships")

    def __init__(self, user_id: uuid.UUID, company_id: uuid.UUID, role: str = ROLE_EMPLOYEE, position: str | None = None, permissions: list[str] | None = None):  # noqa: E501
        """Cria um vínculo; permissões são específicas desse usuário nessa empresa."""
        super().__init__()
        self.user_id = user_id
        self.company_id = company_id
        self.role = role
        self.position = position
        self.permissions = permissions if permissions is not None else []
