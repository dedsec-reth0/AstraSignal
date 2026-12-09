#!/bin/sh
# Fetches changes from the official Signal repositories. Does not merge or push anything.
# Merging is done manually: git merge upstream/main on the astra-signal-* branch.
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
for p in ios android; do
  echo "== $p"
  git -C "$ROOT/$p" fetch upstream
  git -C "$ROOT/$p" log --oneline -1 upstream/main
  echo "new upstream commits not merged into $(git -C "$ROOT/$p" branch --show-current): $(git -C "$ROOT/$p" rev-list --count HEAD..upstream/main)"
done
