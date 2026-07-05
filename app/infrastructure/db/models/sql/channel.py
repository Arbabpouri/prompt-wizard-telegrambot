from typing import List
from datetime import datetime, timezone
from sqlalchemy import BigInteger, String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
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
    members_in_channel: Mapped[List["ChannelMemberShipSqlModel"]] = relationship(back_populates="telegram_channel")


class ChannelMemberShipSqlModel(BaseModelSql):
    __tablename__ = "channel_memberships"

    telegram_user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.telegram_user_id"),
        nullable=False
    )
    telegram_user: Mapped["UserSqlModel"] = relationship(back_populates="channels_joind")

    telegram_channel_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("channels_locked.telegram_channel_id"),
        nullable=False
    )
    telegram_channel: Mapped["ChannelSqlModel"] = relationship(back_populates="members_in_channel")
    
    __table_args__ = (
        UniqueConstraint(
            "telegram_user_id",
            "telegram_channel_id",
            name="uq_telegram_channel_user_id"
        ),
    )



from app.infrastructure.db.models.sql.user import UserSqlModel
