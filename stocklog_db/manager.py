from pathlib import Path
import subprocess
import sys

from sqlalchemy.engine import URL

from .docker_manager import DockerManager
from .settings import DatabaseSettings
from .validator import ConnectionValidator
from .schema_validator import SchemaValidator


class DatabaseManager:
    """Fachada para provisionar banco gerenciado ou validar banco externo."""

    def __init__(self, project_root: Path):
        self.project_root = project_root.resolve()
        self.settings_file = self.project_root / "config" / "database.json"
        self.compose_file = self.project_root / "deploy" / "docker" / "compose.yaml"
        self.env_file = self.project_root / "config" / "docker.env"

        self.docker = DockerManager(self.compose_file, self.env_file)
        self.connection_validator = ConnectionValidator()
        self.schema_validator = SchemaValidator()

    def start_managed_database(self) -> tuple[URL, DatabaseSettings]:
        host, port = self.docker.start()
        env = self._read_docker_env()
        settings = DatabaseSettings(
            mode="docker",
            host=host,
            port=port,
            database=env["DB_NAME"],
            username=env["DB_USER"],
            password=env["DB_PASSWORD"],
        )
        return self.connection_url(settings), settings

    def configure_backend(self, url: URL) -> Path:
        """Save the managed database URL in backend/.env for the app and Alembic."""
        env_file = self.project_root / "backend" / ".env"
        env_file.parent.mkdir(parents=True, exist_ok=True)
        lines = env_file.read_text(encoding="utf-8").splitlines() if env_file.exists() else []
        setting = f'DATABASE_URL="{url.render_as_string(hide_password=False)}"'

        for index, line in enumerate(lines):
            if line.strip().startswith("DATABASE_URL="):
                lines[index] = setting
                break
        else:
            lines.append(setting)

        env_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return env_file

    def clear_backend_connection(self) -> bool:
        """Remove only DATABASE_URL from backend/.env; keep other settings."""
        env_file = self.project_root / "backend" / ".env"
        if not env_file.exists():
            return False

        lines = env_file.read_text(encoding="utf-8").splitlines()
        remaining = [line for line in lines if not line.strip().startswith("DATABASE_URL=")]
        if len(remaining) == len(lines):
            return False

        env_file.write_text("\n".join(remaining) + ("\n" if remaining else ""), encoding="utf-8")
        return True

    def ensure_managed_database(self) -> tuple[URL, DatabaseSettings]:
        """Start Docker, configure the backend, and apply pending migrations."""
        url, settings = self.start_managed_database()
        self.configure_backend(url)
        subprocess.run(
            [sys.executable, "-m", "alembic", "upgrade", "head"],
            cwd=self.project_root / "backend",
            check=True,
        )
        return url, settings

    def validate_external_database(self, settings: DatabaseSettings):
        if settings.mode != "external":
            raise ValueError("As configurações precisam usar mode='external'.")
        url = self.connection_url(settings)
        result = self.connection_validator.validate(url)
        if not result.ok:
            return result, None
        schema = self.schema_validator.inspect(url)
        return result, schema

    @staticmethod
    def connection_url(settings: DatabaseSettings) -> URL:
        return ConnectionValidator.make_url(
            settings.host, settings.port, settings.database,
            settings.username, settings.password, settings.sslmode,
        )

    def save_settings(self, settings: DatabaseSettings) -> None:
        settings.save(self.settings_file)

    def _read_docker_env(self) -> dict[str, str]:
        values = {}
        for line in self.env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                values[key] = value
        required = {"DB_NAME", "DB_USER", "DB_PASSWORD"}
        if not required.issubset(values):
            raise RuntimeError("Arquivo de configuração Docker incompleto.")
        return values
