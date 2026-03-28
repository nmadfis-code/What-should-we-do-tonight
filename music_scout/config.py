from __future__ import annotations

from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - exercised on Python < 3.11
    try:
        import tomli as tomllib
    except ModuleNotFoundError:  # pragma: no cover - exercised before install
        tomllib = None

from music_scout.models import SourceConfig


def load_sources(path: str | Path) -> list[SourceConfig]:
    if tomllib is None:
        raise RuntimeError(
            "TOML support is unavailable. Install project dependencies first with "
            "`pip install -e .`."
        )
    data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    entries = data.get("source", [])
    return [
        SourceConfig(
            name=entry["name"],
            kind=entry["kind"],
            url=entry["url"],
            city=entry.get("city", ""),
            venue=entry.get("venue", ""),
        )
        for entry in entries
    ]
