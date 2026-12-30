"""Funções centrais para proteger senhas e criar tokens JWT."""

from datetime import datetime, timedelta, timezone  # Cria datas de expiração dos tokens.
from uuid import UUID  # Tipagem do ID do usuário incluído no token.

import jwt  # Codifica e valida tokens JWT.
from pwdlib import PasswordHash  # Gera e verifica hashes de senha.
from pwdlib.exceptions import UnknownHashError  # Identifica hashes antigos ou inválidos.

from app.core.config import get_settings  # Carrega valores do ambiente e do backend/.env.

# Instância compartilhada do hasher para todo o backend.
PASSWORD_HASHER = PasswordHash.recommended()


class TokenManager:
    """Cria e valida tokens usando as configurações centrais do StockLog."""

    def __init__(self):
        """Carrega a chave, o algoritmo e os prazos a partir de Settings."""
        settings = get_settings()
        self.secret_key = settings.SECRET_KEY
        self.algorithm = settings.ALGORITHM
        self.access_token_expire_minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES
        self.refresh_token_expire_days = settings.REFRESH_TOKEN_EXPIRE_DAYS

    def _create_access_token(self, user_id: UUID, expires_delta: int | None = None) -> str:
        """Cria um token de acesso com expiração em minutos."""
        expires_minutes = expires_delta or self.access_token_expire_minutes
        expire = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)
        payload = {"sub": str(user_id), "exp": expire, "type": "access"}
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)

    def _create_refresh_token(self, user_id: UUID) -> str:
        """Cria um token de atualização com expiração em dias."""
        expire = datetime.now(timezone.utc) + timedelta(days=self.refresh_token_expire_days)
        payload = {"sub": str(user_id), "exp": expire, "type": "refresh"}
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)

    def _verify_access_token(self, token: str, expected_type: str = "access") -> dict:
        """Valida assinatura e expiração e exige o tipo de token esperado."""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
        except jwt.ExpiredSignatureError as error:
            raise ValueError("Token expirado.") from error
        except jwt.InvalidTokenError as error:
            raise ValueError("Token inválido.") from error

        if payload.get("type") != expected_type:
            raise ValueError("Tipo de token inválido.")
        return payload


def hash_password(password: str) -> str:
    """Transforma a senha recebida em um hash para armazenamento."""
    return PASSWORD_HASHER.hash(password)


def verify_password(password: str, stored_hash: str) -> bool:
    """Compara uma senha com o hash e rejeita formatos antigos ou inválidos."""
    try:
        return PASSWORD_HASHER.verify(password, stored_hash)
    except UnknownHashError:
        return False
