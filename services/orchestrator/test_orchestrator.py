import unittest

from fastapi.testclient import TestClient

from services.orchestrator.src.main import app


class WorkflowScaffoldTests(unittest.TestCase):
    def test_missing_workflow_is_not_claimed_ready(self):
        with TestClient(app) as client:
            self.assertEqual(client.get("/health").status_code, 200)
            self.assertEqual(client.get("/ready").status_code, 503)
            self.assertEqual(client.post("/runs").status_code, 501)
