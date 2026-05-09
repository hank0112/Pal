import anthropic
from anthropic import beta_tool

from ..tools import list_files, read_file, write_file

_client = anthropic.Anthropic()
_SYSTEM = [
    {
        "type": "text",
        "text": (
            "You are an expert Python software engineer. Write clean, idiomatic, "
            "well-typed Python code. Produce complete, working implementations with "
            "proper error handling. Follow PEP 8 and write modular, testable code. "
            "Use the file tools to read existing code and write your implementations."
        ),
        "cache_control": {"type": "ephemeral"},
    }
]


@beta_tool
def code(task: str, context: str = "") -> str:
    """Delegate a coding task to the specialist coding agent.

    The coding agent writes new code or modifies existing files based on the task
    description. Use this for implementing features, fixing bugs, or refactoring.

    Args:
        task: Clear description of what code to write or modify.
        context: Optional extra context such as file paths, requirements, or constraints.
    """
    print(f"\n  [Coder] Starting task: {task[:60]}...")
    content = task if not context else f"{task}\n\nContext:\n{context}"
    runner = _client.beta.messages.tool_runner(
        model="claude-opus-4-7",
        max_tokens=16000,
        system=_SYSTEM,
        tools=[read_file, write_file, list_files],
        messages=[{"role": "user", "content": content}],
    )
    parts = []
    for message in runner:
        for block in message.content:
            if block.type == "text" and block.text.strip():
                parts.append(block.text.strip())
    print("  [Coder] Done.")
    return "\n\n".join(parts) if parts else "Code written successfully."
