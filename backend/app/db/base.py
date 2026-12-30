
"""
StockLog - Database Base
------------------------
Define a estrutura-base compartilhada pelos modelos SQLAlchemy.

Responsabilidades:
- Centralizar os metadados da aplicação.
- Gerar identificadores UUID.
- Registrar datas de criação e atualização.
"""

# ============================================================
# IMPORTS
# ============================================================

import uuid
from datetime import datetime

from sqlalchemy import DateTime, Uuid, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# ============================================================
# DECLARATIVE BASE
# ============================================================

class Base(DeclarativeBase):
    """Todo modelo herda um ID e as datas de criação e atualização."""

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
