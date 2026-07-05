from typing import Optional
from telethon import TelegramClient
from app.core.settings import settings


def get_client(
    session: str, 
    api_id: Optional[int] = settings.api_id, 
    api_hash: Optional[str] = settings.api_hash.get_secret_value(), 
    parse_mode: Optional[str] = "html",
) -> TelegramClient:
    
    client = TelegramClient(
        session=settings.session_path / session,
        api_id=api_id,
        api_hash=api_hash,
    )
    client.parse_mode = parse_mode
    return client


bot = get_client(
    session=settings.bot_session_name
)   
