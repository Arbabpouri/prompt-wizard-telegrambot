import asyncio
from telethon import TelegramClient
from app.core.settings import settings
from app.infrastructure.telegram.bot_client import bot
from app.bot.handlers.register_handlers import register_all_handlers
from app.services.user_service import user_service
from app.services.settings_service import settings_service
from app.services.channel_membership_service import channel_membership_service
from app.infrastructure.logging.logger import get_logger


logger = get_logger(__name__)


async def default_db_data() -> None:
    logger.info("🚀 Starting default DB initialization")

    # Admin users initialization
    
    if not settings.admins:
        logger.warning("⚠️ No admins configured in settings.")
    else:
        for telegram_user_id in settings.admins:
            try:
                user = await user_service.get_user(
                    telegram_user_id=telegram_user_id
                )

                if not user:
                    await user_service.add_user(
                        telegram_user_id=telegram_user_id,
                        is_admin=True,
                    )
                    logger.info(f"✅ Admin user created | telegram_user_id={telegram_user_id}")
                else:
                    if not user.is_admin:
                        await user_service.update_user(
                            telegram_user_id=telegram_user_id,
                            is_admin=True,
                        )
                        logger.info(f"🔄 User promoted to admin | telegram_user_id={telegram_user_id}")
                    else:
                        logger.debug(f"✔ Admin already exists | telegram_user_id={telegram_user_id}")

            except Exception as e:
                logger.exception(f"❌ Failed processing admin | telegram_user_id={telegram_user_id} | error={e}")

    
    # Default bonus settings
    
    if (
        (settings.default_referral_bonus is not None) or
        (settings.default_start_bonus is not None)
    ):
        try:
            db_settings = await settings_service.get_first()

            if not db_settings:
                await settings_service.add_settings(
                    referral_bonus=settings.default_referral_bonus or 0,
                    start_bonus=settings.default_start_bonus or 0,
                )
                logger.info("✅ Default bonus settings created")

        except Exception as e:
            logger.exception(f"❌ Failed processing default settings | error={e}")

    logger.info("✅ Default DB initialization completed")


def main() -> None:
    
    
    loop = asyncio.get_event_loop()
    loop.run_until_complete(default_db_data())
    loop.run_until_complete(channel_membership_service.clear_all())
    
    register_all_handlers()
    
    client: TelegramClient = bot.start(bot_token=settings.bot_token.get_secret_value())
    client.run_until_disconnected()
    
    
if __name__ == "__main__":
    main()
