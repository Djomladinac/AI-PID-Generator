import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "pid-generator"
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))

EXAMPLES = SKILL / "examples"
PRACTICES = SKILL / "references" / "practices"
