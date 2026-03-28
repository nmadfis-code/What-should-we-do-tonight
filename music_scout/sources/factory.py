from __future__ import annotations

from music_scout.models import SourceConfig
from music_scout.sources.base import SourceAdapter
from music_scout.sources.jsonld import JsonLdEventSource


def build_source(config: SourceConfig) -> SourceAdapter:
    adapters: dict[str, type[SourceAdapter]] = {
        "venue_jsonld": JsonLdEventSource,
        "eventbrite_jsonld": JsonLdEventSource,
        "bandsintown_jsonld": JsonLdEventSource,
        "songkick_jsonld": JsonLdEventSource,
    }
    adapter_cls = adapters.get(config.kind)
    if adapter_cls is None:
        raise ValueError(f"Unsupported source kind: {config.kind}")
    return adapter_cls(config)
