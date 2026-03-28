from datetime import datetime
import unittest

from music_scout.dedupe import reconcile_events
from music_scout.models import EventCandidate


class ReconcileEventsTests(unittest.TestCase):
    def test_reconcile_events_merges_overlapping_listings(self) -> None:
        first = EventCandidate(
            title="The Midnight Hour Live",
            artist="The Midnight Hour",
            start_at=datetime.fromisoformat("2026-03-28T20:00:00-07:00"),
            venue="Golden State Theatre",
            city="Monterey",
            url="https://example.com/venue",
            source_name="Venue Site",
            source_kind="venue_jsonld",
            description="Jazz-funk night",
        )
        second = EventCandidate(
            title="The Midnight Hour - Live",
            artist="The Midnight Hour",
            start_at=datetime.fromisoformat("2026-03-28T20:30:00-07:00"),
            venue="Golden State Theater",
            city="Monterey",
            url="https://example.com/songkick",
            source_name="Songkick",
            source_kind="songkick_jsonld",
            description="Late show",
        )

        reconciled = reconcile_events([first, second])

        self.assertEqual(len(reconciled), 1)
        self.assertEqual(reconciled[0].sources, ["Songkick", "Venue Site"])
        self.assertGreater(reconciled[0].confidence, 0.45)


if __name__ == "__main__":
    unittest.main()
