import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

from services.gateway.src.main import app
from services.profile.src.main import app as profile_app
from services.profile.src.main import service as profile_dependency
from services.profile.src.repository import Base, ProfileRepository
from services.profile.src.service import ProfileService
from services.verdict.src.main import app as verdict_app


class GatewayBoundaryTests(unittest.TestCase):
    def test_thin_path_routes_validated_payload_and_persists_without_network(self):
        profile = json.loads((Path(__file__).parents[2]/"contracts/examples.json").read_text())["profile"]
        engine = create_engine("sqlite://", poolclass=StaticPool,
                               connect_args={"check_same_thread": False},
                               execution_options={"schema_translate_map": {"scd_app": None}})
        Base.metadata.create_all(engine)
        layer = ProfileService(ProfileRepository(engine))
        profile_app.dependency_overrides[profile_dependency] = lambda: layer

        async def route(request):
            target = profile_app if request.url.host == "profile" else verdict_app
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=target)) as inner:
                return await inner.request(request.method, str(request.url), content=request.content,
                                           headers=request.headers)

        def fake_client():
            return httpx.AsyncClient(transport=httpx.MockTransport(route))
        try:
            with patch.dict(os.environ, SCAFFOLD_MODE="true", PROFILE_URL="http://profile:8000", VERDICT_URL="http://verdict:8000"), patch("services.gateway.src.main.client", fake_client), TestClient(app) as client:
                response = client.post("/dev/roundtrip", json={"profile": profile, "idea": "Deadline planner"},
                                       headers={"x-request-id": "offline-roundtrip"})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()["available_hours"], 80)
                self.assertTrue(response.json()["fixture"])
                self.assertEqual(response.json()["request_id"], "offline-roundtrip")
                stored = layer.get(profile["user_id"])
                self.assertIsNotNone(stored)
                assert stored is not None
                self.assertEqual(stored.version, 1)
        finally:
            profile_app.dependency_overrides.clear()
            engine.dispose()

    def test_invalid_dependency_payload_returns_safe_error(self):
        profile = json.loads((Path(__file__).parents[2]/"contracts/examples.json").read_text())["profile"]
        def bad_response(request):
            return httpx.Response(200, json={"not_a_profile": True})
        def fake_client():
            return httpx.AsyncClient(transport=httpx.MockTransport(bad_response))
        with patch.dict(os.environ, SCAFFOLD_MODE="true"), patch("services.gateway.src.main.client", fake_client), TestClient(app) as client:
            response = client.post("/dev/roundtrip", json={"profile": profile, "idea": "Deadline planner"})
            self.assertEqual(response.status_code, 503)
            self.assertEqual(response.json()["code"], "DEPENDENCY_UNAVAILABLE")

    def test_development_route_off_by_default(self):
        profile = json.loads((Path(__file__).parents[2]/"contracts/examples.json").read_text())["profile"]
        with patch.dict(os.environ, SCAFFOLD_MODE="false"), TestClient(app) as client:
            self.assertEqual(client.post("/dev/roundtrip", json={"profile": profile, "idea": "Deadline planner"}).status_code, 404)
