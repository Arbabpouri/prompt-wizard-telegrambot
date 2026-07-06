import shortuuid
import os
from typing import List
from sqlalchemy import Text, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from app.infrastructure.db.sql import BaseModelSql
from app.infrastructure.logging.logger import get_logger


logger = get_logger(__name__)


class PromptSqlModel(BaseModelSql):
    __tablename__ = "prompts"
    
    uid: Mapped[str] = mapped_column(String(36), unique=True, nullable=False, default=shortuuid.uuid)
    
    example_image_path: Mapped[str] = mapped_column(String(255), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    
    prompts: Mapped[List["PromptMetadataSqlModel"]] = relationship(
        "PromptMetadataSqlModel", 
        back_populates="prompt",
        cascade="all, delete-orphan",
        lazy='selectin'
    )
    
    @validates("example_image_path")
    def validate_example_image_path(self, key: str, value: str):
        if not os.path.isfile(value):
            raise ValueError(f"File does not exist: {value}")
        return value


class PromptMetadataSqlModel(BaseModelSql):
    __tablename__ = "prompt_metadata"
    
    uid: Mapped[str] = mapped_column(String(36), unique=True, nullable=False, default=shortuuid.uuid)
    
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    prompt_text: Mapped[str] = mapped_column(Text, nullable=False)
    
    prompt_id: Mapped[int] = mapped_column(ForeignKey("prompts.id", ondelete="CASCADE"), nullable=False)
    prompt: Mapped["PromptSqlModel"] = relationship("PromptSqlModel", back_populates="prompts")
