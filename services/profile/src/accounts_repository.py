"""M2 owns durable application state; partner owns knowledge and trace indexes."""
import time
from uuid import uuid4

from sqlalchemy import JSON, Float, ForeignKey, Integer, String, delete, select, update
from sqlalchemy.engine import Engine, ScalarResult
from sqlalchemy.orm import Mapped, Session, mapped_column

from .repository import Base


class UserRecord(Base):
    __tablename__ = "users"
    __table_args__ = {"schema": "scd_app"}
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    username: Mapped[str] = mapped_column(String(64), unique=True)
    password_hash: Mapped[str] = mapped_column(String(300))


class SessionRecord(Base):
    __tablename__ = "sessions"
    __table_args__ = {"schema": "scd_app"}
    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("scd_app.users.id"), index=True)
    csrf: Mapped[str] = mapped_column(String(100))
    expires_at: Mapped[float] = mapped_column(Float)


class AuthWindow(Base):
    __tablename__ = "auth_windows"
    __table_args__ = {"schema": "scd_app"}
    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    attempts: Mapped[int] = mapped_column(Integer)
    expires_at: Mapped[float] = mapped_column(Float)


class DocumentRecord(Base):
    # Separate record kinds use dedicated tables via the subclasses below.
    __abstract__ = True
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    owner_id: Mapped[str] = mapped_column(String(64), index=True)
    version: Mapped[int] = mapped_column(Integer)
    payload: Mapped[dict] = mapped_column(JSON)


class AccountProfile(DocumentRecord):
    __tablename__ = "profiles"
    __table_args__ = {"schema": "scd_app"}


class IdeaRecord(DocumentRecord):
    __tablename__ = "ideas"
    __table_args__ = {"schema": "scd_app"}


class IdeaVersion(DocumentRecord):
    __tablename__ = "idea_versions"
    __table_args__ = {"schema": "scd_app"}


class RunRecord(DocumentRecord):
    __tablename__ = "runs"
    __table_args__ = {"schema": "scd_app"}


class ApprovalRecord(DocumentRecord):
    __tablename__ = "approvals"
    __table_args__ = {"schema": "scd_app"}


class ConversationRecord(DocumentRecord):
    __tablename__ = "conversations"
    __table_args__ = {"schema": "scd_app"}


class VerdictReference(DocumentRecord):
    __tablename__ = "verdict_references"
    __table_args__ = {"schema": "scd_app"}


class Conflict(Exception):
    pass


class AccountsRepository:
    def __init__(self, engine: Engine):
        self.engine = engine

    def ready(self) -> bool:
        with self.engine.connect() as connection:
            for table in (UserRecord, SessionRecord, AuthWindow, AccountProfile, IdeaRecord, IdeaVersion,
                          RunRecord, ApprovalRecord, ConversationRecord, VerdictReference):
                connection.execute(select(table).limit(0))
        return True

    def auth_attempt(self, key: str, limit: int = 10) -> bool:
        now = time.time()
        with Session(self.engine) as session, session.begin():
            session.execute(delete(AuthWindow).where(AuthWindow.expires_at <= now))
            row = session.scalar(select(AuthWindow).where(AuthWindow.key == key).with_for_update())
            if row is None:
                session.add(AuthWindow(key=key, attempts=1, expires_at=now+300))
                session.flush()
                return True
            if row.expires_at <= now:
                row.attempts, row.expires_at = 0, now+300
            if row.attempts >= limit:
                return False
            row.attempts += 1
            return True

    def user_by_name(self, name: str) -> UserRecord | None:
        with Session(self.engine) as session:
            return session.scalar(select(UserRecord).where(UserRecord.username == name))

    def register(self, username: str, password: str) -> str:
        user_id = uuid4().hex
        with Session(self.engine) as session, session.begin():
            session.add(UserRecord(id=user_id, username=username, password_hash=password))
        return user_id

    def new_session(self, user_id: str, hashed: str, csrf: str, expires: float):
        with Session(self.engine) as session, session.begin():
            session.execute(delete(SessionRecord).where(SessionRecord.expires_at <= time.time()))
            # Limit active sessions to one per account; login revokes previous sessions.
            session.execute(delete(SessionRecord).where(SessionRecord.user_id == user_id))
            session.add(SessionRecord(token_hash=hashed, user_id=user_id, csrf=csrf,
                                      expires_at=expires))

    def session(self, hashed: str) -> SessionRecord | None:
        with Session(self.engine) as session:
            return session.scalar(select(SessionRecord).where(SessionRecord.token_hash == hashed,
                                                            SessionRecord.expires_at > time.time()))

    def logout(self, hashed: str):
        with Session(self.engine) as session, session.begin():
            session.execute(delete(SessionRecord).where(SessionRecord.token_hash == hashed))

    def get(self, table, owner: str, key: str) -> dict | None:
        with Session(self.engine) as session:
            row = session.scalar(select(table).where(table.id == key, table.owner_id == owner))
            return {**row.payload, "id": row.id, "version": row.version} if row else None

    def list(self, table: type[DocumentRecord], owner: str) -> list[dict]:
        with Session(self.engine) as session:
            rows: ScalarResult[DocumentRecord] = session.scalars(select(table).where(table.owner_id == owner)
                                   .order_by(table.id).limit(200))
            return [{**row.payload, "id": row.id, "version": row.version} for row in rows]

    def write(self, table, owner: str, key: str, expected: int, payload: dict) -> dict:
        with Session(self.engine) as session, session.begin():
            self._write(session, table, owner, key, expected, payload)
        return {**payload, "id": key, "version": expected + 1}

    @staticmethod
    def _write(session, table, owner: str, key: str, expected: int, payload: dict):
        if expected == 0:
            session.add(table(id=key, owner_id=owner, version=1, payload=payload))
            session.flush()
        else:
            result = session.execute(update(table).where(table.id == key, table.owner_id == owner,
                                                        table.version == expected)
                                     .values(version=expected + 1, payload=payload))
            if result.rowcount != 1:
                raise Conflict()

    def save_idea(self, owner: str, key: str, expected: int, payload: dict) -> dict:
        with Session(self.engine) as session, session.begin():
            self._write(session, IdeaRecord, owner, key, expected, payload)
            self._write(session, IdeaVersion, owner, f"{key}:{expected+1}", 0,
                        {**payload, "idea_id": key, "idea_version": expected+1})
        return {**payload, "id": key, "version": expected+1}

    def draft_run(self, owner: str, idea: dict, mode: str, profile_version: int) -> dict:
        key = uuid4().hex
        payload = {"idea_id": idea["id"], "idea_version": idea["version"],
                   "profile_version": profile_version, "mode": mode, "state": "CLARIFYING",
                   "execution_available": False, "message": "Saved draft. Agent execution is pending."}
        with Session(self.engine) as session, session.begin():
            self._write(session, RunRecord, owner, key, 0, payload)
            self._write(session, ConversationRecord, owner, key, 0, {"messages": []})
        return {**payload, "id": key, "version": 1}
