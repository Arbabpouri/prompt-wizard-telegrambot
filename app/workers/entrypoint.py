import os
from arq import cron, run_worker
from telethon import TelegramClient
from app.infrastructure.logging.logger import get_logger
from app.infrastructure.telegram.bot_client import get_client
from app.core.settings import settings
from app.workers.queue import REDIS_SETTINGS
from app.workers.tasks.send_message_to_user import send_message_to_user, forward_message_to_user
from app.workers.tasks.membership_check import membership_checker


logger = get_logger(__name__)


SESSION_NAME = os.getenv('WORKER_SESSION_NAME', 'worker')


async def startup(ctx) -> None:
    logger.info("Worker is starting up...")

    bot = get_client(session=SESSION_NAME)

    await bot.connect()

    if not await bot.is_user_authorized():
        logger.info("Bot not authorized, signing in with bot token...")
        await bot.sign_in(bot_token=settings.bot_token.get_secret_value())

    logger.info("Telegram client connected successfully.")

    ctx["bot"] = bot


async def shutdown(ctx) -> None:
    logger.info("Worker is shutting down...")

    bot: TelegramClient = ctx.get("bot")
    if bot and bot.is_connected():
        await bot.disconnect()

    logger.info("Worker shutdown completed.")


class WorkerSettings:
    redis_settings = REDIS_SETTINGS
    functions = [
        send_message_to_user,
        forward_message_to_user,
    ]
    cron_jobs = [
        cron(membership_checker, hour=None, minute=0, second=0),
    ]
    retry_jobs = True
    job_timeout = 500
    on_startup = startup
    on_shutdown = shutdown


def main() -> None:
    run_worker(settings_cls=WorkerSettings)


if __name__ == "__main__":
    main()
