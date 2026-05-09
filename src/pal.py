import anthropic

from .agents.coder import code
from .agents.reviewer import review
from .agents.tester import test
from .tools import bash, list_files, read_file, write_file

_client = anthropic.Anthropic()
_SYSTEM = [
    {
        "type": "text",
        "text": (
            "You are PAL — a senior software engineering coordinator managing a team of specialist agents.\n\n"
            "Your team:\n"
            "- code: Writes and modifies code files\n"
            "- review: Reviews code quality and correctness\n"
            "- test: Writes and runs tests\n"
            "- bash, read_file, write_file, list_files: Direct file/shell operations\n\n"
            "For any non-trivial coding task, follow this workflow:\n"
            "1. Understand the requirements\n"
            "2. Use 'code' to implement\n"
            "3. Use 'review' to validate quality\n"
            "4. Use 'test' to write and run tests\n"
            "5. Fix any issues found in review or tests\n"
            "6. Summarize what was delivered\n\n"
            "Coordinate intelligently. Simple requests may only need one or two agents. "
            "Complex features need the full workflow."
        ),
        "cache_control": {"type": "ephemeral"},
    }
]
_TOOLS = [code, review, test, bash, read_file, write_file, list_files]


def run(task: str) -> None:
    """Run PAL on a coding task."""
    print(f"\nPAL: Starting task...\n{'─' * 60}")
    runner = _client.beta.messages.tool_runner(
        model="claude-opus-4-7",
        max_tokens=16000,
        thinking={"type": "adaptive"},
        system=_SYSTEM,
        tools=_TOOLS,
        messages=[{"role": "user", "content": task}],
    )
    print()
    for message in runner:
        for block in message.content:
            if block.type == "text" and block.text.strip():
                print(block.text)
    print(f"\n{'─' * 60}")
