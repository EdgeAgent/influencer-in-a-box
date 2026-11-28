"""Fallback runner if pytest is unavailable: python3 tests/run_tests.py
(The canonical run is `python3 -m pytest` from the repo root.)"""
import pathlib
import subprocess
import sys

if __name__ == "__main__":
    root = pathlib.Path(__file__).resolve().parent.parent
    sys.exit(subprocess.call([sys.executable, "-m", "pytest", "-q"], cwd=root))
