import os
from typing import Optional
from telethon import events, types
from telethon.custom import Message
from app.infrastructure.telegram.bot_client import bot
from app.core.i18n import async_translate, _
from app.bot.keyboards.admin_panel import (
    PromptManagmentKeyboard,
    BackToPromptManagmentKeyboard,
    BackToPromptManagmentOrSubmitKeyboard,
    RemovePromptKeyboard
)
from app.bot.keyboards.get_prompt import PromptBannerKeyboard
from app.core.states import States
from app.infrastructure.logging.logger import get_logger
from app.services.user_service import user_service
from app.services.prompt_service import prompt_service, prompt_metadata_service
from app.constants.text_common import Messages
from app.core.settings import settings

logger = get_logger(__file__)


async def add_new_prompt(event: Message) -> None:
    """
    📝 Start the process of adding a new prompt
    """
    async with async_translate(user_id=event.sender_id):
        try:
            message = None
            buttons = BackToPromptManagmentKeyboard.buttons()
            
            set_step = await user_service.set_user_cache(
                telegram_user_id=event.sender_id,
                state=States.ADD_NEW_PROMPT_GET_IMAGE.value
            )
            
            if not set_step:
                message = _("❌ Failed to set the state for adding a new prompt. Please try again.")
                return
            
            message = _("🖼️ Please send the <b>image example</b> for the new prompt.")
            
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error(f"Error in prompt management handlers", exc_info=e)
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = PromptManagmentKeyboard.buttons()
        finally:
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons,
                    parse_mode='html'
                )
                raise events.StopPropagation


async def add_new_prompt_get_image(event: Message) -> None:
    """
    📸 Receive the example image for the new prompt
    """
    async with async_translate(user_id=event.sender_id):
        try:
            message = None
            buttons = BackToPromptManagmentKeyboard.buttons()
            
            if not (hasattr(event, 'media') and event.media):
                message = _("🖼️ Please send the <b>image example</b> for the new prompt.")
                return
            
            prompt_cache = await prompt_service.add_new_prompt_cache(
                admin_id=event.sender_id,
                image_example_message_id=event.id
            )
            
            set_step = await user_service.set_user_cache(
                telegram_user_id=event.sender_id,
                state=States.ADD_NEW_PROMPT_GET_TITLE.value
            )
            
            if not set_step or not prompt_cache:
                message = _("❌ Failed to set the state for adding a new prompt. Please try again.")
                return
            
            message = _("📝 Please send the <b>prompt title</b>.")
            
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error(f"Error in prompt management handlers", exc_info=e)
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = PromptManagmentKeyboard.buttons()
        finally:
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons,
                    parse_mode='html'
                )
                raise events.StopPropagation


async def add_new_prompt_get_title(event: Message) -> None:
    """
    📝 Receive the title for the new prompt
    """
    async with async_translate(user_id=event.sender_id):
        try:
            message = None
            buttons = BackToPromptManagmentKeyboard.buttons()
            
            if not (hasattr(event.message, 'message') and event.message.message):
                message = _("📝 Please send the <b>prompt title</b>.")
                return

            prompt_cache = await prompt_service.get_prompt_cache(admin_id=event.sender_id)
            
            if not prompt_cache:
                await user_service.delete_user_cache(telegram_user_id=event.sender_id)
                buttons = PromptManagmentKeyboard.buttons()
                message = _("❌ Failed to set the state for adding a new prompt. Please try again.")
                return
            
            prompt_cache = await prompt_service.add_new_prompt_cache(
                admin_id=prompt_cache.admin_id,
                image_example_message_id=prompt_cache.image_id,
                prompt_title=event.id
            )
                            
            set_step = await user_service.set_user_cache(
                telegram_user_id=event.sender_id,
                state=States.ADD_NEW_PROMPT_GET_PROMPT_NAME.value
            )
            
            if not set_step or not prompt_cache:
                message = _("❌ Failed to set the state for adding a new prompt. Please try again.")
                return
            
            message = _("🏷️ Please send the <b>prompt button name</b>.")
            
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error('Error in add prompt', exc_info=e)
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = PromptManagmentKeyboard.buttons()
        finally:
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons,
                    parse_mode='html'
                )
                raise events.StopPropagation


