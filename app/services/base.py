import abc
from typing import Type
from app.repositories.db.base import SqlRepoBase, MongoRepoBase


class DbServiceBase(abc.ABC):
    
    @abc.abstractmethod
    def __init__(self, db_repo: Type[SqlRepoBase | MongoRepoBase]):
        self._db_repo = db_repo
