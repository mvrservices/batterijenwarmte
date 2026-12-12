#!/usr/bin/env bash
# Bouwt de site uit de bron-tak en zet het resultaat op de main-tak (GitHub Pages).
# Gebruik: ./publiceer.sh "commitbericht"
set -euo pipefail
BERICHT="${1:-Site bijgewerkt}"
HIER="$(cd "$(dirname "$0")" && pwd)"
UIT="$(mktemp -d)"
python3 "$HIER/bouw/build.py" "$HIER/batterijenwarmte/pages" "$UIT"
MAIN="$(mktemp -d)"
git -C "$HIER" fetch -q origin main
git -C "$HIER" worktree add -q --detach "$MAIN" FETCH_HEAD
cp -r "$UIT"/. "$MAIN"/
git -C "$MAIN" add -A
if git -C "$MAIN" diff --cached --quiet; then echo "Geen wijzigingen op de site."; else
  git -C "$MAIN" -c user.name="Claude" -c user.email="noreply@anthropic.com" commit -q -m "$BERICHT"
  git -C "$MAIN" -c push.negotiate=true push -q origin HEAD:main
  echo "Gepubliceerd op main."
fi
git -C "$HIER" worktree remove --force "$MAIN"
