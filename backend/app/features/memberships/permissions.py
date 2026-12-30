"""Verificação simples de acesso dentro de uma empresa."""

from app.features.memberships.models import (
    ROLE_OWNER,  # Papel que administra toda a empresa.
    CompanyMembership,  # Dados do vínculo a verificar.
)


def has_permission(membership: CompanyMembership, permission: str) -> bool:
    """Dono tem acesso total; funcionário precisa da permissão explícita no vínculo."""
    return membership.role == ROLE_OWNER or permission in membership.permissions
