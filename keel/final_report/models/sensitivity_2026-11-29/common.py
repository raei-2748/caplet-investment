"""Shared set-up for the three investigations of Sun 29 Nov 2026 (yield and deposit sensitivity, the 2031 range's
confidence, the reserve's composition). MODEL. Every calculation reuses the register's engine in
keel/final_report/numbers/ (engine.py, plan.py, completion.py) unchanged; nothing here redesigns the plan."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
NUM = HERE.parents[1] / "numbers"
sys.path.insert(0, str(NUM))

import engine as E        # noqa: E402,F401
import plan as P          # noqa: E402,F401
import completion as C    # noqa: E402,F401


def fmt(x):
    return f"${x:,.0f}"
