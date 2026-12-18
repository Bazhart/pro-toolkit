"""Make the toolkit importable from the tests, and give each test its own folders."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import load_config  # noqa: E402


@pytest.fixture
def cfg(tmp_path):
    """The example config, with every folder inside the test's temporary folder."""
    return load_config(overrides={"paths": {
        "data_dir": str(tmp_path / "data"), "output_dir": str(tmp_path / "output"),
        "state_dir": str(tmp_path / "state"), "logs_dir": str(tmp_path / "logs")}})
