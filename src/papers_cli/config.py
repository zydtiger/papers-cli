from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from .errors import PapersError

_APP_NAME = "papers-cli"


@dataclass(frozen=True, slots=True)
class AppPaths:
    data_dir: Path
    cache_dir: Path

    @property
    def database_path(self) -> Path:
        return self.data_dir / "papers.sqlite3"

    @property
    def objects_dir(self) -> Path:
        return self.data_dir / "objects" / "sha256"

    @property
    def download_cache_dir(self) -> Path:
        """Return the disposable cache location for incomplete PDF downloads."""
        return self.cache_dir / "downloads"


def _override(name: str) -> Path | None:
    value = os.environ.get(name)
    if not value:
        return None
    path = Path(value).expanduser()
    if not path.is_absolute():
        raise PapersError("invalid_config", f"{name} must be an absolute path", exit_code=2)
    return path


def _xdg_dir(env_name: str, *fallback_parts: str) -> Path:
    value = os.environ.get(env_name)
    if value:
        candidate = Path(value).expanduser()
        if candidate.is_absolute():
            return candidate / _APP_NAME
    return Path.home().joinpath(*fallback_parts, _APP_NAME)


def get_paths() -> AppPaths:
    return AppPaths(
        data_dir=_override("PAPERS_CLI_DATA_DIR") or _xdg_dir("XDG_DATA_HOME", ".local", "share"),
        cache_dir=_override("PAPERS_CLI_CACHE_DIR") or _xdg_dir("XDG_CACHE_HOME", ".cache"),
    )


def ensure_paths(paths: AppPaths) -> None:
    try:
        paths.data_dir.mkdir(parents=True, exist_ok=True)
        paths.cache_dir.mkdir(parents=True, exist_ok=True)
        paths.objects_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise PapersError(
            "storage_initialize", "Unable to initialize the local collection", exit_code=5
        ) from exc
