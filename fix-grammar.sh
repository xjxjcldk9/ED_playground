#!/bin/bash
# Fix the English grammar of one solution with Claude, leaving the math alone.
#   ./fix-grammar.sh 1.62       -> fix chapter 1, Sol. 62 in place and show the diff
#   ./fix-grammar.sh -n 1.62    -> only show the diff, change nothing
# Save the file in your editor first. Nothing is written if Claude altered any math.

usage() { echo "usage: $0 [-n] CHAPTER.PROBLEM   (for example: $0 1.62)" >&2; exit 2; }
die() { echo "fix-grammar: $*" >&2; exit 1; }

dry_run=
[ "$1" = "-n" ] && { dry_run=1; shift; }
[ $# -eq 1 ] && [[ $1 =~ ^([0-9]+)\.([0-9]+)$ ]] || usage
chapter=$(printf '%02d' "$((10#${BASH_REMATCH[1]}))")
export SOL="${BASH_REMATCH[2]}"

cd "$(dirname "$0")" || exit 1
. .githooks/find-claude.sh

tex=$(ls latex/chapters/ch"$chapter"_*.tex 2>/dev/null | head -n 1)
[ -n "$tex" ] || die "no file for chapter $chapter"
claude_bin=$(find_claude)
[ -n "$claude_bin" ] || die "Claude Code CLI not found"

tmp=$(mktemp -d) || exit 1
trap 'rm -rf "$tmp"' EXIT

# The solution runs from its heading to the next heading or the end of the file.
perl -0777 -ne '
  print $1 if /(^\\subsection\*\{Sol\. \Q$ENV{SOL}\E\}.*?)(?=\s*(?:^\\(?:sub)?section\b|\z))/ms
' "$tex" > "$tmp/old"
[ -s "$tmp/old" ] || die "Sol. $SOL not found in $tex"

prompt=$(cat <<'EOF'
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
Reply with the complete corrected LaTeX only: no explanation, no code fence.
EOF
)

echo "fix-grammar: Claude is checking Sol. $SOL in $tex ..." >&2
"$claude_bin" -p --tools "" -- "$prompt" < "$tmp/old" > "$tmp/reply" ||
  { cat "$tmp/reply" >&2; die "Claude failed; nothing changed"; }

# Drop CRs, a code fence if there is one, and surrounding blank lines.
perl -0777 -pe 's/\r//g; s/\A\s*```\w*\n//; s/\n?```\s*\z//; s/\A\s+//; s/\s+\z//' \
  "$tmp/reply" > "$tmp/new"

# Refuse the reply if the heading or any formula differs (ignoring whitespace
# and punctuation at the end of a formula).
skeleton() {
  perl -0777 -ne '
    print /\A(.*)/, "\n";
    while (/(\\\[.*?\\\]|\\\(.*?\\\)|\\begin\{(equation|align|gather)(\*?)\}.*?\\end\{\2\3\}|(?<!\\)\$.*?(?<!\\)\$)/gs) {
      my $m = $1; $m =~ s/\s+//g; $m =~ s/[.,;]+(?=(?:\\\]|\\\)|\$|\\end\{\w+\*?\})\z)//;
      print "$m\n";
    }' "$1"
}
skeleton "$tmp/old" > "$tmp/old.math"
skeleton "$tmp/new" > "$tmp/new.math"
if ! diff "$tmp/old.math" "$tmp/new.math" >&2; then
  die "Claude's reply changed the math (above); nothing changed. Try again."
fi

if cmp -s "$tmp/old" "$tmp/new"; then
  echo "fix-grammar: nothing to fix." >&2
  exit 0
fi
git --no-pager diff --no-index --word-diff=color -- "$tmp/old" "$tmp/new" | tail -n +5
[ -z "$dry_run" ] || exit 0

# Replace the solution, unless it was edited while Claude was working.
perl -0777 -e '
  my ($tex, $old, $new) = map { open my $f, "<", $_ or die "$_: $!\n"; scalar <$f> } @ARGV;
  my $at = index $tex, $old;
  exit 1 if $at < 0;
  substr($tex, $at, length $old) = $new;
  open my $out, ">", $ARGV[0] or die "$ARGV[0]: $!\n";
  print $out $tex; close $out or die "$!\n";
' "$tex" "$tmp/old" "$tmp/new" || die "Sol. $SOL changed while Claude was working; nothing changed"
echo "fix-grammar: updated $tex" >&2
