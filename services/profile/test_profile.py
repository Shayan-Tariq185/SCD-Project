import json
import unittest
from pathlib import Path

from sqlalchemy import create_engine

from contracts.models import Profile
from services.profile.src.repository import Base, ProfileRepository
from services.profile.src.service import ProfileService


class ProfileRepositoryTests(unittest.TestCase):
    def test_profile_survives_new_session_in_memory(self):
        engine = create_engine("sqlite://", execution_options={"schema_translate_map": {"scd_app": None}})
        Base.metadata.create_all(engine)  # Ephemeral memory only; never a persistent migration.
        payload = json.loads((Path(__file__).parents[2]/"contracts/examples.json").read_text())["profile"]
        profile = Profile.model_validate(payload)
        ProfileService(ProfileRepository(engine)).save(profile)
        fresh = ProfileService(ProfileRepository(engine))
        self.assertEqual(fresh.get(profile.user_id), profile)
        self.assertIsNone(fresh.get("missing"))
        self.assertTrue(fresh.repository.ready())
        engine.dispose()
