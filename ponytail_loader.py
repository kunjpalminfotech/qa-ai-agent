import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXT = ROOT / "externals" / "ponytail"

def ensure_path():
    p = str(EXT)
    if p not in sys.path:
        sys.path.insert(0, p)

def get_build_injected_context(mode: str | None = None) -> str | None:
    try:
        ensure_path()
        import ponytail

        return ponytail.build_injected_context(mode)
    except Exception:
        return None
