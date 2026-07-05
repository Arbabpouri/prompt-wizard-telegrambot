from pathlib import Path
from app.core.settings import settings

I18N_SCRIPTS_PATH = Path(__file__).parent
SCRIPTS_PATH = I18N_SCRIPTS_PATH.parent
PROJECT_ROOT = SCRIPTS_PATH.parent
LOCALES = PROJECT_ROOT / settings.locale_dir
DOMAIN = "messages"
POT_FILE = LOCALES / f"{DOMAIN}.pot"
