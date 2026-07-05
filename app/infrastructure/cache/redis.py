import asyncio
from redis.asyncio import Redis
from app.core.settings import settings


redis_client = Redis().from_url(str(settings.redis_dsn))
loop = asyncio.get_event_loop()
if not loop.run_until_complete(redis_client.ping()):
    raise ConnectionError(
        "Failed to connect to Redis, check your REDIS_DSN in .env file, and make sure Redis server is running."
        f"Current REDIS_DSN: {str(settings.redis_dsn)}"
    )
