import sys
from pathlib import Path

# Ensure local src/ is on the import path
repo_root = Path(__file__).resolve().parent
sys.path.insert(0, str(repo_root / "src"))

from battery_flow.main import main  # noqa: E402

if __name__ == "__main__":
    main()
