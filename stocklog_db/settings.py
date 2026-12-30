from dataclasses import dataclass
from pathlib import Path
import json


@dataclass
class DatabaseSettings:
    """Configuração carregada/salva pelo aplicativo.

    O arquivo settings.json não deve ser versionado. Para produção,
    prefira guardar a senha no Gerenciador de Credenciais do Windows.
    """
    mode: str
    host: str = ""
    port: int = 5432
    database: str = "stocklog"
    username: str = ""
    password: str = ""
    sslmode: str = "prefer"

    @classmethod
    def load(cls, path: Path) -> "DatabaseSettings | None":
        if not path.exists():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        return cls(**data)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(self.__dict__, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        # No Windows, proteja a pasta/arquivo via ACL no instalador.
        # Não inclua este arquivo em commits, logs ou relatórios.
