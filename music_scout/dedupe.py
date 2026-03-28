from __future__ import annotations

from datetime import timedelta
from difflib import SequenceMatcher

from music_scout.models import CanonicalEvent, EventCandidate


def normalize_text(value: str) -> str:
    return "".join(ch.lower() for ch in value if ch.isalnum() or ch.isspace()).strip()


def similarity(left: str, right: str) -> float:
    return SequenceMatcher(a=normalize_text(left), b=normalize_text(right)).ratio()


def looks_like_same_event(left: EventCandidate, right: EventCandidate) -> bool:
    title_match = similarity(left.title, right.title) >= 0.82
    artist_match = not left.artist or not right.artist or similarity(left.artist, right.artist) >= 0.8
    city_match = not left.city or not right.city or normalize_text(left.city) == normalize_text(right.city)
    venue_match = not left.venue or not right.venue or similarity(left.venue, right.venue) >= 0.72
    time_match = abs(left.start_at - right.start_at) <= timedelta(hours=4)
    return title_match and artist_match and city_match and venue_match and time_match


def merge_group(events: list[EventCandidate]) -> CanonicalEvent:
    primary = min(events, key=lambda event: len(event.title))
    sources = sorted({event.source_name for event in events})
    evidence_urls = sorted({event.url for event in events})
    description = max((event.description for event in events), key=len, default="")
    return CanonicalEvent(
        title=primary.title,
        artist=primary.artist,
        start_at=primary.start_at,
        venue=primary.venue,
        city=primary.city,
        url=primary.url,
        description=description,
        sources=sources,
        evidence_urls=evidence_urls,
        confidence=min(1.0, 0.45 + 0.2 * (len(sources) - 1)),
    )


def reconcile_events(events: list[EventCandidate]) -> list[CanonicalEvent]:
    remaining = sorted(events, key=lambda event: event.start_at)
    groups: list[list[EventCandidate]] = []

    for event in remaining:
        for group in groups:
            if any(looks_like_same_event(event, existing) for existing in group):
                group.append(event)
                break
        else:
            groups.append([event])

    return [merge_group(group) for group in groups]
