from datetime import datetime, timezone
from sqlalchemy import BigInteger, String, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func
from app.infrastructure.db.sql import BaseModelSql


class ChannelSqlModel(BaseModelSql):

    __tablename__ = "channels_locked"
    telegram_channel_id: Mapped[int] = mapped_column(BigInteger(), unique=True, nullable=False, index=True)
    channel_name: Mapped[str] = mapped_column(String(length=300))
    channel_url: Mapped[str] = mapped_column(String(length=300))
    created_datetime: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        nullable=False, 
        default=lambda: datetime.now(timezone.utc), 
        server_default=func.now()
    )
