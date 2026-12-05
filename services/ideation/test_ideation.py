import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from services.ideation.src.main import app


class IdeationScaffoldTests(unittest.TestCase):
    def test_missing_evidence_is_not_claimed_ready(self):
        with (
            patch("httpx.AsyncClient", side_effect=RuntimeError("offline")),
            TestClient(app) as client,
        ):
            self.assertEqual(client.get("/health").status_code, 200)
            self.assertEqual(client.get("/ready").status_code, 503)
            self.assertEqual(client.post("/workflow/unknown", json={}).status_code, 404)
