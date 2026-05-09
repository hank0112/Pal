import anthropic
from anthropic import beta_tool

from ..tools import bash, list_files, read_file, write_file

_client = anthropic.Anthropic()
_SYSTEM = [
    {
        "type": "text",
        "text": (
            "You are a QA engineer specializing in Python testing with pytest. "
            "Write comprehensive tests covering happy paths, edge cases, and error conditions. "
            "Run tests using bash and report results clearly. "
            "When tests fail, diagnose the root cause and suggest fixes. "
            "Install missing dependencies with pip before running tests."
        ),
        "cache_control": {"type": "ephemeral"},
    }
]


@beta_tool
def test(task: str, context: str = "") -> str:
    """Delegate a testing task to the specialist testing agent.

    The testing agent writes pytest tests and executes them via bash.

    Args:
        task: What to test or what testing work to perform.
        context: Optional context such as the module or function being tested.
    """
    print(f"\n  [Tester] Starting: {task[:60]}...")
    content = task if not context else f"{task}\n\nContext:\n{context}"
    runner = _client.beta.messages.tool_runner(
        model="claude-opus-4-7",
        max_tokens=8192,
        system=_SYSTEM,
        tools=[bash, read_file, write_file, list_files],
        messages=[{"role": "user", "content": content}],
    )
    parts = []
    for message in runner:
        for block in message.content:
            if block.type == "text" and block.text.strip():
                parts.append(block.text.strip())
    print("  [Tester] Done.")
    return "\n\n".join(parts) if parts else "Testing complete."