async def add_new_prompt_get_name(event: Message) -> None:
    """
    🏷️ Receive the button name for the new prompt
    """
    async with async_translate(user_id=event.sender_id):
        try:
            message = None
            buttons = BackToPromptManagmentKeyboard.buttons()
            
            if not (hasattr(event.message, 'message') and event.message.message):
                message = _("🏷️ Please send the <b>prompt name</b>.")
                return
            
            # Check if the user wants to submit
            if event.message.message == _(BackToPromptManagmentOrSubmitKeyboard.Texts.SUBMIT):
                prompt_cache = await prompt_service.get_prompt_cache(admin_id=event.sender_id)
                
                if not prompt_cache or not prompt_cache.prompts:
                    message = _("⚠️ Please add at least one prompt metadata. No prompts exist.")
                    return
                
                # Retrieve information from stored messages
                title = await bot.get_messages(prompt_cache.admin_id, ids=prompt_cache.title_id)
                example_image = await bot.get_messages(prompt_cache.admin_id, ids=prompt_cache.image_id)
                download_image = await bot.download_media(example_image, file=settings.images_path)
                
                # Create the main prompt
                add_prompt = await prompt_service.add_prompt(
                    title=title.message,
                    example_image_path=download_image
                )
                
                if not add_prompt:
                    await user_service.delete_user_cache(telegram_user_id=event.sender_id)
                    buttons = PromptManagmentKeyboard.buttons()
                    message = _("❌ Failed to create the prompt. Please try again.")
                    return
                
                # Create prompt metadata
                for prompt_metadata in prompt_cache.prompts:
                    name = await bot.get_messages(prompt_cache.admin_id, ids=prompt_metadata.name_id)
                    text = await bot.get_messages(prompt_cache.admin_id, ids=prompt_metadata.prompt_text_id)

                    add_prompt_metadata = await prompt_metadata_service.add_prompt_metadata(
                        name=name.message,
                        prompt_text=text.message,
                        prompt_id=add_prompt.id
                    )
                    
                    if not add_prompt_metadata:
                        # If error occurs, delete the created prompt
                        await prompt_service.delete_prompt(id=add_prompt.id)
                        message = _(Messages.ERROR_IN_PROCESSING)
                        buttons = PromptManagmentKeyboard.buttons()
                        return
                
                await user_service.delete_user_cache(telegram_user_id=event.sender_id)
                message = _("✅ <b>Prompt added successfully!</b>\n📋 Prompt ID: <code>%(prompt_id)s</code>") % {
                    'prompt_id': add_prompt.uid
                }
                buttons = PromptManagmentKeyboard.buttons()
                
                prompt = await prompt_service.get_prompt(prompt_id=add_prompt.id)
                
                bot_info = await bot.get_me()
                caption = _(
                    '<tg-emoji emoji-id="5251681865458293966">📱</tg-emoji> <b>%(title)s</b>\n\n'
                    '<blockquote><tg-emoji emoji-id="5354937148451600987">🎨</tg-emoji> @%(prompt_channel)s</blockquote>\n\n'
                    'click to receive prompt <tg-emoji emoji-id="5821461005858772505">👇</tg-emoji>'
                ) % {
                    'title': prompt.title,
                    'prompt_channel': settings.prompt_channel
                }
                await bot.send_file(
                    event.chat_id,
                    prompt.example_image_path,
                    caption=caption,
                    buttons=PromptBannerKeyboard.buttons(
                        bot_username=bot_info.username,
                        prompts_metadata=prompt.prompts
                    ),
                    parse_mode='html'
                )
                
                return
            
            # Save the prompt name in cache
            prompt_cache = await prompt_service.add_new_prompt_metadata_cache(
                admin_id=event.sender_id,
                name_id=event.id
            )
            
            if not prompt_cache:
                await user_service.delete_user_cache(telegram_user_id=event.sender_id)
                buttons = PromptManagmentKeyboard.buttons()
                message = _("❌ Failed to save prompt name. Please try again.")
                return

            set_step = await user_service.set_user_cache(
                telegram_user_id=event.sender_id,
                state=States.ADD_NEW_PROMPT_GET_PROMPT_TEXT.value
            )
            
            if not set_step:
                message = _("❌ Failed to set the state. Please try again.")
                return
            
            message = _("📝 Please send the <b>prompt text</b>.")
            
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error(f"Error in add prompt", exc_info=e)
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = PromptManagmentKeyboard.buttons()
        finally:
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons,
                    parse_mode='html'
                )
                raise events.StopPropagation


