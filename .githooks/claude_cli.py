"""Find and run the Claude Code CLI. Shared by the git hooks and fix-grammar.py."""

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

# Claude may reply with symbols that the default Windows encoding can't print.
sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")


def find_claude() -> str | None:
    """Return the path of the CLI, or None if it is not installed.

    Looks on PATH first, then for the copy bundled with the VS Code extension.
    """
    # On Windows, ask for the .exe: a claude.cmd would cut the prompt at its first newline.
    name = "claude.exe" if os.name == "nt" else "claude"
    if on_path := shutil.which(name):
        return on_path

    extensions = Path.home() / ".vscode" / "extensions"
    bundled = list(extensions.glob(f"anthropic.claude-code-*/resources/native-binary/{name}"))
    return str(max(bundled, key=_extension_version)) if bundled else None


def _extension_version(binary: Path) -> list[int]:
    # .../anthropic.claude-code-2.1.358-win32-x64/resources/native-binary/claude.exe
    version = re.search(r"claude-code-([\d.]+)", binary.parents[2].name)
    return [int(n) for n in re.findall(r"\d+", version[1])] if version else []


def ask_claude(claude: str, prompt: str, stdin: bytes, tools: tuple[str, ...] = ()) -> tuple[int, str]:
    """Run Claude once on `stdin` and return (exit code, reply)."""
    result = subprocess.run(
        [claude, "-p", "--tools", *(tools or [""]), "--", prompt],
        input=stdin,
        stdout=subprocess.PIPE,
    )
    return result.returncode, result.stdout.decode("utf-8", errors="replace")
