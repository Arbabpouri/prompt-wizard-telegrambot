from app.schemas.base import DomainBase


class UserMembershipCacheDomain(DomainBase):
    is_joined: bool
