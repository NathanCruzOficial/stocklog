"""Rotas para criar uma conta e verificar suas credenciais."""

from fastapi import (  # Define as rotas e respostas HTTP.
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy import or_  # Combina verificações de e-mail e CPF em uma consulta.
from sqlalchemy.orm import Session  # Tipo da sessão de banco injetada pelo FastAPI.

from app.core.security import (
    verify_password,  # Usa o verificador de senha compartilhado.
    _create_access_token,  # Usa o criador de token compartilhado.
)
from app.db.session import get_db  # Abre e fecha a sessão de banco por requisição.
from app.features.users.models import User  # Modelo ORM da conta global.
from app.features.users.schemas import (  # Valida os dados de entrada.
    UserCreate,
    UserLogin,
)

auth_router = APIRouter(prefix="/auth", tags=["Auth"])


@auth_router.post("/signup", status_code=201)
def signup(user_create: UserCreate, db: Session = Depends(get_db)):
    """Cria uma conta global e deixa o modelo gerar o hash da senha."""
    existing_user = db.query(User).filter(or_(User.cpf == user_create.cpf, User.email == user_create.email)).first()
    if existing_user:
        raise HTTPException(status_code=409, detail="Usuário já cadastrado.")

    new_user = User(user_create.name, user_create.cpf, user_create.email, user_create.password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"detail": "Usuário cadastrado com sucesso."}


@auth_router.post("/login")
def login(user_login: UserLogin, db: Session = Depends(get_db)):
    """Verifica CPF e senha sem expor o formato salvo no banco."""
    user = db.query(User).filter(User.cpf == user_login.cpf).first()
    if not user or not user.password_hash or not verify_password(user_login.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Credenciais inválidas.")

    access_token = _create_access_token(user.id)
    refresh_token = _create_access_token(user.id, expires_delta=60 * 24 * 7)  # 7 dias
    return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}
