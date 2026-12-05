import unittest

from fastapi.testclient import TestClient

from scd_shared.runtime import make_app


class ProbeAndErrorTests(unittest.TestCase):
    def test_alive_is_not_ready_when_dependency_is_down(self):
        async def missing():
            return {"db": False}
        with TestClient(make_app("test", missing)) as client:
            self.assertEqual(client.get("/health").status_code, 200)
            self.assertEqual(client.get("/ready").status_code, 503)
            response = client.get("/ready", headers={"x-request-id": "known-123"})
            self.assertEqual(response.headers["x-request-id"], "known-123")

    def test_probe_errors_and_internal_errors_do_not_leak_secrets(self):
        async def broken():
            raise RuntimeError("password=do-not-leak")
        app = make_app("test", broken)
        @app.get("/explode")
        async def explode():
            raise RuntimeError("password=do-not-leak")
        with TestClient(app) as client:
            for path, status in [("/ready", 503), ("/explode", 500)]:
                result = client.get(path)
                self.assertEqual(result.status_code, status)
                self.assertNotIn("do-not-leak", result.text)

    def test_all_good_dependencies_are_ready(self):
        async def good():
            return {"db": True, "cache": True}
        with TestClient(make_app("test", good)) as client:
            self.assertTrue(client.get("/ready").json()["ready"])
