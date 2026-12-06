"""Per-attempt budget receipts. Unknown outcomes must stop, not trigger blind retries."""

from uuid import uuid4

from contracts.models import Usage
from contracts.workflows import ReservationCredential, usage
from scd_shared.partner_protocol import receipt


class SpendingError(RuntimeError):
    """Authorization/receipt failed, or a dispatched call has an unknown outcome."""


def credential_body(credential: ReservationCredential) -> dict:
    return {**credential.model_dump(mode="json"), "token": credential.token.get_secret_value()}


def add_usage(left: Usage, right: Usage) -> Usage:
    return Usage.model_validate({
        key: left.model_dump()[key] + right.model_dump()[key]
        for key in left.model_dump()
    })


class SpendingSession:
    def __init__(self, credential: ReservationCredential):
        self.credential = credential
        self.actual = usage()

    async def authorize(self, allowance: Usage) -> str:
        call_id = uuid4().hex
        try:
            result = await receipt("authorize-call", {
                **credential_body(self.credential), "call_id": call_id,
                "allowance": allowance.model_dump(mode="json"),
            })
            if result.get("authorized") is not True:
                raise SpendingError("Model attempt was not authorized")
        except SpendingError:
            raise
        except Exception as exc:
            raise SpendingError("Budget authorization unavailable; no model call permitted") from exc
        return call_id

    async def settle(self, call_id: str, actual: Usage) -> None:
        try:
            result = await receipt("settle-call", {
                **credential_body(self.credential), "call_id": call_id,
                "actual": actual.model_dump(mode="json"),
            })
            if result.get("state") != "SETTLED":
                raise SpendingError("Model usage receipt was not acknowledged")
        except SpendingError:
            raise
        except Exception as exc:
            raise SpendingError("Model usage is unresolved; allowance remains held") from exc
        self.actual = add_usage(self.actual, actual)
