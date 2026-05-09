import anthropic

from .agents.coder import code
from .agents.reviewer import review
from .agents.tester import test
from .config import get_lang
from .tools import bash, list_files, read_file, write_file

_client = anthropic.Anthropic()

_SYSTEM_EN = [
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

_SYSTEM_ZH = [
    {
        "type": "text",
        "text": (
            "你是 PAL —— 一位管理专业智能体团队的高级软件工程协调员。\n\n"
            "你的团队：\n"
            "- code：负责编写和修改代码文件\n"
            "- review：负责审查代码质量和正确性\n"
            "- test：负责编写和运行测试\n"
            "- bash、read_file、write_file、list_files：直接进行文件和 Shell 操作\n\n"
            "对于任何非简单的编程任务，请遵循以下工作流程：\n"
            "1. 理解需求\n"
            "2. 使用 'code' 实现功能\n"
            "3. 使用 'review' 验证代码质量\n"
            "4. 使用 'test' 编写并运行测试\n"
            "5. 修复审查或测试中发现的问题\n"
            "6. 总结交付内容\n\n"
            "请智能协调。简单请求可能只需要一两个智能体，复杂功能需要完整的工作流程。"
            "请始终使用中文回复。"
        ),
        "cache_control": {"type": "ephemeral"},
    }
]

_TOOLS = [code, review, test, bash, read_file, write_file, list_files]


def run(task: str) -> None:
    """Run PAL on a coding task."""
    lang = get_lang()
    system = _SYSTEM_ZH if lang == "zh" else _SYSTEM_EN
    start_msg = "PAL: 正在开始任务..." if lang == "zh" else "PAL: Starting task..."
    print(f"\n{start_msg}\n{'─' * 60}")
    runner = _client.beta.messages.tool_runner(
        model="claude-opus-4-7",
        max_tokens=16000,
        thinking={"type": "adaptive"},
        system=system,
        tools=_TOOLS,
        messages=[{"role": "user", "content": task}],
    )
    print()
    for message in runner:
        for block in message.content:
            if block.type == "text" and block.text.strip():
                print(block.text)
    print(f"\n{'─' * 60}")
