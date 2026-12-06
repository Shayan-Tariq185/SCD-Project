import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from services.orchestrator.src.main import app


class WorkflowScaffoldTests(unittest.TestCase):
    def test_missing_workflow_is_not_claimed_ready(self):
        with (
            patch(
                "services.orchestrator.src.main.coordinator", side_effect=RuntimeError("offline")
            ),
            TestClient(app) as client,
        ):
            self.assertEqual(client.get("/health").status_code, 200)
            self.assertEqual(client.get("/ready").status_code, 503)
            self.assertEqual(client.post("/runs", json={}).status_code, 401)
