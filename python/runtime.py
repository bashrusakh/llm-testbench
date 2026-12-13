"""Check the maintained Python release line before launching the application."""
from pathlib import Path
import sys


def require_supported_python(version_info=None):
    target = (Path(__file__).resolve().parents[1] / ".python-version").read_text(
        encoding="utf-8"
    ).strip()
    minimum = tuple(int(part) for part in target.split(".")[:2])
    version_info = sys.version_info if version_info is None else version_info
    if tuple(version_info[:2]) < minimum:
        raise SystemExit(
            f"Python {'.'.join(map(str, minimum))} or newer is required "
            f"(CI uses {target}). Install the current interpreter and recreate "
            "any virtual environment using an older release line."
        )


if __name__ == "__main__":
    require_supported_python()
