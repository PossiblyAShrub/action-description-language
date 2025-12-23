"""CLI that parses an ADL file and compiles it to an ASP program."""

from __future__ import annotations

import argparse
from pathlib import Path

from src.ast_builder import build_ast
from src.compile import Compiler


def main() -> None:
    """Read an ADL file, build the AST, and compile it to ASP."""

    parser = argparse.ArgumentParser(
        description="Parse an ADL description and compile it to ASP."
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

    program = build_ast(source)

    compiler = Compiler()
    asp = compiler.compile(program)
    print(asp)


if __name__ == "__main__":
    main()
