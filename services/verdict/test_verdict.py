import os
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from services.verdict.src.main import app


class VerdictScaffoldTests(unittest.TestCase):
    def test_live_and_ready_without_model(self):
        with TestClient(app) as client:
            self.assertEqual(client.get("/health").status_code, 200)
            self.assertEqual(client.get("/ready").status_code, 200)

    def test_invalid_body_returns_safe_contract_error(self):
        with patch.dict(os.environ, SCAFFOLD_MODE="true"), TestClient(app) as client:
            result = client.post("/dev/verdict", json={"password": "not-in-errors"})
            self.assertEqual(result.status_code, 422)
            self.assertEqual(result.json()["code"], "INVALID_INPUT")
            self.assertNotIn("not-in-errors", result.text)
