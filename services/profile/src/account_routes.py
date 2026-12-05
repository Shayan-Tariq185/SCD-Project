import os

from fastapi import APIRouter, Depends, HTTPException, Request, Response

from contracts.accounts import (
    ApprovalDecision,
    ConversationEdit,
    Credentials,
    IdeaEdit,
    ProfileEdit,
    RunDraft,
)

from .accounts import SESSION_SECONDS, AccountsService
from .accounts_repository import (
    AccountsRepository,
    ApprovalRecord,
    ConversationRecord,
    IdeaRecord,
    IdeaVersion,
    RunRecord,
    VerdictReference,
)
from .repository import database_engine
from .security import digest

router = APIRouter()
COOKIE = "scd_session"


def accounts() -> AccountsService:
    return AccountsService(AccountsRepository(database_engine()))


def browser_write(request: Request):
    # A custom header + strict JSON prevents cross-site HTML form submissions.
    if request.headers.get("x-scd-client") != "web" or not request.headers.get(
        "content-type", "").startswith("application/json"):
        raise HTTPException(403, "Use the application JSON client")
    origin = request.headers.get("origin")
    allowed = os.getenv("PUBLIC_ORIGINS", "http://localhost:8080,http://127.0.0.1:8080,http://127.0.0.1")
    if origin and origin not in allowed.split(","):
        raise HTTPException(403, "Request origin is not allowed")
    if request.headers.get("sec-fetch-site") == "cross-site":
        raise HTTPException(403, "Cross-site request denied")


def identity(request: Request, layer: AccountsService = Depends(accounts)):
    mutate = request.method not in ("GET", "HEAD")
    if mutate:
        browser_write(request)
    return layer.authenticate(request.cookies.get(COOKIE), request.headers.get("x-csrf-token"), mutate)


@router.post("/auth/register", status_code=201, dependencies=[Depends(browser_write)])
def register(payload: Credentials, layer: AccountsService = Depends(accounts)):
    return {"user_id": layer.register(payload)}


@router.post("/auth/login", dependencies=[Depends(browser_write)])
def login(payload: Credentials, response: Response, layer: AccountsService = Depends(accounts)):
    raw, result = layer.login(payload)
    response.set_cookie(COOKIE, raw, max_age=SESSION_SECONDS, httponly=True, samesite="strict",
                        secure=os.getenv("COOKIE_SECURE", "true").lower() == "true", path="/api")
    response.headers["Cache-Control"] = "no-store"
    return result


@router.get("/auth/session")
def session(response: Response, account=Depends(identity)):
    response.headers["Cache-Control"] = "no-store"
    return {"user_id": account.user_id, "csrf_token": account.csrf, "expires_at": account.expires_at}


@router.post("/auth/logout")
def logout(request: Request, response: Response, account=Depends(identity),
           layer: AccountsService = Depends(accounts)):
    layer.repository.logout(digest(request.cookies[COOKIE]))
    response.delete_cookie(COOKIE, path="/api", httponly=True, samesite="strict",
                           secure=os.getenv("COOKIE_SECURE", "true").lower() == "true")
    return {"logged_out": True}


@router.get("/me/profile")
def profile(account=Depends(identity), layer: AccountsService = Depends(accounts)):
    return {"profile": layer.profile(account.user_id)}


@router.put("/me/profile")
def save_profile(payload: ProfileEdit, account=Depends(identity),
                 layer: AccountsService = Depends(accounts)):
    return {"profile": layer.save_profile(account.user_id, payload)}


@router.get("/ideas")
def ideas(account=Depends(identity), layer: AccountsService = Depends(accounts)):
    return {"items": layer.repository.list(IdeaRecord, account.user_id)}


@router.post("/ideas", status_code=201)
def create_idea(payload: IdeaEdit, account=Depends(identity), layer: AccountsService = Depends(accounts)):
    return layer.save_idea(account.user_id, payload)


@router.get("/ideas/{key}")
def get_idea(key: str, account=Depends(identity), layer: AccountsService = Depends(accounts)):
    return layer.owned(IdeaRecord, account.user_id, key)


@router.put("/ideas/{key}")
def update_idea(key: str, payload: IdeaEdit, account=Depends(identity),
                layer: AccountsService = Depends(accounts)):
    return layer.save_idea(account.user_id, payload, key)


@router.get("/ideas/{key}/versions")
def idea_versions(key: str, account=Depends(identity), layer: AccountsService = Depends(accounts)):
    layer.owned(IdeaRecord, account.user_id, key)
    return {"items": [r for r in layer.repository.list(IdeaVersion, account.user_id)
                      if r["idea_id"] == key]}


@router.post("/runs", status_code=201)
def draft_run(payload: RunDraft, account=Depends(identity), layer: AccountsService = Depends(accounts)):
    idea = layer.owned(IdeaRecord, account.user_id, payload.idea_id)
    saved_profile = layer.profile(account.user_id)
    if not saved_profile:
        raise HTTPException(409, "Save your profile first")
    return layer.repository.draft_run(account.user_id, idea, payload.mode, saved_profile["version"])


@router.get("/runs")
def runs(account=Depends(identity), layer: AccountsService = Depends(accounts)):
    return {"items": layer.repository.list(RunRecord, account.user_id)}


@router.get("/runs/{key}")
def run(key: str, account=Depends(identity), layer: AccountsService = Depends(accounts)):
    return layer.owned(RunRecord, account.user_id, key)


@router.get("/runs/{key}/conversation")
def conversation(key: str, account=Depends(identity), layer: AccountsService = Depends(accounts)):
    layer.owned(RunRecord, account.user_id, key)
    return layer.owned(ConversationRecord, account.user_id, key)


@router.post("/runs/{key}/conversation")
def clarify(key: str, payload: ConversationEdit, account=Depends(identity),
            layer: AccountsService = Depends(accounts)):
    return layer.clarify(account.user_id, key, payload.expected_version, payload.message)


@router.get("/approvals")
def approvals(account=Depends(identity), layer: AccountsService = Depends(accounts)):
    return {"items": layer.repository.list(ApprovalRecord, account.user_id)}


@router.post("/approvals/{key}/decision")
def decide(key: str, payload: ApprovalDecision, account=Depends(identity),
           layer: AccountsService = Depends(accounts)):
    return layer.decide_approval(account.user_id, key, payload.expected_version, payload.decision)


@router.get("/verdict-references")
def verdicts(account=Depends(identity), layer: AccountsService = Depends(accounts)):
    return {"items": layer.repository.list(VerdictReference, account.user_id)}
