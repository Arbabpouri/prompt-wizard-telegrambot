from sqlalchemy import BigInteger
from sqlalchemy.orm import Mapped, mapped_column
from app.infrastructure.db.sql import BaseModelSql
from app.core.settings import settings


class SettingSqlModel(BaseModelSql):
    __tablename__ = "settings"
    
    referral_bonus: Mapped[int] = mapped_column(BigInteger, nullable=False, default=settings.default_referral_bonus)
    start_bonus: Mapped[int] = mapped_column(BigInteger, nullable=False, default=settings.default_start_bonus)
