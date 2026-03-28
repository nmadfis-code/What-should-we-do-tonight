from __future__ import annotations

from abc import ABC, abstractmethod

from music_scout.models import EventCandidate, SourceConfig


class SourceAdapter(ABC):
    def __init__(self, config: SourceConfig) -> None:
        self.config = config

    @abstractmethod
    def fetch_events(self) -> list[EventCandidate]:
        raise NotImplementedError
