from __future__ import annotations

import os
import secrets
import subprocess
import time
from pathlib import Path


class DockerManagerError(RuntimeError):
    pass


class DockerManager:
    def __init__(self, compose_file: Path, env_file: Path, project_name: str = "stocklog"):
        self.compose_file = compose_file.resolve()
        self.env_file = env_file.resolve()
        self.project_name = project_name

    def _run(self, args: list[str], timeout: int = 120) -> str:
        command = [
            "docker", "compose",
            "--project-name", self.project_name,
            "--env-file", str(self.env_file),
            "--file", str(self.compose_file),
            *args,
        ]
        try:
            result = subprocess.run(
                command, capture_output=True, text=True,
                timeout=timeout, check=False,
            )
        except FileNotFoundError as exc:
            raise DockerManagerError(
                "Docker CLI não encontrado. Instale o Docker Desktop."
            ) from exc
        except subprocess.TimeoutExpired as exc:
            raise DockerManagerError("O comando Docker excedeu o tempo limite.") from exc

        if result.returncode != 0:
            detail = (result.stderr or result.stdout).strip()
            raise DockerManagerError(detail or "Falha ao executar Docker Compose.")
        return result.stdout.strip()

    @staticmethod
    def docker_available() -> bool:
        try:
            result = subprocess.run(
                ["docker", "info"], capture_output=True,
                text=True, timeout=10, check=False,
            )
            return result.returncode == 0
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return False

    def create_env_if_missing(self) -> None:
        if self.env_file.exists():
            return
        self.env_file.parent.mkdir(parents=True, exist_ok=True)
        password = secrets.token_urlsafe(32)
        content = (
            "DB_NAME=stocklog\n"
            "DB_USER=stocklog_app\n"
            f"DB_PASSWORD={password}\n"
        )
        # Exclusivo: não sobrescreve credenciais já existentes.
        with self.env_file.open("x", encoding="utf-8") as file:
            file.write(content)

    def start(self, wait_seconds: int = 120) -> tuple[str, int]:
        if not self.compose_file.exists():
            raise DockerManagerError(f"Compose não encontrado: {self.compose_file}")
        if not self.docker_available():
            raise DockerManagerError(
                "Docker Desktop não está disponível. Abra o Docker Desktop e tente novamente."
            )

        self.create_env_if_missing()
        self._run(["up", "-d"], timeout=wait_seconds)

        deadline = time.monotonic() + wait_seconds
        while time.monotonic() < deadline:
            status = self._run([
                "ps", "--format", "{{.Health}}",
            ], timeout=15)
            if "healthy" in status.lower():
                break
            # Alguns ambientes não exibem health no `ps`; consulta o container.
            inspect = subprocess.run(
                ["docker", "inspect", "--format",
                 "{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}",
                 "stocklog-db"],
                capture_output=True, text=True, timeout=10, check=False,
            )
            if inspect.returncode == 0 and inspect.stdout.strip().lower() == "healthy":
                break
            time.sleep(2)
        else:
            raise DockerManagerError(
                "O PostgreSQL não ficou saudável dentro do tempo esperado. "
                "Consulte os logs com: docker logs stocklog-db"
            )

        published = self._run(["port", "postgres", "5432"], timeout=15)
        # Saída esperada: 127.0.0.1:49172
        try:
            host, port_text = published.rsplit(":", 1)
            return host, int(port_text)
        except (ValueError, TypeError) as exc:
            raise DockerManagerError(
                f"Não foi possível identificar a porta publicada: {published}"
            ) from exc

    def stop(self) -> None:
        if self.env_file.exists() and self.docker_available():
            self._run(["stop"], timeout=60)

    def logs(self) -> str:
        return self._run(["logs", "--no-color", "postgres"], timeout=30)