async def add_new_prompt_get_text(event: Message) -> None:
    """
    📝 Receive the text for the new prompt
    """
    async with async_translate(user_id=event.sender_id):
        try:
            message = None
            buttons = BackToPromptManagmentKeyboard.buttons()
            
            if not (hasattr(event.message, 'message') and event.message.message):
                message = _("📝 Please send the <b>prompt text</b>.")
                return
            
            prompt_cache = await prompt_service.add_new_prompt_metadata_cache(
                admin_id=event.sender_id,
                text_id=event.id
            )
            
            if not prompt_cache:
                await user_service.delete_user_cache(telegram_user_id=event.sender_id)
                buttons = PromptManagmentKeyboard.buttons()
                message = _("❌ Failed to save prompt text. Please try again.")
                return
                            
            set_step = await user_service.set_user_cache(
                telegram_user_id=event.sender_id,
                state=States.ADD_NEW_PROMPT_GET_PROMPT_NAME.value
            )
            
            if not set_step:
                message = _("❌ Failed to set the state. Please try again.")
                return
            
            message = _("🔄 If you're done, select <b>%(submit)s</b>\n📝 Otherwise, send the next prompt name.") % {
                "submit": _(BackToPromptManagmentOrSubmitKeyboard.Texts.SUBMIT)
            }
            buttons = BackToPromptManagmentOrSubmitKeyboard.buttons()
            
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error(f"Error in prompt management handlers", exc_info=e)
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = PromptManagmentKeyboard.buttons()
        finally:
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons,
                    parse_mode='html'
                )
                raise events.StopPropagation


async def show_all_prompts(event: Message) -> None:
    """
    📋 Display all prompts
    """
    async with async_translate(user_id=event.sender_id):
        try:
            message = None
            buttons = BackToPromptManagmentKeyboard.buttons()
            
            set_step = await user_service.set_user_cache(
                telegram_user_id=event.sender_id,
                state=States.SHOW_ALL_PROMPTS_GET_UID.value
            )
            
            if not set_step:
                message = _(Messages.ERROR_IN_PROCESSING)
                buttons = PromptManagmentKeyboard.buttons()
                return
            
            message = _("🔍 Please enter the <b>Prompt UID</b> to view all details.")
            
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error(f"Error in prompt management handlers", exc_info=e)
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = PromptManagmentKeyboard.buttons()
        finally:
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons,
                    parse_mode='html'
                )
                raise events.StopPropagation


async def show_all_prompts_get_uid(event: Message) -> None:
    """
    🔍 Get UID and display full prompt details
    """
    async with async_translate(user_id=event.sender_id):
        try:
            prompt_uid = event.message.message
            
            prompt = await prompt_service.get_prompt_by_uid(prompt_uid=prompt_uid)
            
            if not prompt:
                message = _("❌ <b>Prompt not found!</b>\nPlease check the UID and try again.")
                await event.reply(message, buttons=PromptManagmentKeyboard.buttons(), parse_mode='html')
                return
                        
            if not prompt.prompts or not os.path.isfile(prompt.example_image_path):
                await prompt_service.delete_prompt(id=prompt.id)
                message = _("❌ <b>Prompt data is corrupted!</b>\nThe prompt has been removed.")
                await event.reply(message, buttons=PromptManagmentKeyboard.buttons(), parse_mode='html')
                return
            
            # Display main prompt information
            message = _(
                "📋 <b>Prompt Details</b>\n\n"
                "🆔 <b>UID:</b> <code>%(uid)s</code>\n"
                "📝 <b>Title:</b> %(title)s\n"
                "📊 <b>Metadata Count:</b> %(num)d"
            ) % {
                'uid': prompt.uid,
                'title': prompt.title,
                'num': len(prompt.prompts)
            }
            
            send_prompt = await bot.send_file(
                event.chat_id,
                prompt.example_image_path,
                caption=message,
                buttons=RemovePromptKeyboard.buttons(prompt.id),
                parse_mode='html'
            )
            
            # Display each metadata
            for prompt_metadata in prompt.prompts:
                metadata_message = _(
                    "📄 <b>Prompt Metadata</b>\n\n"
                    "🆔 <b>UID:</b> <code>%(uid)s</code>\n"
                    "🏷️ <b>Name:</b> %(name)s\n"
                    "📝 <b>Text:</b>\n<pre>%(text)s</pre>"
                ) % {
                    'uid': prompt_metadata.uid,
                    'name': prompt_metadata.name,
                    'text': prompt_metadata.prompt_text
                }
                
                await bot.send_message(
                    event.chat_id,
                    metadata_message,
                    reply_to=send_prompt,
                    buttons=PromptManagmentKeyboard.buttons(),
                    parse_mode='html'
                )

            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error(f"Error in prompt management handlers", exc_info=e)
            await event.reply(
                _(Messages.ERROR_IN_PROCESSING),
                buttons=PromptManagmentKeyboard.buttons(),
                parse_mode='html'
            )
        finally:
            raise events.StopPropagation


