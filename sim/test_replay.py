"""Exercise the full synthetic export with the kit calculations in the regular test suite."""
from pathlib import Path
import subprocess
import sys


def test_replay(tmp_path):
    script = Path(__file__).parent / "replay_export.py"
    target = tmp_path / "export.csv"
    subprocess.run([sys.executable, str(script), str(target)], check=True, timeout=90)
    assert target.stat().st_size > 0
