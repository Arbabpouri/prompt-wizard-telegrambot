import subprocess
import sys
import argparse
from scripts.alembic.paths import PROJECT_ROOT

def main() -> None:
    
    default_message = "script_auto_revision"
    parser = argparse.ArgumentParser(description="Run Alembic revision autogenerate")
    
    parser.add_argument(
        "--message",
        "-m",
        nargs="?",
        default=default_message,
        help=f"Revision message (default: '{default_message}')"
    )
    args = parser.parse_args()
    revision_message = args.message.strip() or default_message
    
    result = subprocess.run(
        ["alembic", "revision", "--autogenerate", "-m", revision_message],
        cwd=PROJECT_ROOT,
        check=False,
        stdout=sys.stdout,
        stderr=sys.stderr,
        text=True,
    )
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
