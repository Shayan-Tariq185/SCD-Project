import os
from functools import lru_cache

from sqlalchemy import JSON, Integer, String, create_engine, select
from sqlalchemy.engine import URL, Engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from contracts.models import Profile


class Base(DeclarativeBase):
    pass


class ProfileRecord(Base):
    __tablename__ = "phase1_profiles"
    __table_args__ = {"schema": "scd_app"}
    user_id: Mapped[str] = mapped_column(String(200), primary_key=True)
    version: Mapped[int] = mapped_column(Integer)
    payload: Mapped[dict] = mapped_column(JSON)


@lru_cache
def database_engine() -> Engine:
    password = os.getenv("APP_DB_PASSWORD")
    if not password:
        raise RuntimeError("Application database not configured")
    url = URL.create("postgresql+psycopg", username=os.getenv("APP_DB_USER", "scd_app"),
                     password=password, host=os.getenv("APP_DB_HOST", "postgres"),
                     port=int(os.getenv("APP_DB_PORT", "5432")),
                     database=os.getenv("APP_DB_NAME", "scd"))
    return create_engine(url, connect_args={"connect_timeout": 2}, pool_pre_ping=True,
                         pool_size=2, max_overflow=0)


class ProfileRepository:
    def __init__(self, engine: Engine):
        self.engine = engine

    def ready(self) -> bool:
        with self.engine.connect() as connection:
            connection.execute(select(ProfileRecord.user_id).limit(0))
        return True

    def save(self, profile: Profile) -> Profile:
        # Phase1 development record only; auth/version concurrency is Phase2.
        with Session(self.engine) as session, session.begin():
            session.merge(ProfileRecord(user_id=profile.user_id, version=profile.version,
                                        payload=profile.model_dump(mode="json")))
        return profile

    def get(self, user_id: str) -> Profile | None:
        with Session(self.engine) as session:
            record = session.get(ProfileRecord, user_id)
            return Profile.model_validate(record.payload) if record else None
