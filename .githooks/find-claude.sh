# Sourced by the hooks in this folder.
# find_claude prints the path of the Claude Code CLI: PATH first, then the copy
# bundled with the VS Code extension (Windows or macOS). Prints nothing if absent.
find_claude() {
  if command -v claude >/dev/null 2>&1; then
    command -v claude
    return
  fi
  found=
  for c in "$HOME"/.vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude.exe \
           "$HOME"/.vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude; do
    [ -x "$c" ] && found="$c"   # glob is sorted, so the last match is the newest version
  done
  [ -n "$found" ] && echo "$found"
}
