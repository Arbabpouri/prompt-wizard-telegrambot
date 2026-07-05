import asyncio
from arq import ArqRedis, create_pool
from arq.connections import RedisSettings
from app.core.settings import settings
from app.infrastructure.logging.logger import get_logger

logger = get_logger(__name__)

REDIS_SETTINGS = RedisSettings.from_dsn(str(settings.redis_worker_dsn))
logger.info(f"Worker Redis DSN: {str(settings.redis_worker_dsn)}")

class QueueFactory:
    _pool: ArqRedis | None = None
    _loop: asyncio.AbstractEventLoop | None = None

    async def get(self) -> ArqRedis:
        loop = asyncio.get_running_loop()
        if self._pool is None or self._loop != loop:
            self._pool = await create_pool(REDIS_SETTINGS)
            self._loop = loop
        return self._pool


_queue_factory = QueueFactory()


async def get_queue() -> ArqRedis:
    """Shared queue object (per event loop)"""
    return await _queue_factory.get()
