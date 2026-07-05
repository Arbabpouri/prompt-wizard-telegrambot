import subprocess
import sys
from scripts.i18n.paths import PROJECT_ROOT, LOCALES
from app.core.settings import settings


def main() -> None:
    result = subprocess.run(
        [
            "pybabel", 
            "compile", 
            "-d", 
            str(LOCALES),
        ],
        cwd=PROJECT_ROOT,
        check=False,
        stdout=sys.stdout,
        stderr=sys.stderr,
        text=True,
    )
    return sys.exit(result.returncode)


if __name__ == "__main__":
    main()
