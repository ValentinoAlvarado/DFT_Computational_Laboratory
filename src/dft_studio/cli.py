"""Command-line entry point for DFT-STUDIO."""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from dft_studio import __version__


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="dft-studio",
        description="DFT-STUDIO scientific computing workspace.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command-line interface."""
    build_parser().parse_args(argv)
    return 0
