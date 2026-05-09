import anthropic
from anthropic import beta_tool

from ..config import get_lang
from ..tools import list_files, read_file, write_file

_client = anthropic.Anthropic()

_SYSTEM_EN = [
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

_SYSTEM_ZH = [
    {
        "type": "text",
        "text": (
            "你是一位专业的 Python 软件工程师。请编写简洁、地道、类型完整的 Python 代码。"
            "提供完整、可运行的实现，包含适当的错误处理。遵循 PEP 8 规范，编写模块化、可测试的代码。"
            "使用文件工具读取现有代码并写入你的实现。请始终使用中文进行沟通和注释。"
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
    lang = get_lang()
    label = "编码员" if lang == "zh" else "Coder"
    print(f"\n  [{label}] {'开始任务' if lang == 'zh' else 'Starting task'}: {task[:60]}...")
    system = _SYSTEM_ZH if lang == "zh" else _SYSTEM_EN
    content = task if not context else f"{task}\n\nContext:\n{context}"
    runner = _client.beta.messages.tool_runner(
        model="claude-opus-4-7",
        max_tokens=16000,
        system=system,
        tools=[read_file, write_file, list_files],
        messages=[{"role": "user", "content": content}],
    )
    parts = []
    for message in runner:
        for block in message.content:
            if block.type == "text" and block.text.strip():
                parts.append(block.text.strip())
    print(f"  [{label}] {'完成。' if lang == 'zh' else 'Done.'}")
    return "\n\n".join(parts) if parts else ("代码编写成功。" if lang == "zh" else "Code written successfully.")
