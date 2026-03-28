from __future__ import annotations

from datetime import datetime, timedelta

from music_scout.models import CanonicalEvent


def score_event(event: CanonicalEvent, now: datetime | None = None) -> CanonicalEvent:
    if now is None:
        now = datetime.now(event.start_at.tzinfo)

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
    event.score = corroboration_score + artist_score + sample_score + genre_score + timing_score + confidence_score
    return event
