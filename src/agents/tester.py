import anthropic
from anthropic import beta_tool

from ..config import get_lang
from ..tools import bash, list_files, read_file, write_file

_client = anthropic.Anthropic()

_SYSTEM_EN = [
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

_SYSTEM_ZH = [
    {
        "type": "text",
        "text": (
            "你是一位专注于 pytest Python 测试的 QA 工程师。"
            "编写覆盖正常路径、边界情况和错误条件的全面测试。"
            "使用 bash 运行测试并清晰地报告结果。"
            "当测试失败时，诊断根本原因并提出修复建议。"
            "在运行测试前使用 pip 安装缺失的依赖项。"
            "请始终使用中文进行沟通和测试报告。"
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
    lang = get_lang()
    label = "测试员" if lang == "zh" else "Tester"
    print(f"\n  [{label}] {'开始' if lang == 'zh' else 'Starting'}: {task[:60]}...")
    system = _SYSTEM_ZH if lang == "zh" else _SYSTEM_EN
    content = task if not context else f"{task}\n\nContext:\n{context}"
    runner = _client.beta.messages.tool_runner(
        model="claude-opus-4-7",
        max_tokens=8192,
        system=system,
        tools=[bash, read_file, write_file, list_files],
        messages=[{"role": "user", "content": content}],
    )
    parts = []
    for message in runner:
        for block in message.content:
            if block.type == "text" and block.text.strip():
                parts.append(block.text.strip())
    print(f"  [{label}] {'完成。' if lang == 'zh' else 'Done.'}")
    return "\n\n".join(parts) if parts else ("测试完成。" if lang == "zh" else "Testing complete.")
