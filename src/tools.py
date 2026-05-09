import subprocess
from pathlib import Path

from anthropic import beta_tool


@beta_tool
def read_file(path: str) -> str:
    """Read the contents of a file.

    Args:
        path: Relative or absolute path to the file to read.
    """
    try:
        return Path(path).read_text(encoding="utf-8")
    except FileNotFoundError:
        return f"File not found: {path}"
    except Exception as e:
        return f"Error reading {path}: {e}"


@beta_tool
def write_file(path: str, content: str) -> str:
    """Write content to a file, creating parent directories as needed.

    Args:
        path: Relative or absolute path to the file to write.
        content: Full file content to write.
    """
    try:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        return f"Wrote {len(content)} chars to {path}"
    except Exception as e:
        return f"Error writing {path}: {e}"


@beta_tool
def list_files(directory: str = ".") -> str:
    """List files in a directory tree, excluding hidden files and cache directories.

    Args:
        directory: Directory path to list. Defaults to current working directory.
    """
    try:
        skip = {"__pycache__", ".git", ".venv", "node_modules", ".pytest_cache"}
        files = []
        for p in sorted(Path(directory).rglob("*")):
            if p.is_file() and not any(
                part in skip or part.startswith(".") for part in p.parts
            ):
                files.append(str(p))
        return "\n".join(files) if files else "(empty)"
    except Exception as e:
        return f"Error listing {directory}: {e}"


@beta_tool
def bash(command: str) -> str:
    """Execute a shell command and return its output.

    Args:
        command: Shell command to execute.
    """
    try:
        result = subprocess.run(
            command, shell=True, capture_output=True, text=True, timeout=120
        )
        parts = []
        if result.stdout.strip():
            parts.append(result.stdout.strip())
        if result.stderr.strip():
            parts.append(f"[stderr]\n{result.stderr.strip()}")
        if result.returncode != 0:
            parts.append(f"[exit code {result.returncode}]")
        return "\n".join(parts) if parts else "(no output)"
    except subprocess.TimeoutExpired:
        return "Error: command timed out after 120 seconds"
    except Exception as e:
        return f"Error: {e}"
