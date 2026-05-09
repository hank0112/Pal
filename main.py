#!/usr/bin/env python3
import argparse
import sys

from dotenv import load_dotenv

load_dotenv()

from src.config import set_lang
from src.pal import run


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="pal",
        description="PAL - Your AI Coding Assistant",
    )
    parser.add_argument(
        "--lang",
        "-l",
        choices=["en", "zh"],
        default="en",
        help="Language for PAL responses: 'en' (English) or 'zh' (Chinese). Default: en",
    )
    parser.add_argument(
        "task",
        nargs="*",
        help="Coding task to perform (omit to read from stdin)",
    )
    args = parser.parse_args()

    set_lang(args.lang)

    if args.task:
        task = " ".join(args.task)
    else:
        if args.lang == "zh":
            print("PAL - 您的 AI 编程助手")
            print("请输入您的任务（输入完成后按 Ctrl+D）：\n")
        else:
            print("PAL - Your AI Coding Assistant")
            print("Enter your task (Ctrl+D when done):\n")
        try:
            task = sys.stdin.read().strip()
        except EOFError:
            print("No input provided." if args.lang == "en" else "未提供输入。")
            sys.exit(1)

    if not task:
        print("Error: No task provided." if args.lang == "en" else "错误：未提供任务。")
        sys.exit(1)

    try:
        run(task)
    except KeyboardInterrupt:
        print("\n\nInterrupted.")
        sys.exit(130)


if __name__ == "__main__":
    main()
