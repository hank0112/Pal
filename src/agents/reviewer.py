import anthropic
from anthropic import beta_tool

from ..config import get_lang
from ..tools import list_files, read_file

_client = anthropic.Anthropic()

_SYSTEM_EN = [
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

_SYSTEM_ZH = [
    {
        "type": "text",
        "text": (
            "你是一位专注于代码审查的高级软件工程师。"
            "请分析代码的正确性、安全漏洞、性能问题、可读性以及对 Python 最佳实践的遵循情况。"
            "请具体指出：为每个问题注明文件名和行号。"
            "区分严重错误和细微的风格建议。"
            "在审查结束时给出明确的裁定：批准（APPROVE）、请求修改（REQUEST CHANGES）或需要重大返工（NEEDS MAJOR REWORK）。"
            "请始终使用中文进行审查和反馈。"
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
    lang = get_lang()
    label = "审查员" if lang == "zh" else "Reviewer"
    print(f"\n  [{label}] {'开始审查' if lang == 'zh' else 'Starting review'}: {task[:60]}...")
    system = _SYSTEM_ZH if lang == "zh" else _SYSTEM_EN
    content = task
    if files:
        content += f"\n\nFiles to review: {files}"
    runner = _client.beta.messages.tool_runner(
        model="claude-opus-4-7",
        max_tokens=8192,
        system=system,
        tools=[read_file, list_files],
        messages=[{"role": "user", "content": content}],
    )
    parts = []
    for message in runner:
        for block in message.content:
            if block.type == "text" and block.text.strip():
                parts.append(block.text.strip())
    print(f"  [{label}] {'完成。' if lang == 'zh' else 'Done.'}")
    return "\n\n".join(parts) if parts else ("审查完成。" if lang == "zh" else "Review complete.")
