"""Run the Phase 9 evaluation and its focused regression tests."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent


def main() -> None:
    subprocess.run([sys.executable, str(HERE / "run_evaluation.py")], check=True)
    subprocess.run(
        [sys.executable, "-m", "pytest", str(HERE / "test_phase_09.py"), "-q"],
        check=True,
    )


if __name__ == "__main__":
    main()
