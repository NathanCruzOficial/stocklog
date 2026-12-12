
"""
Schemas de empresa do StockLog.

Define os formatos e as validações dos dados de entrada
e saída relacionados às empresas.
"""

# Imports
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


# Schemas de entrada
class CompanyCreate(BaseModel):
    """Valida os dados necessários para cadastrar uma empresa."""

    name: str = Field(min_length=1, max_length=150)
    document: str = Field(min_length=11, max_length=14)

    # Endereço
    zip_code: str | None = Field(default=None, max_length=8)
    street: str | None = Field(default=None, max_length=150)
    number: str | None = Field(default=None, max_length=20)
    complement: str | None = Field(default=None, max_length=100)
    neighborhood: str | None = Field(default=None, max_length=100)
    city: str | None = Field(default=None, max_length=100)
    state: str | None = Field(default=None, max_length=2)


# Schemas de saída
class CompanyResponse(CompanyCreate):
    """Define os dados de empresa devolvidos pela API."""

    id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
