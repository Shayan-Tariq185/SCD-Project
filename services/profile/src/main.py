import asyncio
import os

import redis
from fastapi import Depends, HTTPException
from sqlalchemy.exc import OperationalError

from contracts.models import Profile
from scd_shared.runtime import error_response, make_app

from .account_routes import router
from .accounts_repository import AccountsRepository
from .repository import ProfileRepository, database_engine
from .security import HashBusy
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
            return (ProfileRepository(database_engine()).ready()
                    and AccountsRepository(database_engine()).ready())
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
app.include_router(router)


@app.exception_handler(OperationalError)
async def unavailable(request, _error):
    return error_response(request, "DEPENDENCY_UNAVAILABLE", "Account storage unavailable", 503)


@app.exception_handler(HashBusy)
async def auth_busy(request, _error):
    return error_response(request, "DEPENDENCY_UNAVAILABLE", "Authentication busy; please try again", 503)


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
