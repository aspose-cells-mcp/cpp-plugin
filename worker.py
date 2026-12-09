"""Source-checkout launcher; installed deployments use adcs_cells_cpp.worker."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from adcs_cells_cpp.worker import main

if __name__ == "__main__":
    main()