async def show_single_prompt(event: Message) -> None:
    """
    📄 Display a single specific prompt
    """
    async with async_translate(user_id=event.sender_id):
        try:
            message = None
            buttons = BackToPromptManagmentKeyboard.buttons()
            
            set_step = await user_service.set_user_cache(
                telegram_user_id=event.sender_id,
                state=States.SHOW_SINGLE_PROMPT_GET_UID.value
            )
            
            if not set_step:
                message = _(Messages.ERROR_IN_PROCESSING)
                buttons = PromptManagmentKeyboard.buttons()
                return
            
            message = _("🔍 Please enter the <b>Prompt Metadata UID</b> to view details.")
            
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error(f"Error in prompt management handlers", exc_info=e)
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = PromptManagmentKeyboard.buttons()
        finally:
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons,
                    parse_mode='html'
                )
                raise events.StopPropagation


async def show_single_prompt_get_uid(event: Message) -> None:
    """
    🔍 Get UID and display single prompt metadata details
    """
    async with async_translate(user_id=event.sender_id):
        try:
            prompt_uid = event.message.message
            
            prompt = await prompt_metadata_service.get_prompt_with_uid(prompt_uid=prompt_uid)
            
            if not prompt:
                message = _("❌ <b>Prompt not found!</b>\nPlease check the UID and try again.")
                await event.reply(message, buttons=PromptManagmentKeyboard.buttons(), parse_mode='html')
                return
            
            message = _(
                "📄 <b>Prompt Metadata Details</b>\n\n"
                "🆔 <b>UID:</b> <code>%(uid)s</code>\n"
                "🏷️ <b>Name:</b> %(name)s\n"
                "📝 <b>Text:</b>\n<pre>%(text)s</pre>"
            ) % {
                'uid': prompt.uid,
                'name': prompt.name,
                'text': prompt.prompt_text
            }
            
            await event.reply(
                message,
                buttons=PromptManagmentKeyboard.buttons(),
                parse_mode='html'
            )
            
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error(f"Error in prompt management handlers", exc_info=e)
            await event.reply(
                _(Messages.ERROR_IN_PROCESSING),
                buttons=PromptManagmentKeyboard.buttons(),
                parse_mode='html'
            )
        finally:
            raise events.StopPropagation


async def delete_prompt(event: events.CallbackQuery.Event) -> None:
    """
    🗑️ Delete a prompt and all associated metadata
    """
    async with async_translate(user_id=event.sender_id):
        try:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            
            action, datas = RemovePromptKeyboard.parse_data(event.data)
            datas: Optional[RemovePromptKeyboard.Kwargs]
            
            if action == RemovePromptKeyboard.Actions.REMOVE:
                # Get the prompt before deletion
                prompt = await prompt_service.get_prompt(prompt_id=datas.pid)
                
                if prompt:
                    # Delete the associated image file
                    if prompt.example_image_path and os.path.isfile(prompt.example_image_path):
                        try:
                            os.remove(prompt.example_image_path)
                            logger.info(f"Image deleted: {prompt.example_image_path}")
                        except Exception as e:
                            logger.error(f"Could not delete image {prompt.example_image_path}: {e}")
                
                # Delete from database
                await prompt_service.delete_prompt(id=datas.pid)
                
                message = await event.get_message()
                
                await event.edit(
                    message.message,
                    buttons=None,
                    parse_mode='html'
                )
                
                await event.answer(
                    _("✅ <b>Prompt and all associated metadata deleted successfully!</b>"),
                    alert=True
                )

        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error("Error in delete prompt.", exc_info=e)
            await event.reply(
                _(Messages.ERROR_IN_PROCESSING),
                buttons=PromptManagmentKeyboard.buttons(),
                parse_mode='html'
            )
        finally:
            raise events.StopPropagation


async def send_prompt_to_channel(event: Message) -> None:
    """
    📤 Start the process of sending a prompt to a channel
    """
    async with async_translate(user_id=event.sender_id):
        try:
            message = None
            buttons = BackToPromptManagmentKeyboard.buttons()
            
            set_step = await user_service.set_user_cache(
                telegram_user_id=event.sender_id,
                state=States.SEND_PROMPT_TO_CHANNEL_GET_PROMPT.value
            )
            
            if not set_step:
                message = _(Messages.ERROR_IN_PROCESSING)
                buttons = PromptManagmentKeyboard.buttons()
                return
            
            message = _("🔍 Please enter the <b>Prompt UID</b> to send to channel.")
            
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error(f"Error in prompt management handlers", exc_info=e)
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = PromptManagmentKeyboard.buttons()
        finally:
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons,
                    parse_mode='html'
                )
                raise events.StopPropagation


