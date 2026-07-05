import subprocess
import sys
from scripts.i18n.paths import PROJECT_ROOT, LOCALES, POT_FILE, DOMAIN
from app.core.settings import settings


def create_new_locale(locale_code: str) -> int:
    
    if not POT_FILE.exists():
        print(f"Error: {POT_FILE} does not exist. Run i18n-extract first.")  # noqa: T201
        return 1
    
    new_locale_dir = LOCALES / locale_code / "LC_MESSAGES"
    if new_locale_dir.exists():
        print(f"Locale '{locale_code}' already exists. Skipping.") #noqa: T201
        return 0
    
    result = subprocess.run(
        [
            "pybabel",
            "init",
            "-d",
            str(LOCALES),
            "-D",
            DOMAIN,
            "-i",
            str(POT_FILE),
            "-l",
            locale_code,
        ],
        cwd=PROJECT_ROOT,
        check=False,
        stdout=sys.stdout,
        stderr=sys.stderr,
        text=True,
    )
    
    return result.returncode


def main() -> int:
    
    if len(sys.argv) >= 2:
        locale_code = sys.argv[1]
        print(locale_code)
        result = create_new_locale(locale_code=locale_code)
        sys.exit(result)
    
    missing_locales = []
    for locale in settings.languages:
        locale_dir = LOCALES / locale / "LC_MESSAGES"
        if not locale_dir.exists():
            missing_locales.append(locale)
        
    if not missing_locales:
        print("All locales from settings are already available.")  # noqa: T201
        sys.exit(0)
    
    print(f"Generating missing locales: {', '.join(missing_locales)}")  # noqa: T201
    for locale_code in missing_locales:
        result = create_new_locale(locale_code=locale_code)
        if result != 0:
            print(f"Failed to create locale '{locale_code}'")  # noqa: T201
            sys.exit(result)
            
    print("All missing locales have been generated.")  # noqa: T201
    sys.exit(0)


if __name__ == "__main__":
    main()
