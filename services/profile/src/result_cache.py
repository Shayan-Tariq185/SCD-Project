"""Trusted integration adapter; no public cache writes or arbitrary version overrides.

M3/partner services must supply frozen rubric/model/evidence versions and an
authorized producer. Production retrieval/scoring producers are not implemented here.
"""
from collections.abc import Callable
from dataclasses import dataclass

from fastapi import HTTPException

from scd_shared.cache import ResultCache, ResultScope

from .accounts import AccountsService
from .accounts_repository import IdeaRecord


@dataclass(frozen=True)
class ResultVersions:
    rubric: str
    config: str
    model: str
    snapshot: str
    prompt: str
    engine: str

    def __post_init__(self):
        if not all(isinstance(value, str) and value for value in vars(self).values()):
            raise ValueError("All result version identifiers are required")


class CachedResults:
    def __init__(self, accounts: AccountsService, cache: ResultCache):
        self.accounts, self.cache = accounts, cache

    def resolve(self, kind: str, owner: str, idea_id: str, query: str, versions: ResultVersions,
                producer: Callable[[], dict]) -> tuple[dict, bool]:
        profile = self.accounts.profile(owner)
        idea = self.accounts.owned(IdeaRecord, owner, idea_id)
        if not profile:
            raise HTTPException(409, "Save your profile before requesting results")
        scope = ResultScope(owner, profile["version"], idea_id, idea["version"], versions.rubric,
                            versions.config, versions.model, versions.snapshot, versions.prompt,
                            versions.engine)
        cached = self.cache.get(kind, scope, query)
        if isinstance(cached, dict):
            return cached, True
        result = producer()
        self.cache.put(kind, scope, query, result)
        return result, False
