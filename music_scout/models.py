from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass(frozen=True)
class SourceConfig:
    name: str
    kind: str
    url: str
    city: str = ""
    venue: str = ""


@dataclass(frozen=True)
class EventCandidate:
    title: str
    artist: str
    start_at: datetime
    venue: str
    city: str
    url: str
    source_name: str
    source_kind: str
    description: str = ""


@dataclass
class CanonicalEvent:
    title: str
    artist: str
    start_at: datetime
    venue: str
    city: str
    url: str
    description: str = ""
    sources: list[str] = field(default_factory=list)
    evidence_urls: list[str] = field(default_factory=list)
    genres: list[str] = field(default_factory=list)
    sample_links: dict[str, str] = field(default_factory=dict)
    confidence: float = 0.0
    music_score: float = 0.0
    is_live_music: bool = False
    score: float = 0.0
