"""Pytest setup for the unit-test suite.

Adds the project root to sys.path so the tests can `import config` and
`from core.extraction import ...` no matter where pytest is launched from.
This file lives in tests/, so the project root is one directory up.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
