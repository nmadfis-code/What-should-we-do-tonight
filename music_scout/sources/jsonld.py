from __future__ import annotations

from datetime import datetime
import json
import re
from urllib.parse import urljoin
from urllib.request import Request, urlopen

from music_scout.models import EventCandidate
from music_scout.sources.base import SourceAdapter

JSON_LD_SCRIPT_PATTERN = re.compile(
    r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
    re.IGNORECASE | re.DOTALL,
)


def fetch_html(url: str) -> str:
    request = Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0 Safari/537.36"
            )
        },
    )
    with urlopen(request, timeout=20) as response:
        return response.read().decode("utf-8", errors="replace")


def parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None

    normalized = value.replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        # Some event sources emit local datetimes without offsets.
        parsed = parsed.replace(tzinfo=datetime.now().astimezone().tzinfo)
    return parsed


def iter_jsonld_items(blob: object) -> list[dict]:
    items: list[dict] = []
    if isinstance(blob, list):
        for entry in blob:
            items.extend(iter_jsonld_items(entry))
        return items
    if not isinstance(blob, dict):
        return items

    if "@graph" in blob:
        items.extend(iter_jsonld_items(blob["@graph"]))
    if "itemListElement" in blob:
        items.extend(iter_jsonld_items(blob["itemListElement"]))
    if blob.get("@type") == "Event":
        items.append(blob)
    if isinstance(blob.get("item"), dict):
        items.extend(iter_jsonld_items(blob["item"]))
    return items


def extract_jsonld_events(html: str) -> list[dict]:
    events: list[dict] = []
    for raw_blob in JSON_LD_SCRIPT_PATTERN.findall(html):
        try:
            decoded = json.loads(raw_blob.strip())
        except json.JSONDecodeError:
            continue
        events.extend(iter_jsonld_items(decoded))
    return events


def event_from_schema(schema: dict, adapter: SourceAdapter) -> EventCandidate | None:
    start_at = parse_datetime(schema.get("startDate"))
    if start_at is None:
        return None

    performer = schema.get("performer")
    artist = ""
    if isinstance(performer, list) and performer:
        first = performer[0]
        if isinstance(first, dict):
            artist = first.get("name", "")
    elif isinstance(performer, dict):
        artist = performer.get("name", "")

    location = schema.get("location", {})
    address = location.get("address", {}) if isinstance(location, dict) else {}
    city = ""
    if isinstance(address, dict):
        city = address.get("addressLocality", "")

    url = schema.get("url") or adapter.config.url
    if isinstance(url, str):
        url = urljoin(adapter.config.url, url)

    venue = adapter.config.venue
    if isinstance(location, dict):
        venue = location.get("name") or venue

    return EventCandidate(
        title=schema.get("name", "").strip(),
        artist=artist.strip(),
        start_at=start_at,
        venue=venue.strip(),
        city=(city or adapter.config.city).strip(),
        url=url,
        source_name=adapter.config.name,
        source_kind=adapter.config.kind,
        description=str(schema.get("description", "")).strip(),
    )


class JsonLdEventSource(SourceAdapter):
    def fetch_events(self) -> list[EventCandidate]:
        html = fetch_html(self.config.url)
        events = extract_jsonld_events(html)
        candidates: list[EventCandidate] = []
        for schema in events:
            candidate = event_from_schema(schema, self)
            if candidate and candidate.title:
                candidates.append(candidate)
        return candidates
