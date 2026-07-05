from pydantic import BaseModel, ConfigDict


class DomainBase(BaseModel):
    """
    Base class for all domain models.
    Automatically supports:
    - Conversion from ORM objects
    - model_validate() / model_dump()
    - Type-safe and future-proof (Pydantic v2)
    """
    id: int | str | None = None
    model_config = ConfigDict(from_attributes=True)
