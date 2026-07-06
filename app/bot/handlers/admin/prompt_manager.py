from telethon import events
from telethon.custom import Message
from app.infrastructure.telegram.bot_client import bot
from app.core.i18n import async_translate, _
from app.bot.keyboards.admin_panel import PromptManagmentKeyboard, BackToPromptManagmentKeyboard, BackToPromptManagmentOrSubmit
from app.core.states import States
from app.infrastructure.logging.logger import get_logger
from app.services.user_service import user_service
from app.services.prompt_service import prompt_service, prompt_metadata_service
from app.constants.text_common import Messages
from app.core.settings import settings


logger = get_logger(__file__)


async def add_new_prompt(event: Message) -> None:
    async with async_translate(user_id=event.sender_id):
        try:
            
            message = None
            buttons = BackToPromptManagmentKeyboard.buttons()
            
            set_step = await user_service.set_user_cache(telegram_user_id=event.sender_id, state=States.ADD_NEW_PROMPT_GET_IMAGE.value)
            if not set_step:
                message = _("Failed to set the state for adding a new prompt. Please try again.")
                return
            
            message = _("Please send the image example for new prompt.")
            
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error(f"Error in get_settings_management handler.", exc_info=e)
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = PromptManagmentKeyboard.buttons()
        finally:
            
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons,
                )
                
                raise events.StopPropagation


async def add_new_prompt_get_image(event: Message) -> None:
    async with async_translate(user_id=event.sender_id):
        try:
            
            message = None
            buttons = BackToPromptManagmentKeyboard.buttons()
            
            if not (hasattr(event, 'media') and event.media):
                message = _("Please send the image example for new prompt.")
                return
            
            prompt_cache = await prompt_service.add_new_prompt_cache(admin_id=event.sender_id, image_example_message_id=event.id)
            set_step = await user_service.set_user_cache(telegram_user_id=event.sender_id, state=States.ADD_NEW_PROMPT_GET_TITLE.value)
            if not set_step or not prompt_cache:
                message = _("Failed to set the state for adding a new prompt. Please try again.")
                return
            
            message = _("Please send prompt title.")
            
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error(f"Error in get_settings_management handler.", exc_info=e)
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = PromptManagmentKeyboard.buttons()
        finally:
            
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons,
                )
                
                raise events.StopPropagation


async def add_new_prompt_get_title(event: Message) -> None:
    async with async_translate(user_id=event.sender_id):
        try:
            
            message = None
            buttons = BackToPromptManagmentKeyboard.buttons()
            
            if not (hasattr(event.message, 'message') and event.message.message):
                message = _("Please send the prompt title.")
                return

            prompt_cache = await prompt_service.get_prompt_cache(admin_id=event.sender_id)
            if not prompt_cache:
                user_service.delete_user_cache(telegram_user_id=event.sender_id)
                buttons = PromptManagmentKeyboard.buttons()
                message = _("Failed to set the state for adding a new prompt. Please try again.")
                return
            
            prompt_cache = await prompt_service.add_new_prompt_cache(
                admin_id=prompt_cache.admin_id,
                image_example_message_id=prompt_cache.image_id,
                prompt_title=event.id
            )
                            
            set_step = await user_service.set_user_cache(telegram_user_id=event.sender_id, state=States.ADD_NEW_PROMPT_GET_PROMPT_NAME.value)
            if not set_step or not prompt_cache:
                message = _("Failed to set the state for adding a new prompt. Please try again.")
                return
            
            message = _("Please send prompt button name.")
            
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error('error in add prompt', exc_info=e)
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = PromptManagmentKeyboard.buttons()
        finally:
            
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons,
                )
                
                raise events.StopPropagation


