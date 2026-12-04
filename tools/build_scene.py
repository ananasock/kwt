#!/usr/bin/env python3
"""Regenerate src/generated/resources (assets, data, kwt_index.json) from tools/kwtgen/layout.py."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from kwtgen import layout, lighting  # noqa: E402

if __name__ == "__main__":
    stats = layout.build().compile(ROOT / "src/generated/resources", bake_lighting=lighting.bake)
    print(stats)
