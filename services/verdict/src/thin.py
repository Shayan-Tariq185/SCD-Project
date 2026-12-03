from contracts.models import ThinRequest, ThinResult


def transport_fixture(payload: ThinRequest, request_id: str) -> ThinResult:
    profile = payload.profile
    return ThinResult(profile_id=profile.user_id,
                      available_hours=profile.hours_per_week*profile.weeks_available*profile.team_size,
                      reason="Phase 1 transport fixture: evidence and scoring are not connected.",
                      request_id=request_id)
