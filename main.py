from __future__ import annotations

import argparse
import sys
from pathlib import Path

from minilang import Interpreter, Lexer, LexerError, Parser, ParserError


def run(source: str, *, repl: bool = False) -> int:
    try:
        tokens = Lexer(source).tokens()
        statements = Parser(tokens).parse().statements
        interpreter = Interpreter()
        interpreter.interpret(statements)
        return 0
    except (LexerError, ParserError) as exc:
        print(f"Syntax error: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:  # noqa: BLE001
        print(f"Runtime error: {exc}", file=sys.stderr)
        return 2


def repl() -> int:
    print("MiniLang REPL. Type 'exit' to quit.")
    buffer = []
    while True:
        try:
            line = input("» ")
        except EOFError:
            print()
            break
        if line.strip() == "exit":
            break
        if not line.strip():
            continue
        buffer.append(line)
        if line.strip().endswith(";") or line.strip().endswith("}"):
            source = "\n".join(buffer)
            buffer.clear()
            run(source, repl=True)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="MiniLang interpreter")
    parser.add_argument("file", nargs="?", help="Path to a MiniLang source file")
    parser.add_argument("--repl", action="store_true", help="Start a REPL session")
    args = parser.parse_args()

    if args.repl or not args.file:
        return repl()
    path = Path(args.file)
    if not path.exists():
        print(f"File not found: {path}", file=sys.stderr)
        return 1
    return run(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    raise SystemExit(main())
