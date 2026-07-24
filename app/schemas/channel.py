from typing import Optional
from datetime import datetime
from app.schemas.base import DomainBase


class ChannelModelDomain(DomainBase):
    telegram_channel_id: int
    channel_name: str
    channel_url: str
    created_time: Optional[datetime] = None
