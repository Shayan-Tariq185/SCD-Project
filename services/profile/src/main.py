import asyncio
import os

import redis
from fastapi import Depends, HTTPException

from contracts.models import Profile
from scd_shared.runtime import make_app

from .repository import ProfileRepository, database_engine
from .service import ProfileService


def service() -> ProfileService:
    try:
        return ProfileService(ProfileRepository(database_engine()))
    except Exception:
        raise HTTPException(503, "Profile storage is not configured") from None


def scaffold_only():
    if os.getenv("SCAFFOLD_MODE", "false").lower() != "true":
        raise HTTPException(404, "Development route disabled")


async def ready():
    def check_database():
        try:
            return ProfileRepository(database_engine()).ready()
        except Exception:
            return False

    def check_cache():
        try:
            with redis.Redis(host=os.getenv("REDIS_HOST", "redis"), socket_timeout=2,
                             socket_connect_timeout=2) as cache:
                return bool(cache.ping())
        except Exception:
            return False
    db, cache = await asyncio.gather(asyncio.to_thread(check_database),
                                    asyncio.to_thread(check_cache))
    return {"app_schema": db, "redis": cache}


app = make_app("profile", ready)


@app.post("/dev/profiles", response_model=Profile, dependencies=[Depends(scaffold_only)])
def save_profile(profile: Profile, layer: ProfileService = Depends(service)):
    try:
        return layer.save(profile)
    except Exception:
        raise HTTPException(503, "Profile storage unavailable") from None


@app.get("/dev/profiles/{user_id}", response_model=Profile, dependencies=[Depends(scaffold_only)])
def get_profile(user_id: str, layer: ProfileService = Depends(service)):
    try:
        result = layer.get(user_id)
    except Exception:
        raise HTTPException(503, "Profile storage unavailable") from None
    if result is None:
        raise HTTPException(404, "Profile not found")
    return result
