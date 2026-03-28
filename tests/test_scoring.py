from datetime import datetime
import unittest

from music_scout.models import CanonicalEvent
from music_scout.scoring import score_event


class ScoreEventTests(unittest.TestCase):
    def test_score_event_rewards_corroborated_weekend_shows(self) -> None:
        event = CanonicalEvent(
            title="Neon Harbor",
            artist="Neon Harbor",
            start_at=datetime.fromisoformat("2026-03-28T21:00:00-07:00"),
            venue="Catalyst",
            city="Santa Cruz",
            url="https://example.com/show",
            sources=["Venue Site", "Bandsintown", "Songkick"],
            genres=["rock"],
            sample_links={"spotify": "https://open.spotify.com/search/neon+harbor"},
            confidence=0.85,
        )

        scored = score_event(event, now=datetime.fromisoformat("2026-03-27T12:00:00-07:00"))

        self.assertGreater(scored.score, 100)


if __name__ == "__main__":
    unittest.main()
