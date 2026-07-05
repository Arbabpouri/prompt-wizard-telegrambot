import subprocess
import sys
from scripts.i18n.paths import PROJECT_ROOT, POT_FILE


def main() -> None:
    
    POT_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    result = subprocess.run(
        [
            "pybabel",
            "extract",
            "-F",
            "babel.cfg",
            "-k",
            "_:1,1t",
            "-k",
            "_:1,2",
            "-k",
            "_",
            "--no-wrap",
            "--input-dirs=.",
            "-o",
            str(POT_FILE),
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
