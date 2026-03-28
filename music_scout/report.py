from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path

from music_scout.models import CanonicalEvent


def weekend_window(now: datetime) -> tuple[datetime, datetime]:
    days_until_friday = (4 - now.weekday()) % 7
    start = now.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=days_until_friday)
    end = start + timedelta(days=3)
    return start, end


def top_weekend_events(events: list[CanonicalEvent], now: datetime | None = None, limit: int = 5) -> list[CanonicalEvent]:
    if now is None:
        now = datetime.now(events[0].start_at.tzinfo) if events else datetime.now()
    start, end = weekend_window(now)
    weekend = [event for event in events if start <= event.start_at < end and event.is_live_music]
    return sorted(weekend, key=lambda event: event.score, reverse=True)[:limit]


def render_markdown(events: list[CanonicalEvent], generated_at: datetime | None = None) -> str:
    if generated_at is None:
        generated_at = datetime.now()

    lines = [
        "# Top 5 Live Shows This Weekend",
        "",
        f"_Generated: {generated_at.isoformat(timespec='minutes')}_",
        "",
    ]
    if not events:
        lines.append("No qualifying weekend events were found from the configured sources.")
        return "\n".join(lines) + "\n"

    for index, event in enumerate(events, start=1):
        sample_parts = [f"[{name}]({url})" for name, url in sorted(event.sample_links.items())]
        lines.extend(
            [
                f"## {index}. {event.title}",
                "",
                f"- Artist: {event.artist or 'Unknown'}",
                f"- When: {event.start_at.isoformat(timespec='minutes')}",
                f"- Venue: {event.venue or 'Unknown venue'}",
                f"- City: {event.city or 'Unknown city'}",
                f"- Sources: {', '.join(event.sources)}",
                f"- Confidence: {event.confidence:.2f}",
                f"- Music Score: {event.music_score:.2f}",
                f"- Score: {event.score:.2f}",
                f"- Genres: {', '.join(event.genres)}",
                f"- Samples: {', '.join(sample_parts)}",
                f"- Listing: {event.url}",
                "",
            ]
        )
    return "\n".join(lines)


def write_report(path: str | Path, content: str) -> None:
    Path(path).write_text(content, encoding="utf-8")
