from contracts.models import Profile

from .repository import ProfileRepository


class ProfileService:
    def __init__(self, repository: ProfileRepository):
        self.repository = repository

    def save(self, profile: Profile) -> Profile:
        return self.repository.save(profile)

    def get(self, user_id: str) -> Profile | None:
        return self.repository.get(user_id)
