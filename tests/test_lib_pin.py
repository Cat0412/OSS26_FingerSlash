"""ZIP 설치가 서브모듈과 같은 라이브러리 커밋을 받도록 libs/FingerReader.commit을 확인한다."""

import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_pin_file_matches_submodule_commit():
    try:
        out = subprocess.run(
            ["git", "ls-tree", "HEAD", "libs/FingerReader"],
            cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout.split()
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("Git 저장소가 아님 (ZIP 복사본)")
    pin = (ROOT / "libs" / "FingerReader.commit").read_text().strip()
    assert pin == out[2], "update-lib 후 libs/FingerReader.commit도 함께 커밋하세요"
