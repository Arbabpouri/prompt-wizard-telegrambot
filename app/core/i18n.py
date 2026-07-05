import gettext
from typing import Optional, AsyncGenerator
from contextvars import ContextVar
from contextlib import asynccontextmanager
from app.core.settings import settings
from app.infrastructure.logging.logger import get_logger
from app.services.user_service import user_service
from scripts.i18n.paths import DOMAIN, LOCALES


logger = get_logger(__name__)

_translations: dict[str, gettext.GNUTranslations | gettext.NullTranslations] = {}


for lang in settings.languages:
    try:

        _translations[lang] = gettext.translation(
            domain=DOMAIN,
            localedir=LOCALES,
            languages=[lang],
            fallback=True,
        )
    
    except Exception as e:
        logger.error(f"Failed to load translation for language {lang}", exc_info=True)
        _translations[lang] = gettext.NullTranslations()


_language_ctx_var: ContextVar[str] = ContextVar("language", default=settings.default_lang)


def _(text: str) -> str:
    try:
        lang = _language_ctx_var.get()
        if lang and lang in settings.languages:
            translator = _translations.get(lang, _translations[settings.default_lang])
            return translator.gettext(text)
        return text
    except:
        return text


@asynccontextmanager
async def async_translate(language: Optional[str] = None, user_id: Optional[int] = None) -> AsyncGenerator:
    
    lang = None

    if lang and lang in settings.languages:
        lang = language
    else:
        
        user = await user_service.get_user(telegram_user_id=user_id)
        lang = user.language if user and user.language and user.language in settings.languages else settings.default_lang

    try:
        token = _language_ctx_var.set(lang)
        yield
    finally:
        _language_ctx_var.reset(token)
