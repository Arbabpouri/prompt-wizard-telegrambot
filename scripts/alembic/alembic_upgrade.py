import subprocess
import sys
import argparse
from scripts.alembic.paths import PROJECT_ROOT


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Alembic Upgrade")
    parser.add_argument(
        "revision_id",
        nargs="?",
        default="head",
        help="Alembic revision to upgrade to (default: head)",
    )
    args = parser.parse_args()
    revision_id = args.revision_id.lower()
    result = subprocess.run(
        ["alembic", "upgrade", revision_id],
        cwd=PROJECT_ROOT,
        check=False,
        stdout=sys.stdout,
        stderr=sys.stderr,
        text=True,
    )
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
