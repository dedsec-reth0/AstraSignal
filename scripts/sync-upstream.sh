#!/bin/sh
# Получает изменения официальных репозиториев Signal. Ничего не сливает и не пушит.
# Слияние выполняется вручную: git merge upstream/main в ветке astra-signal-*.
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
for p in ios android; do
  echo "== $p"
  git -C "$ROOT/$p" fetch upstream
  git -C "$ROOT/$p" log --oneline -1 upstream/main
  echo "новых коммитов upstream, не слитых в $(git -C "$ROOT/$p" branch --show-current): $(git -C "$ROOT/$p" rev-list --count HEAD..upstream/main)"
done
