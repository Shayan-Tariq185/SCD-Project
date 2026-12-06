"""Application services: authorization and version policy live above SQL."""
import hmac
import time
from functools import lru_cache
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError

from contracts.accounts import Credentials, IdeaEdit, ProfileEdit

from .accounts_repository import (
    AccountProfile,
    AccountsRepository,
    ApprovalRecord,
    Conflict,
    ConversationRecord,
    IdeaRecord,
    RunRecord,
)
from .security import digest, password_hash, password_matches, token

SESSION_SECONDS = 8 * 60 * 60


@lru_cache
def dummy_hash():
    return password_hash("unusable-dummy-password")


class AccountsService:
    def __init__(self, repository: AccountsRepository):
        self.repository = repository

    def register(self, credentials: Credentials) -> str:
        self.auth_limit("register", credentials.username)
        try:
            return self.repository.register(credentials.username,
                                            password_hash(credentials.password.get_secret_value()))
        except IntegrityError:
            raise HTTPException(409, "Account could not be created with this username") from None

    def login(self, credentials: Credentials) -> tuple[str, dict]:
        self.auth_limit("login", credentials.username)
        user = self.repository.user_by_name(credentials.username)
        encoded = user.password_hash if user else dummy_hash()
        valid = password_matches(credentials.password.get_secret_value(), encoded)
        if not user or not valid:
            raise HTTPException(401, "Username or password is incorrect")
        raw, csrf, expiry = token(), token(), time.time() + SESSION_SECONDS
        self.repository.new_session(user.id, digest(raw), csrf, expiry)
        return raw, {"user_id": user.id, "csrf_token": csrf, "expires_at": expiry}

    def auth_limit(self, operation: str, username: str):
        try:
            allowed = self.repository.auth_attempt(digest(f"{operation}:{username}"))
            global_allowed = self.repository.auth_attempt(digest(f"{operation}:all:global"), limit=100)
        except IntegrityError:
            allowed = global_allowed = False
        if not allowed or not global_allowed:
            raise HTTPException(429, "Too many attempts; try again in five minutes")

    def authenticate(self, raw: str | None, csrf: str | None = None, mutate: bool = False):
        record = self.repository.session(digest(raw)) if raw and len(raw) <= 100 else None
        if not record:
            raise HTTPException(401, "Please log in again")
        if mutate and (not csrf or not hmac.compare_digest(csrf, record.csrf)):
            raise HTTPException(403, "Session verification failed; refresh and try again")
        return record

    def profile(self, owner: str) -> dict | None:
        row = self.repository.get(AccountProfile, owner, owner)
        if row:
            row.pop("id", None)
        return row

    def save_profile(self, owner: str, edit: ProfileEdit) -> dict:
        profile = edit.profile(owner).model_dump(mode="json")
        try:
            self.repository.write(AccountProfile, owner, owner, edit.expected_version, profile)
        except (Conflict, IntegrityError):
            raise HTTPException(409, "Profile changed; reload before saving") from None
        return profile

    def owned(self, table, owner: str, key: str) -> dict:
        row = self.repository.get(table, owner, key)
        if not row:
            # Same response for another account's ID and a nonexistent ID.
            raise HTTPException(404, "Record not found")
        return row

    def save_idea(self, owner: str, edit: IdeaEdit, key: str | None = None) -> dict:
        if key:
            self.owned(IdeaRecord, owner, key)
            if edit.expected_version == 0:
                raise HTTPException(409, "An existing idea requires its current version")
        elif edit.expected_version != 0:
            raise HTTPException(422, "New ideas must start at version zero")
        try:
            return self.repository.save_idea(owner, key or uuid4().hex, edit.expected_version,
                                             edit.model_dump(exclude={"expected_version"}))
        except (Conflict, IntegrityError):
            raise HTTPException(409, "Idea changed; reload before saving") from None

    def clarify(self, owner: str, run_id: str, expected: int, message: str) -> dict:
        run = self.owned(RunRecord, owner, run_id)
        if run["state"] != "CLARIFYING":
            raise HTTPException(409, "Run is not accepting clarification")
        row = self.owned(ConversationRecord, owner, run_id)
        messages = row["messages"]
        if len(messages) >= 50:
            raise HTTPException(409, "Conversation limit reached")
        try:
            return self.repository.write(ConversationRecord, owner, run_id, expected,
                                         {"messages": [*messages, {"role": "user", "text": message}]})
        except Conflict:
            raise HTTPException(409, "Conversation changed; reload") from None

    def decide_approval(self, owner: str, key: str, expected: int, decision: str) -> dict:
        row = self.owned(ApprovalRecord, owner, key)
        if row.get("status") != "pending":
            raise HTTPException(409, "Approval already decided")
        payload = {k: v for k, v in row.items() if k not in ("id", "version")}
        payload.update(status=decision, decided_at=time.time())
        try:
            return self.repository.write(ApprovalRecord, owner, key, expected, payload)
        except Conflict:
            raise HTTPException(409, "Approval changed; reload") from None
