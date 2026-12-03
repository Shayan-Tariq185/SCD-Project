import json
import unittest
from pathlib import Path

from contracts.models import ThinRequest
from services.verdict.src.thin import transport_fixture


class ThinFixtureTests(unittest.TestCase):
    def test_fixture_abstains_and_does_not_invent_scores(self):
        profile = json.loads((Path(__file__).parents[2]/"contracts/examples.json").read_text())["profile"]
        payload = ThinRequest(profile=profile, idea="Coursework deadline planner")
        result = transport_fixture(payload, "test-id")
        self.assertTrue(result.fixture)
        self.assertEqual(result.available_hours, 80)
        self.assertEqual(result.verdict, "INSUFFICIENT_EVIDENCE")
        self.assertEqual(result.request_id, "test-id")
        self.assertNotIn("scores", result.model_dump())
        self.assertEqual(result, transport_fixture(payload, "test-id"))


if __name__ == "__main__":
    unittest.main()
