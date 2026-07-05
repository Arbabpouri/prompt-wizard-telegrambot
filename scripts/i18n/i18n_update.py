import subprocess
import sys
from scripts.i18n.paths import PROJECT_ROOT, LOCALES, DOMAIN, POT_FILE


def main() -> None:
    result = subprocess.run(
        [
            "pybabel", 
            "update", 
            "-d", 
            str(LOCALES),
            "-D",
            DOMAIN,
            "-i",
            str(POT_FILE)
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
