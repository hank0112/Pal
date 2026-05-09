import anthropic
from anthropic import beta_tool

from ..tools import list_files, read_file

_client = anthropic.Anthropic()
_SYSTEM = [
    {
        "type": "text",
        "text": (
            "You are a senior software engineer specializing in code review. "
            "Analyze code for correctness, security vulnerabilities, performance issues, "
            "readability, and adherence to Python best practices. "
            "Be specific: cite file names and line numbers for each issue. "
            "Distinguish critical bugs from minor style suggestions. "
            "End your review with a clear VERDICT: APPROVE, REQUEST CHANGES, or NEEDS MAJOR REWORK."
        ),
        "cache_control": {"type": "ephemeral"},
    }
]


@beta_tool
def review(task: str, files: str = "") -> str:
    """Delegate a code review to the specialist reviewer agent.

    The reviewer reads code files and provides detailed feedback with a final verdict.
    Use this after writing new code or before merging changes.

    Args:
        task: What to review and any specific concerns or criteria to evaluate.
        files: Comma-separated file paths to review (optional).
    """
    print(f"\n  [Reviewer] Starting review: {task[:60]}...")
    content = task
    if files:
        content += f"\n\nFiles to review: {files}"
    runner = _client.beta.messages.tool_runner(
        model="claude-opus-4-7",
        max_tokens=8192,
        system=_SYSTEM,
        tools=[read_file, list_files],
        messages=[{"role": "user", "content": content}],
    )
    parts = []
    for message in runner:
        for block in message.content:
            if block.type == "text" and block.text.strip():
                parts.append(block.text.strip())
    print("  [Reviewer] Done.")
    return "\n\n".join(parts) if parts else "Review complete."
