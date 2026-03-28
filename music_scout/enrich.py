from __future__ import annotations

from urllib.parse import quote_plus

from music_scout.models import CanonicalEvent

GENRE_KEYWORDS = {
    "jazz": {"jazz", "bebop", "swing"},
    "rock": {"rock", "indie", "punk", "shoegaze"},
    "electronic": {"edm", "house", "techno", "electronic", "dj"},
    "country": {"country", "americana", "bluegrass"},
    "latin": {"latin", "salsa", "cumbia", "reggaeton"},
    "hip-hop": {"hip-hop", "hip hop", "rap"},
    "folk": {"folk", "singer-songwriter", "acoustic"},
}


def guess_genres(event: CanonicalEvent) -> list[str]:
    text = f"{event.title} {event.artist} {event.description}".lower()
    matches = [genre for genre, keywords in GENRE_KEYWORDS.items() if any(word in text for word in keywords)]
    return matches or ["unknown"]


def build_sample_links(event: CanonicalEvent) -> dict[str, str]:
    query = quote_plus(" ".join(part for part in [event.artist, event.title] if part))
    return {
        "spotify": f"https://open.spotify.com/search/{query}",
        "youtube": f"https://www.youtube.com/results?search_query={query}",
    }


def enrich_event(event: CanonicalEvent) -> CanonicalEvent:
    if not event.genres:
        event.genres = guess_genres(event)
    if not event.sample_links:
        event.sample_links = build_sample_links(event)
    return event
