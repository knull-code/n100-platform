import sys
from pathlib import Path

ROOT = Path(__file__).parent
for p in [ROOT, ROOT / "src", ROOT / "src" / "etl"]:
    sys.path.insert(0, str(p))