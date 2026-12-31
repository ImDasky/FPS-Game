#!/usr/bin/env bash
# Run from the repository root. Only a disposable local origin is used.
set -euo pipefail
d=$(mktemp -d)
trap 'rm -rf -- "$d"' EXIT
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR
base=production/map001/integration
mkdir -p "$d/collaboration/studio" "$d/work/map001/production/manifest"
cp collaboration/claims.py "$d/collaboration/"
cp collaboration/studio/board.py "$d/collaboration/studio/"
cp work/map001/production/manifest/{index,[A-S]}.json "$d/work/map001/production/manifest/"
cd "$d"
git init -q -b "$base"
git config user.name Test
git config user.email test@example.invalid
git add .
git commit -qm base
echo remote.git >>.git/info/exclude
git init --bare -q remote.git
git remote add origin "$d/remote.git"
git push -q origin HEAD
board() { python3 -B collaboration/studio/board.py "$@"; }
reject() {
  local reason=$1
  shift
  if "$@" >.git/check-output 2>&1; then echo "Unexpected success"; exit 1; fi
  grep -F "$reason" .git/check-output
}
board
git switch -qc agent/one/mortar
reject 'unknown Map' board --claim Z-INVALID
board --claim A-WALL-001 --path work/shared/test
git switch -qc agent/two/second
reject overlaps board --claim a-wall-001
reject overlaps board --claim A-WALL-002 --path Work/Shared
board --claim A-WALL-002
mkdir -p work/two/second
touch work/two/second/HANDOFF.md
python3 collaboration/claims.py check --base "origin/$base"
touch work/rogue
reject 'Outside reservation' python3 collaboration/claims.py check --base "origin/$base"
python3 collaboration/claims.py release
git --git-dir=remote.git show agent-reservations:claims.json | python3 -c 'import sys,json; assert list(json.load(sys.stdin)) == ["agent/one/mortar"]'
echo 'PASS'
