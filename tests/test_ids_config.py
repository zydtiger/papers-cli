from __future__ import annotations

import uuid

import pytest

from papers_cli.config import AppPaths, ensure_paths, get_paths
from papers_cli.errors import PapersError
from papers_cli.ids import uuid7


def test_uuid7_has_correct_version_and_variant() -> None:
    identifier = uuid.UUID(uuid7())
    assert identifier.version == 7
    assert identifier.variant == uuid.RFC_4122


def test_paths_honor_absolute_overrides(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "xdg-data"))
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "xdg-cache"))
    monkeypatch.setenv("PAPERS_CLI_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("PAPERS_CLI_CACHE_DIR", str(tmp_path / "cache"))
    paths = get_paths()
    assert paths.data_dir == tmp_path / "data"
    assert paths.cache_dir == tmp_path / "cache"
    assert paths.download_cache_dir == tmp_path / "cache" / "downloads"


def test_paths_honor_xdg_env_vars(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    monkeypatch.delenv("PAPERS_CLI_DATA_DIR", raising=False)
    monkeypatch.delenv("PAPERS_CLI_CACHE_DIR", raising=False)
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "xdg-data"))
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "xdg-cache"))
    paths = get_paths()
    assert paths.data_dir == tmp_path / "xdg-data" / "papers-cli"
    assert paths.cache_dir == tmp_path / "xdg-cache" / "papers-cli"
    assert paths.download_cache_dir == tmp_path / "xdg-cache" / "papers-cli" / "downloads"


@pytest.mark.parametrize(
    ("xdg_data", "xdg_cache"),
    [
        (None, None),
        ("", ""),
        ("relative/data", "relative/cache"),
    ],
)
def test_paths_fall_back_to_xdg_defaults(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
    xdg_data: str | None,
    xdg_cache: str | None,
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.delenv("PAPERS_CLI_DATA_DIR", raising=False)
    monkeypatch.delenv("PAPERS_CLI_CACHE_DIR", raising=False)
    if xdg_data is None:
        monkeypatch.delenv("XDG_DATA_HOME", raising=False)
    else:
        monkeypatch.setenv("XDG_DATA_HOME", xdg_data)
    if xdg_cache is None:
        monkeypatch.delenv("XDG_CACHE_HOME", raising=False)
    else:
        monkeypatch.setenv("XDG_CACHE_HOME", xdg_cache)

    paths = get_paths()
    assert paths.data_dir == tmp_path / ".local" / "share" / "papers-cli"
    assert paths.cache_dir == tmp_path / ".cache" / "papers-cli"
    assert "Library" not in paths.data_dir.parts
    assert "Library" not in paths.cache_dir.parts


def test_path_initialization_does_not_create_data_staging_directory(tmp_path) -> None:
    configured = AppPaths(tmp_path / "data", tmp_path / "cache")
    ensure_paths(configured)
    assert not (configured.data_dir / ".staging").exists()
    assert not configured.download_cache_dir.exists()


def test_paths_reject_relative_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PAPERS_CLI_DATA_DIR", "relative")
    with pytest.raises(PapersError, match="absolute"):
        get_paths()
