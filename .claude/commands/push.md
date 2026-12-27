---
description: Commit the current work and push it to master
---

Commit and push my current work in this repository.

1. Run `git status` and `git diff` to see what changed. If nothing changed, say so and stop.
2. Read the diff. If you notice a likely mistake in the math, mention it, but commit the work as I wrote it unless I said otherwise.
3. Stage the changed files and commit with a short message in the style of the existing history, such as "Add chapter 1 solution 58" or "Fix typo in inverse rotation in Sol. 14".
4. Run `git push`. The pre-push hook has Claude check the solutions and may block the push. If it does, show me the problems it reported and do not retry with `--no-verify` unless I ask.
5. Report the commit hash and whether the push succeeded.

$ARGUMENTS
