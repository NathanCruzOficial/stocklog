from pydantic import BaseModel, Field


# Schemas de entrada
class UserCreate(BaseModel):
    """Valida os dados necessários para cadastrar um usuário."""

    name: str = Field(min_length=1, max_length=150)
    cpf: str = Field(min_length=11, max_length=11)
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=6, max_length=255)

class UserLogin(BaseModel):
    """Valida os dados necessários para autenticar um usuário."""

    cpf: str = Field(min_length=11, max_length=11)
    password: str = Field(min_length=6, max_length=255)