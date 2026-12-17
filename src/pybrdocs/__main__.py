"""Permite ``python -m pybrdocs`` (ADR 0025)."""

import sys

from ._cli import main

if __name__ == "__main__":
    sys.exit(main())
