#!/usr/bin/env python3
"""Build the static site into dist/ and refresh MOCK-NAMES.md."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from render import build_site


if __name__ == "__main__":
    build_site(ROOT)
