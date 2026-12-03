"""Command-line entry point. Prints one line per problem, sorted by line; exits 1 when there are any, 2 when a file
cannot be read."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .check import check

EXIT_OK = 0
EXIT_PROBLEMS = 1
EXIT_INVALID = 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="aria-attribute-validator", description="Check ARIA roles, states, and properties in HTML."
    )
    parser.add_argument("files", nargs="+", type=Path, help="HTML files to check")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    total = 0
    unreadable = 0
    for path in args.files:
        try:
            html = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            # Report it and keep going, so one bad path does not hide problems in the files after it.
            print(f"aria-attribute-validator: cannot read {path}: {exc}", file=sys.stderr)
            unreadable += 1
            continue
        for problem in check(html):
            total += 1
            print(f"{path}:{problem.line}: {problem.rule}: {problem.message}")
    print(f"{total} problem{'s' if total != 1 else ''}")
    if unreadable:
        return EXIT_INVALID
    return EXIT_PROBLEMS if total else EXIT_OK
