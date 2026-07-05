from typing import Optional
from telethon import TelegramClient
from telethon.types import PeerUser
from app.infrastructure.logging.logger import get_logger


logger = get_logger(__name__)


async def send_message_to_user(ctx, user_id: int, message) -> bool:
    try:
        bot_client: TelegramClient = ctx.get('bot', None)
        if not bot_client:
            return False
        await bot_client.send_message(
            entity=PeerUser(user_id),
            message=message
        )
    except Exception as e:
        logger.error(f"Failed to send message to user {user_id}.", exc_info=e)
        return False
    return True


async def forward_message_to_user(ctx, user_id: int, from_chat: int, message_id: int, drop_author: Optional[bool] = False) -> bool:
    try:
        bot_client: TelegramClient = ctx.get('bot', None)
        if not bot_client:
            return False
        await bot_client.forward_messages(
            entity=PeerUser(user_id),
            messages=message_id,
            from_peer=int(from_chat),
            drop_author=drop_author
        )
    except Exception as e:
        logger.error(f"Failed to send message to user {user_id}.", exc_info=e)
        return False
    return True
