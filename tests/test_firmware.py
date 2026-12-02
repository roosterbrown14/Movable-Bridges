"""Compile the controller for every bridge profile (skipped if arduino-cli is missing)."""
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CLI = shutil.which("arduino-cli") or str(Path.home() / ".local/bin/arduino-cli")


@pytest.mark.skipif(not Path(CLI).exists(), reason="arduino-cli not installed")
@pytest.mark.parametrize("bridge_id", range(1, 11))
def test_compiles(bridge_id):
    r = subprocess.run([CLI, "compile", "-b", "arduino:avr:uno", "--warnings", "all", "--build-property",
                        f"compiler.cpp.extra_flags=-DBRIDGE_ID={bridge_id}", str(ROOT / "firmware" / "bridge_controller")],
                       capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "warning:" not in (r.stdout + r.stderr)
