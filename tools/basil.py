"""Run Basil from the repository without installing it."""

import sys
from pathlib import Path

# Replaces tools/: there `basil` is this script, which would shadow the package.
sys.path[0] = str(Path(__file__).resolve().parent.parent / "src")

from basil.__main__ import main

sys.exit(main(sys.argv[1:]))
