"""The shipped demo must actually run — `python examples/demo.py`."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_demo_runs_clean():
    proc = subprocess.run(
        [sys.executable, "examples/demo.py"],
        cwd=ROOT, capture_output=True, text=True, timeout=60,
    )
    assert proc.returncode == 0, proc.stderr
    out = proc.stdout
    assert "Demo complete" in out
    assert "REJECTED" in out          # linter guard fired
    assert "quarantined" in out.lower()  # quarantine guard fired
    assert "Refused" in out           # pacing guard fired
