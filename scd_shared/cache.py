"""Version-complete result cache. Only trusted service code may write results."""
import hashlib
import json
import logging
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class ResultScope:
    user_id: str
    profile_version: int
    idea_id: str
    idea_version: int
    rubric_version: str
    config_version: str
    model_version: str
    snapshot_version: str
    prompt_version: str
    engine_version: str


class ResultCache:
    def __init__(self, backend, ttl: int = 300):
        if not 1 <= ttl <= 3600:
            raise ValueError("Cache TTL must be 1..3600 seconds")
        self.backend, self.ttl = backend, ttl

    def key(self, kind: str, scope: ResultScope, query: str) -> str:
        if kind not in ("retrieval", "verdict"):
            raise ValueError("Unsupported result kind")
        material = json.dumps([asdict(scope), query], sort_keys=True, separators=(",", ":"))
        return f"scd:result:v1:{kind}:{hashlib.sha256(material.encode()).hexdigest()}"

    def get(self, kind: str, scope: ResultScope, query: str):
        try:
            raw = self.backend.get(self.key(kind, scope, query))
            result = json.loads(raw) if raw else None
            if not isinstance(result, dict):
                result = None
            logging.getLogger("scd.cache").info(json.dumps({"kind": kind, "hit": result is not None}))
            return result
        except Exception:
            logging.getLogger("scd.cache").info(json.dumps({"kind": kind, "cache_unavailable": True}))
            return None

    def put(self, kind: str, scope: ResultScope, query: str, value: dict):
        try:
            self.backend.setex(self.key(kind, scope, query), self.ttl, json.dumps(value))
        except Exception:
            logging.getLogger("scd.cache").info(json.dumps({"kind": kind, "cache_unavailable": True}))
