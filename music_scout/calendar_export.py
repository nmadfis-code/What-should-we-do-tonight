from __future__ import annotations

from pathlib import Path

from music_scout.models import CanonicalEvent


def escape_ics(value: str) -> str:
    return value.replace("\\", "\\\\").replace(",", r"\,").replace(";", r"\;").replace("\n", r"\n")


def render_ics(events: list[CanonicalEvent]) -> str:
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Local Live Music Scout//EN",
    ]
    for event in events:
        lines.extend(
            [
                "BEGIN:VEVENT",
                f"UID:{abs(hash((event.title, event.start_at.isoformat(), event.venue)))}@local-live-music-scout",
                f"DTSTART:{event.start_at.strftime('%Y%m%dT%H%M%S')}",
                f"SUMMARY:{escape_ics(event.title)}",
                f"LOCATION:{escape_ics(', '.join(part for part in [event.venue, event.city] if part))}",
                f"DESCRIPTION:{escape_ics(event.description or event.url)}",
                f"URL:{event.url}",
                "END:VEVENT",
            ]
        )
    lines.append("END:VCALENDAR")
    return "\n".join(lines) + "\n"


def write_calendar(path: str | Path, content: str) -> None:
    Path(path).write_text(content, encoding="utf-8")
