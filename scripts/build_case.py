#!/usr/bin/env python3
"""Backward-compatible wrapper for `tsa init-case`."""

import sys

from tsa_cli.cli import main


if __name__ == "__main__":
    sys.argv.insert(1, "init-case")
    raise SystemExit(main())
