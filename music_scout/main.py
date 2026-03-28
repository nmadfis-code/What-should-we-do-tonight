from __future__ import annotations

import argparse
from datetime import datetime

from music_scout.calendar_export import render_ics, write_calendar
from music_scout.config import load_sources
from music_scout.dedupe import reconcile_events
from music_scout.enrich import enrich_event
from music_scout.report import render_markdown, top_weekend_events, write_report
from music_scout.scoring import score_event
from music_scout.sources.factory import build_source


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Scout local live music and rank the best shows this weekend.")
    parser.add_argument("--config", default="sources.toml", help="Path to the source config TOML.")
    parser.add_argument("--output", default="weekend-shows.md", help="Where to write the markdown report.")
    parser.add_argument("--calendar", default="", help="Optional path for an .ics calendar export.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    source_configs = load_sources(args.config)
    candidates = []

    for config in source_configs:
        adapter = build_source(config)
        try:
            candidates.extend(adapter.fetch_events())
        except Exception as exc:
            print(f"Skipping {config.name}: {exc}")

    reconciled = reconcile_events(candidates)
    enriched = [enrich_event(event) for event in reconciled]
    scored = [score_event(event, now=datetime.now(event.start_at.tzinfo)) for event in enriched]
    top_picks = top_weekend_events(scored)

    report = render_markdown(top_picks)
    write_report(args.output, report)
    print(f"Wrote weekend report to {args.output}")

    if args.calendar:
        calendar_text = render_ics(top_picks)
        write_calendar(args.calendar, calendar_text)
        print(f"Wrote calendar export to {args.calendar}")

    return 0