async def add_new_prompt_get_name(event: Message) -> None:
    async with async_translate(user_id=event.sender_id):
        try:

            message = None
            buttons = BackToPromptManagmentKeyboard.buttons()
            
            if not (hasattr(event.message, 'message') and event.message.message):
                message = _("Please send the prompt name.")
                return
            
            if event.message.message == _(BackToPromptManagmentOrSubmit.Texts.SUBMIT):
                
                prompt_cache = await prompt_service.get_prompt_cache(admin_id=event.sender_id)
                
                if not prompt_cache or not prompt_cache.prompts:
                    message = _('Please add prompt, prompt not exist')
                    return
                
                title = await bot.get_messages(prompt_cache.admin_id, ids=prompt_cache.title_id)
                example_image = await bot.get_messages(prompt_cache.admin_id, ids=prompt_cache.image_id)
                download_image = await bot.download_media(example_image, file=settings.images_path)
                
                add_prompt = await prompt_service.add_prompt(title=title.message, example_image_path=download_image)
                if not add_prompt:
                    user_service.delete_user_cache(telegram_user_id=event.sender_id)
                    buttons = PromptManagmentKeyboard.buttons()
                    message = _("Failed to set the state for adding a new prompt. Please try again.")
                    return
                
                for prompt_metadata in prompt_cache.prompts:
                    
                    name = await bot.get_messages(prompt_cache.admin_id, ids=prompt_metadata.name_id)
                    text = await bot.get_messages(prompt_cache.admin_id, ids=prompt_metadata.prompt_text_id)

                    add_prompt_metadata = await prompt_metadata_service.add_prompt_metadata(
                        name=name.message, 
                        prompt_text=text.message, 
                        prompt_id=add_prompt.id
                    )
                    
                    if not add_prompt_metadata:
                        prompt_service.delete_prompt(id=add_prompt.id)
                        message = _(Messages.ERROR_IN_PROCESSING)
                        buttons = PromptManagmentKeyboard.buttons()
                        return
                
                await user_service.delete_user_cache(telegram_user_id=event.sender_id)
                message = _("Prompt added, id: %(prompt_id)s") % {'prompt_id': add_prompt.uid}
                buttons = PromptManagmentKeyboard.buttons()
                return
            
            prompt_cache = await prompt_service.add_new_prompt_metadata_cache(admin_id=event.sender_id, name_id=event.id)
            if not prompt_cache:
                user_service.delete_user_cache(telegram_user_id=event.sender_id)
                buttons = PromptManagmentKeyboard.buttons()
                message = _("Failed to set the state for adding a new prompt. Please try again.")
                return

            set_step = await user_service.set_user_cache(telegram_user_id=event.sender_id, state=States.ADD_NEW_PROMPT_GET_PROMPT_TEXT.value)
            if not set_step:
                message = _("Failed to set the state for adding a new prompt. Please try again.")
                return
            
            message = _("Please send prompt text.")
            
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error(f"error in add prompt", exc_info=e)
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = PromptManagmentKeyboard.buttons()
        finally:
            
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons,
                )
                
                raise events.StopPropagation


async def add_new_prompt_get_text(event: Message) -> None:
    async with async_translate(user_id=event.sender_id):
        try:
            
            message = None
            buttons = BackToPromptManagmentKeyboard.buttons()
            
            if not (hasattr(event.message, 'message') and event.message.message):
                message = _("Please send the prompt text.")
                return
            
            prompt_cache = await prompt_service.add_new_prompt_metadata_cache(admin_id=event.sender_id, text_id=event.id)
            if not prompt_cache:
                user_service.delete_user_cache(telegram_user_id=event.sender_id)
                buttons = PromptManagmentKeyboard.buttons()
                message = _("Failed to set the state for adding a new prompt. Please try again.")
                return
                            
            set_step = await user_service.set_user_cache(telegram_user_id=event.sender_id, state=States.ADD_NEW_PROMPT_GET_PROMPT_NAME.value)
            
            if not set_step:
                message = _("Failed to set the state for adding a new prompt. Please try again.")
                return
            
            message = _("if ended select %(submit)s else send next prompt name") % {"submit": _(BackToPromptManagmentOrSubmit.Texts.SUBMIT)}
            buttons = BackToPromptManagmentOrSubmit.buttons()
            
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error(f"Error in get_settings_management handler.", exc_info=e)
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = PromptManagmentKeyboard.buttons()
        finally:
            
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons,
                )
                
                raise events.StopPropagation
