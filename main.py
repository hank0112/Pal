#!/usr/bin/env python3
import sys

from dotenv import load_dotenv

load_dotenv()

from src.pal import run


def main() -> None:
    if len(sys.argv) > 1:
        task = " ".join(sys.argv[1:])
    else:
        print("PAL - Your AI Coding Assistant")
        print("Enter your task (Ctrl+D when done):\n")
        try:
            task = sys.stdin.read().strip()
        except EOFError:
            print("No input provided.")
            sys.exit(1)

    if not task:
        print("Error: No task provided.")
        sys.exit(1)

    try:
        run(task)
    except KeyboardInterrupt:
        print("\n\nInterrupted.")
        sys.exit(130)


if __name__ == "__main__":
    main()
