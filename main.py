import argparse
import sys
from pathlib import Path

from core.interpreter import Interpreter
from core.parser import Parser
from core.errors import EzScriptError
from tools.formatter import format_file

VERSION = "1.0.0"


def repl():
    print(f"EzScript {VERSION} interactive shell")
    print("Type .exit to quit. One statement per line; use files for blocks.")
    interpreter = Interpreter()
    while True:
        try:
            line = input("ez> ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if line.strip() in {".exit", ".quit"}:
            break
        if not line.strip():
            continue
        interpreter.run(line)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="ezscript",
        description="EzScript — Code without complexity."
    )
    parser.add_argument("file", nargs="?", help="EzScript source file (.ez)")
    parser.add_argument("--version", action="version", version=f"EzScript {VERSION}")
    parser.add_argument("--repl", action="store_true", help="start interactive shell")
    parser.add_argument("--check", action="store_true", help="check syntax without running")
    parser.add_argument("--format", action="store_true", help="format the source file")
    args = parser.parse_args(argv)

    if args.repl or not args.file:
        repl()
        return 0

    path = Path(args.file)
    if path.suffix.lower() != ".ez":
        print("Error: EzScript source files must use the .ez extension.")
        return 2
    if not path.is_file():
        print(f"Error: file not found: {path}")
        return 2

    if args.format:
        try:
            format_file(path)
            print(f"Formatted: {path}")
            return 0
        except Exception as exc:
            print(f"Format error: {exc}")
            return 1

    source = path.read_text(encoding="utf-8")
    if args.check:
        try:
            Parser().parse(source)
            print(f"Syntax OK: {path}")
            return 0
        except EzScriptError as exc:
            print(f"EzScript Error: {exc}")
            return 1

    print(f"EzScript {VERSION}")
    print("Code without complexity.")
    print("-" * 40)
    print(f"Running: {path}")
    print("-" * 40)
    interpreter = Interpreter(project_root=path.resolve().parent)
    success = interpreter.run_file(path)
    print("-" * 40)
    print("Program finished." if success else "Program stopped with errors.")
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
