import sys
from pathlib import Path

import pytest

from python.runtime import require_supported_python


def test_runtime_version_matches_ci_pin():
    target = (Path(__file__).resolve().parents[1] / ".python-version").read_text().strip()
    major, minor, _patch = map(int, target.split("."))
    require_supported_python((major, minor, 0))
    require_supported_python((major, minor, 99))
    with pytest.raises(SystemExit, match="or newer is required"):
        require_supported_python((major, minor - 1, 99))
    require_supported_python(sys.version_info)