async def send_prompt_to_channel_get_prompt(event: Message) -> None:
    """
    🔍 Get Prompt UID and validate before sending to channel
    """
    async with async_translate(user_id=event.sender_id):
        try:
            message = None
            buttons = BackToPromptManagmentKeyboard.buttons()
            
            prompt = await prompt_service.get_prompt_by_uid(prompt_uid=event.message.message)
            
            if not prompt:
                message = _("❌ <b>Prompt not found!</b>\nPlease send a valid Prompt UID.")
                return
            
            set_step = await user_service.set_user_cache(
                telegram_user_id=event.sender_id,
                state=States.SEND_PROMPT_TO_CHANNEL_GET_CHANNEL.value,
                target=prompt.uid
            )
            
            if not set_step:
                message = _(Messages.ERROR_IN_PROCESSING)
                buttons = PromptManagmentKeyboard.buttons()
                return
            
            message = _("📢 Please enter the <b>Channel ID</b> to send the prompt.\n\n"
                       "📝 <i>Format: -100123456789</i>")
            
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error(f"Error in prompt management handlers", exc_info=e)
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = PromptManagmentKeyboard.buttons()
        finally:
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons,
                    parse_mode='html'
                )
                raise events.StopPropagation


async def send_prompt_to_channel_get_channel(event: Message) -> None:
    """
    📤 Send the selected prompt to the specified channel
    """
    async with async_translate(user_id=event.sender_id):
        try:
            message = None
            buttons = BackToPromptManagmentKeyboard.buttons()
            
            channel_id: str = event.message.message
            
            if not channel_id.lstrip('-').isdigit():
                message = _("❌ <b>Invalid Channel ID format!</b>\n"
                           "Please send a valid Channel ID.\n"
                           "📝 <i>Example: -100123456789</i>")
                return
            
            user_cache = await user_service.get_user_cache(
                telegram_user_id=event.sender_id
            )
            
            if not user_cache or not user_cache.target:
                await user_service.delete_user_cache(
                    telegram_user_id=event.sender_id
                )
                message = _("❌ <b>Session expired!</b>\nPlease start the process again.")
                buttons = PromptManagmentKeyboard.buttons()
                return
            
            prompt = await prompt_service.get_prompt_by_uid(prompt_uid=user_cache.target)
            
            if not prompt:
                await user_service.delete_user_cache(
                    telegram_user_id=event.sender_id
                )
                message = _("❌ <b>Prompt not found!</b>\nThe prompt may have been deleted.")
                buttons = PromptManagmentKeyboard.buttons()
                return
            
            if not os.path.isfile(prompt.example_image_path):
                await prompt_service.delete_prompt(id=prompt.id)
                message = _("❌ <b>Prompt image file is missing!</b>\nThe prompt has been removed.")
                buttons = PromptManagmentKeyboard.buttons()
                return
            
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            
            bot_info = await bot.get_me()
            
            caption = _(
                '<tg-emoji emoji-id="5251681865458293966">📱</tg-emoji> <b>%(title)s</b>\n\n'
                '<blockquote><tg-emoji emoji-id="5354937148451600987">🎨</tg-emoji> @%(prompt_channel)s</blockquote>\n\n'
                'click to receive prompt <tg-emoji emoji-id="5821461005858772505">👇</tg-emoji>'
            ) % {
                'title': prompt.title,
                'prompt_channel': settings.prompt_channel
            }
            
            prompt_sended = await bot.send_file(
                event.chat_id,
                prompt.example_image_path,
                caption=caption,
                buttons=PromptBannerKeyboard.buttons(
                    bot_username=bot_info.username,
                    prompts_metadata=prompt.prompts
                ),
                parse_mode='html'
            )
            
            await bot.send_message(
                types.PeerChannel(int(channel_id)),
                prompt_sended
            )
            
            message = _("✅ <b>Prompt sent to channel successfully!</b>")
            buttons = PromptManagmentKeyboard.buttons()
                        
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error(f"Error in prompt management handlers", exc_info=e)
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = PromptManagmentKeyboard.buttons()
        finally:
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons,
                    parse_mode='html'
                )
                raise events.StopPropagation
