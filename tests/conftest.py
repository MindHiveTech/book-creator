import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


@pytest.fixture
def book(tmp_path: Path) -> Path:
    """A copy of the sample book in a temporary folder."""
    for name in ("book.yaml",):
        shutil.copy(ROOT / name, tmp_path / name)
    for folder in ("manuscript", "assets", "theme"):
        shutil.copytree(ROOT / folder, tmp_path / folder)
    return tmp_path
