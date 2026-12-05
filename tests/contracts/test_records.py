import json
import unittest
from pathlib import Path

from pydantic import ValidationError

from contracts.export_schema import export
from contracts.models import Config, DimensionScore, Evidence, Profile, Usage

ROOT = Path(__file__).resolve().parents[2]
PROFILE = json.loads((ROOT / "contracts/examples.json").read_text())["profile"]


class ContractValidationTests(unittest.TestCase):
    def test_profile_and_capacity_semantics(self):
        profile = Profile.model_validate(PROFILE)
        self.assertEqual(profile.hours_per_week*profile.weeks_available*profile.team_size, 80)

    def test_invalid_profile_values(self):
        for patch in ({"hours_per_week": -1}, {"hours_per_week": 169}, {"hours_per_week": float("nan")},
                      {"team_size": 0}, {"team_size": True}, {"goal": "profit"},
                      {"hours_semantics": "team_total"}, {"unexpected": "value"},
                      {"user_id": "x"*201}):
            with self.subTest(patch=patch), self.assertRaises(ValidationError):
                Profile.model_validate(PROFILE | patch)

    def test_score_requires_bounded_values_and_real_ids(self):
        base = dict(dimension="demand_pain", score=3.5, confidence=.7,
                    evidence_ids=["card#chunk"], features={}, reason="Supported quote",
                    rubric_version="r1", model="fixture", prompt_version="p1")
        DimensionScore.model_validate(base)
        for patch in ({"score": 5.1}, {"confidence": -0.1}, {"evidence_ids": []},
                      {"dimension": "revenue"}, {"evidence_ids": ["x", "x"]}):
            with self.subTest(patch=patch), self.assertRaises(ValidationError):
                DimensionScore.model_validate(base | patch)

    def test_evidence_identity_and_url(self):
        base = dict(evidence_id="card#chunk", card_id="card", chunk_id="chunk", quote="public text",
                    source="fixture", url="https://example.org/card", retrieved_at="2026-12-03T00:00:00Z",
                    provenance_group="original", snapshot_version="s1")
        Evidence.model_validate(base)
        for patch in ({"evidence_id": "other#chunk"}, {"url": "file:///secret"}):
            with self.subTest(patch=patch), self.assertRaises(ValidationError):
                Evidence.model_validate(base | patch)

    def test_config_is_complete_and_sums_to_100(self):
        base = dict(version="fixture", goal="portfolio",
                    weights=dict(demand_pain=15, competition=15, differentiation=15,
                                 feasibility=25, risk=10, learning=20),
                    thresholds=dict(T_go=70, T_no=50, floor=1.5), confidence_threshold=.5,
                    sensitivity_version="not-implemented", whatif_search_version="not-implemented")
        Config.model_validate(base)
        for patch in ({"weights": {"demand_pain": 100}}, {"weights": {k: 1 for k in base["weights"]}},
                      {"thresholds": dict(T_go=40, T_no=50, floor=1.5)}):
            with self.subTest(patch=patch), self.assertRaises(ValidationError):
                Config.model_validate(base | patch)

    def test_budget_counts_reject_fractional_or_negative_usage(self):
        base = dict(requests=1, tokens=5, pages=0, steps=1, cost_usd=0)
        Usage.model_validate(base)
        for patch in ({"tokens": .5}, {"pages": -1}, {"cost_usd": float("inf")}):
            with self.subTest(patch=patch), self.assertRaises(ValidationError):
                Usage.model_validate(base | patch)

    def test_generated_schema_is_current_and_all_local_refs_resolve(self):
        text = (ROOT / "contracts/schema.json").read_text(encoding="utf-8")
        self.assertEqual(text, export(), "Run python -m contracts.export_schema")
        schema = json.loads(text)
        def walk(value):
            if isinstance(value, dict):
                if "$ref" in value:
                    self.assertIn(value["$ref"].split("/")[-1], schema["$defs"])
                for child in value.values():
                    walk(child)
            elif isinstance(value, list):
                for child in value:
                    walk(child)
        walk(schema)


if __name__ == "__main__":
    unittest.main()
