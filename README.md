# Local Live Music Scout (Monterey / Bay Area)

A Python starter project for an agent that finds real, worth-going-to live music instead of dumping raw listings spam.

## What It Does

- Pulls event candidates from venue websites and listing platforms
- Normalizes messy event data into a shared event model
- Deduplicates overlapping listings from different sources
- Enriches events with genre guesses plus Spotify and YouTube search links
- Scores events based on corroboration, recency, and signal quality
- Produces a markdown report with the top 5 shows this weekend
- Optionally exports those picks to an `.ics` calendar file

## Agent Concepts In This Scaffold

- Multi-source retrieval through pluggable source adapters
- Reconciliation and entity resolution across duplicate event listings
- Confidence scoring from corroboration and event quality signals
- A clear path for later upgrades to LLM ranking, APIs, or browser automation

## Project Layout

```text
music_scout/
  __init__.py
  __main__.py
  calendar_export.py
  config.py
  dedupe.py
  enrich.py
  main.py
  models.py
  report.py
  scoring.py
  sources/
    base.py
    factory.py
    jsonld.py
tests/
sources.toml
pyproject.toml
README.md
```

## Setup

```bash
cd "/Users/nicolemadfis/Documents/Codex projects/What-should-we-do-tonight"
python3 -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

## Configure Sources

Edit `sources.toml` with the venue pages and listing URLs you want to monitor.
The starter config is already preloaded with real Monterey and Carmel sources.

Each source uses a `kind` that maps to an adapter:

- `venue_jsonld`
- `eventbrite_jsonld`
- `bandsintown_jsonld`
- `songkick_jsonld`

These starter adapters fetch HTML and look for `Event` data in JSON-LD script blocks. That gives you a useful baseline for messy public event pages without needing private APIs.

The current Monterey / Carmel source set includes:

- Golden State Theatre
- Sunset Center
- Folktale Winery
- Pearl Hour
- Barmel
- Cibo
- Eventbrite Monterey music listings
- Bandsintown Monterey
- Songkick venue pages for Golden State Theatre and Sly McFly's

Some of those pages are highly structured and some are not. If a specific venue does not yield events with the generic JSON-LD adapter, the next step is to add a custom parser for that venue instead of removing it from coverage.

## Usage

Run the scout:

```bash
python -m music_scout
```

Write the markdown report somewhere else:

```bash
python -m music_scout --output reports/weekend.md
```

Also export an `.ics` calendar:

```bash
python -m music_scout --calendar reports/weekend.ics
```

Use a different config file:

```bash
python -m music_scout --config my-sources.toml
```

## How Scoring Works

The default ranker prefers events that have:

- Multiple independent sources confirming the same show
- An identified artist name
- Music-specific genre cues
- Sample links that make quick listening possible
- A weekend date close to now

The scoring is intentionally readable and rule-based so you can tune it fast.

## Good Next Upgrades

- Add per-site parsers for venues that do not expose JSON-LD
- Use Spotify or YouTube APIs instead of search links
- Add LLM-based ranking that reads artist bios and venue context
- Store prior runs to avoid recommending the same event too often
- Add browser automation for websites that render events client-side

## Run Tests

```bash
pytest
```
