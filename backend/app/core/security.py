"""Funções centrais para proteger e verificar senhas."""

import os  # Lê variáveis de ambiente para configuração de segurança.

from pwdlib import PasswordHash  # Implementa hash de senha com algoritmos modernos.
from pwdlib.exceptions import (
    UnknownHashError,  # Identifica hashes vazios ou não suportados.
)
import jwt # Implementa tokens JWT para autenticação de usuários.
from datetime import datetime, timedelta, timezone  # Manipula datas e horários para expiração de tokens.

# Uma instância compartilhada evita configurar o algoritmo em vários módulos.
PASSWORD_HASHER = PasswordHash.recommended()

SECRET_KEY = os.environ.get("SECRET_KEY", "your-secret-key")
ALGORITHM = os.environ.get("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.environ.get("ACCESS_TOKEN_EXPIRE_MINUTES", 30))


def _create_access_token(user_id: int, expires_delta = ACCESS_TOKEN_EXPIRE_MINUTES) -> str:
    """Cria um token JWT com dados e tempo de expiração."""
    region = timezone(timedelta(hours=-3))  # Ajusta para o horário de Brasília.
    expire = datetime.now(region) + timedelta(minutes=expires_delta)
    to_encode = {
        "sub": int(user_id),
        "exp": expire
        }
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def hash_password(password: str) -> str:
    """Transforma a senha recebida em um hash para armazenamento."""
    return PASSWORD_HASHER.hash(password)


def verify_password(password: str, stored_hash: str) -> bool:
    """Compara uma senha com o hash e trata dados antigos em formato inválido."""
    try:
        return PASSWORD_HASHER.verify(password, stored_hash)
    except UnknownHashError:
        # Registros antigos em texto puro não são aceitos como hashes válidos.
        return False
