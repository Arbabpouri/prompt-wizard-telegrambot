from typing import Optional
from app.schemas.base import DomainBase


class SettingsModelDomain(DomainBase):
    referral_bonus: Optional[int] = None
    start_bonus: Optional[int] = None
