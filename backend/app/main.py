
from importlib.metadata import metadata

from fastapi import FastAPI

# Registra todos os modelos e relacionamentos antes de a API consultar o ORM.
import app.db.models  # noqa: F401
from app.api.v1.router import api_router
from app.core.config import get_settings

settings = get_settings()
project = metadata("stocklog")

app = FastAPI(
    title=project["Name"],
    description="API para gerenciamento e controle de estoque.",
    version=project["Version"],
    debug=settings.APP_DEBUG,
)

app.include_router(api_router)
