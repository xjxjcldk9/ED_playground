"""Fix the English grammar of one solution with Claude, leaving the math alone.

  uv run fix-grammar.py 1.62       -> fix chapter 1, Sol. 62 in place and show the diff
  uv run fix-grammar.py -n 1.62    -> only show the diff, change nothing

Save the file in your editor first. Nothing is written if Claude altered any math.
"""

import argparse
import difflib
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / ".githooks"))
from claude_cli import ask_claude, find_claude  # noqa: E402

PROMPT = """\
On stdin is one worked solution to a problem from Griffiths, Introduction to
Electrodynamics, written in LaTeX by a student. Correct its English: grammar,
spelling, punctuation, and phrasing that is wrong or unidiomatic.

Rules:
- Make the smallest edits that give correct, natural English. Keep the author's
  voice, and leave sentences that are already correct alone.
- Do not change the mathematics or the argument, even if you think it is wrong.
  Keep every formula exactly as written and in the same order. The only change
  allowed inside math is punctuation at the very end of a displayed equation.
- Keep the LaTeX commands, line breaks and indentation.
Reply with the complete corrected LaTeX only: no explanation, no code fence."""

FORMULA = re.compile(
    r"""
      \\\[ .*? \\\]                                                    # \[ ... \]
    | \\\( .*? \\\)                                                    # \( ... \)
    | \\begin\{(equation|align|gather)(\*?)\} .*? \\end\{\1\2\}        # equation, align*, ...
    | (?<!\\)\$ .*? (?<!\\)\$                                          # $ ... $, but not \$
    """,
    re.DOTALL | re.VERBOSE,
)
# Punctuation just before a formula's closing delimiter.
END_PUNCTUATION = re.compile(r"[.,;]+(?=(?:\\\]|\\\)|\$|\\end\{\w+\*?\})\Z)")


def log(message: str) -> None:
    print(f"fix-grammar: {message}", file=sys.stderr, flush=True)


def die(message: str) -> None:
    log(message)
    sys.exit(1)


def parse_args() -> tuple[int, str, bool]:
    parser = argparse.ArgumentParser(description="Fix the English grammar of one solution with Claude.")
    parser.add_argument("-n", "--dry-run", action="store_true", help="only show the diff, change nothing")
    parser.add_argument("solution", metavar="CHAPTER.PROBLEM", help="for example 1.62")
    args = parser.parse_args()
    match = re.fullmatch(r"([0-9]+)\.([0-9]+)", args.solution)
    if not match:
        parser.error(f"expected CHAPTER.PROBLEM (for example 1.62), got {args.solution!r}")
    return int(match[1]), match[2], args.dry_run


def read(path: Path) -> str:
    return path.read_bytes().decode("utf-8")  # unlike read_text, keeps line endings as they are


def find_solution(text: str, problem: str) -> str | None:
    """Return the solution, from its heading to the next heading or the end of the file."""
    match = re.search(
        rf"^\\subsection\*\{{Sol\. {problem}\}}.*?(?=\s*(?:^\\(?:sub)?section\b|\Z))",
        text,
        re.DOTALL | re.MULTILINE,
    )
    return match[0] if match else None


def clean_reply(reply: str) -> str:
    """Drop CRs, a code fence if there is one, and surrounding blank lines."""
    reply = reply.replace("\r", "").strip()
    reply = re.sub(r"\A```\w*\n", "", reply)
    reply = re.sub(r"\n?```\Z", "", reply)
    return reply.strip()


def skeleton(solution: str) -> list[str]:
    """Return what Claude must not change: the heading and every formula.

    Whitespace and punctuation at the end of a formula are ignored.
    """
    formulas = (re.sub(r"\s+", "", m[0]) for m in FORMULA.finditer(solution))
    return [solution.split("\n")[0], *(END_PUNCTUATION.sub("", f) for f in formulas)]


def show_diff(old: str, new: str) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        for name, text in ("old", old), ("new", new):
            Path(tmp, name).write_bytes(text.encode("utf-8"))
        diff = subprocess.run(
            ["git", "--no-pager", "-c", "core.autocrlf=false", "diff", "--no-index", "--word-diff=color", "--", "old", "new"],
            cwd=tmp,
            stdout=subprocess.PIPE,
        ).stdout
    if os.name == "nt":
        os.system("")  # makes the Windows console understand color codes
    body = diff.split(b"\n", 4)[-1]  # skip the 4 header lines with the file names
    sys.stdout.buffer.write(body)
    sys.stdout.flush()


def main() -> None:
    chapter, problem, dry_run = parse_args()

    tex = next(iter(sorted(ROOT.glob(f"latex/chapters/ch{chapter:02d}_*.tex"))), None)
    if tex is None:
        die(f"no file for chapter {chapter}")
    tex_name = tex.relative_to(ROOT).as_posix()
    claude = find_claude()
    if claude is None:
        die("Claude Code CLI not found")
    old = find_solution(read(tex), problem)
    if old is None:
        die(f"Sol. {problem} not found in {tex_name}")

    log(f"Claude is checking Sol. {problem} in {tex_name} ...")
    code, reply = ask_claude(claude, PROMPT, old.encode("utf-8"))
    if code != 0:
        print(reply, file=sys.stderr)
        die("Claude failed; nothing changed")
    new = clean_reply(reply)

    math_changes = list(difflib.unified_diff(skeleton(old), skeleton(new), "old", "new", n=0, lineterm=""))
    if math_changes:
        print("\n".join(math_changes), file=sys.stderr)
        die("Claude's reply changed the math (above); nothing changed. Try again.")

    if old == new:
        log("nothing to fix.")
        return
    show_diff(old, new)
    if dry_run:
        return

    # Read the file again, in case it was edited while Claude was working.
    text = read(tex)
    if old not in text:
        die(f"Sol. {problem} changed while Claude was working; nothing changed")
    tex.write_bytes(text.replace(old, new, 1).encode("utf-8"))
    log(f"updated {tex_name}")


if __name__ == "__main__":
    main()
