"""CLI that parses an ADL file and dumps its AST."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from src.ast_builder import build_ast


def main() -> None:
    """Read an ADL file, build the AST, and print it as JSON."""

    parser = argparse.ArgumentParser(
        description="Parse an ADL description and dump its AST."
    )
    parser.add_argument(
        "file",
        type=Path,
        help="Path to the ADL (.adl) input file.",
    )
    args = parser.parse_args()

    if not args.file.exists():
        parser.error(f"{args.file} does not exist")
    if args.file.suffix.lower() != ".adl":
        parser.error("only .adl files are supported")

    source = args.file.read_text()
    if not source.strip():
        parser.error("the ADL file appears to be empty")

    ast_root = build_ast(source)
    try:
        payload = asdict(ast_root)
    except TypeError:
        payload = repr(ast_root)

    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
