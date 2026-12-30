
"""
Registro central dos modelos do StockLog.

Importa os modelos para disponibilizá-los na metadata
da classe Base utilizada pelo SQLAlchemy e Alembic.
"""

# Imports para registrar as tabelas no Base.metadata usado pelo Alembic.
from app.features.companies.models import Company  # noqa: F401
from app.features.memberships.models import CompanyMembership  # noqa: F401
from app.features.users.models import User  # noqa: F401

