from __future__ import annotations

from datetime import datetime, timedelta
import re

from music_scout.models import CanonicalEvent

POSITIVE_LIVE_MUSIC_TERMS = {
    "live music",
    "concert",
    "show",
    "band",
    "trio",
    "quartet",
    "duo",
    "dj",
    "orchestra",
    "singer-songwriter",
    "singer songwriter",
    "jazz",
    "rock",
    "folk",
    "blues",
    "acoustic",
    "hip hop",
    "hip-hop",
    "americana",
    "bluegrass",
    "classical",
}

NEGATIVE_NON_MUSIC_TERMS = {
    "yoga",
    "workshop",
    "class",
    "comedy",
    "movie",
    "film",
    "screening",
    "paint",
    "trivia",
    "bingo",
    "karaoke",
    "market",
    "brunch",
    "dinner",
    "wine tasting",
    "networking",
    "fundraiser",
    "gala",
    "private event",
    "retreat",
}


def tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9-]+", text.lower()))


def music_likeness(event: CanonicalEvent) -> tuple[float, bool]:
    text = " ".join(
        part for part in [event.title, event.artist, event.venue, event.description, " ".join(event.genres)] if part
    ).lower()
    tokens = tokenize(text)

    positive_hits = sum(1 for term in POSITIVE_LIVE_MUSIC_TERMS if term in text or term in tokens)
    negative_hits = sum(1 for term in NEGATIVE_NON_MUSIC_TERMS if term in text)

    artist_signal = 1 if event.artist else 0
    genre_signal = 1 if event.genres and event.genres != ["unknown"] else 0
    source_signal = 1 if len(event.sources) >= 2 else 0

    score = (positive_hits * 18) + (artist_signal * 16) + (genre_signal * 10) + (source_signal * 8) - (negative_hits * 30)

    likely_live_music = score >= 24 and positive_hits > 0 and negative_hits == 0
    return float(score), likely_live_music


def score_event(event: CanonicalEvent, now: datetime | None = None) -> CanonicalEvent:
    if now is None:
        now = datetime.now(event.start_at.tzinfo)

    music_score, is_live_music = music_likeness(event)
    corroboration_score = 28 * len(event.sources)
    artist_score = 12 if event.artist else 0
    sample_score = 10 if event.sample_links else 0
    genre_score = 8 if event.genres and event.genres != ["unknown"] else 0

    if now <= event.start_at <= now + timedelta(days=3):
        timing_score = 18
    elif event.start_at > now:
        timing_score = 6
    else:
        timing_score = -25

    confidence_score = round(event.confidence * 20, 2)
    music_bonus = 24 if is_live_music else -45
    event.music_score = music_score
    event.is_live_music = is_live_music
    event.score = (
        corroboration_score
        + artist_score
        + sample_score
        + genre_score
        + timing_score
        + confidence_score
        + music_score
        + music_bonus
    )
    return event
