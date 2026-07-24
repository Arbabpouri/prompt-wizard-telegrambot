import os
from telethon import events
from telethon.custom import Message
from app.infrastructure.telegram.bot_client import bot
from app.core.i18n import async_translate, _
from app.bot.keyboards.admin_panel import PromptManagmentKeyboard
from app.bot.keyboards.commands import Commands
from app.core.states import States
from app.infrastructure.logging.logger import get_logger
from app.services.user_service import user_service
from app.services.prompt_service import prompt_metadata_service, prompt_service
from app.constants.text_common import Messages

logger = get_logger(__file__)


async def get_prompt(event: Message) -> None:
    """
    📥 Get and display a specific prompt from the banner buttons
    """
    async with async_translate(user_id=event.sender_id):
        try:
            
            message: str = event.message.message
            
            if not message.startswith(f"{Commands.CMD_START} prompt_"):
                return
            
            prompt_metadata_id = message.replace(f'{Commands.CMD_START} prompt_', '')
            
            prompt_metadata = await prompt_metadata_service.get_prompt_with_uid(prompt_uid=prompt_metadata_id)
            
            if not prompt_metadata:
                await event.reply(
                    _("❌ <b>Prompt not found!</b>\nThe requested prompt may have been deleted.")
                )
                return
            
            prompt = await prompt_service.get_prompt(prompt_id=prompt_metadata.prompt_id)
            
            bot_info = await bot.get_me()
            
            message = _(
                '<tg-emoji emoji-id="5251681865458293966">📱</tg-emoji> <b>%(title)s</b>\n\n'
                'Copy the text below and send it along with your photo to ChatGPT or Gemini:\n'
                '<tg-emoji emoji-id="5251681865458293966">📱</tg-emoji> <b>Prompt for :</b> %(name)s\n'
                '<pre>%(prompt_text)s</pre>\n\n'
                '<tg-emoji emoji-id="5258236805890710909">⬅️</tg-emoji> How to use the prompt\n'
                '<tg-emoji emoji-id="5363926570836699898">✅</tg-emoji> @%(bot_username)s'
            ) % {
                'title': prompt.title,
                'name': prompt_metadata.name,
                'prompt_text': prompt_metadata.prompt_text,
                'bot_username': bot_info.username
            }
            
            await event.reply(message, parse_mode='html')
            
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error(f"Error in prompt management handlers", exc_info=e)            
            await event.reply(
                _(Messages.ERROR_IN_PROCESSING),
                buttons=PromptManagmentKeyboard.buttons(),
                parse_mode='html'
            )
