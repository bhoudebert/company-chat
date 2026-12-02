#!/bin/sh
# The quality gate of each component of this repository, whole or for what a branch changed.
#
#   sh scripts/quality.sh                  every component
#   sh scripts/quality.sh --changed        the components this branch changed (the pre-push hook)
#   sh scripts/quality.sh --changed --base origin/main
#   sh scripts/quality.sh <component>...   some components: claude-bridge owui
#
# Each gate runs from the component's folder, with the tools of its own stack.

run_claude_bridge() { echo "==> claude-bridge (services/claude-bridge)"; (cd "services/claude-bridge" && uv run ruff check . && uv run ruff format --check . && uv run pytest); }
run_owui() { echo "==> owui (owui)"; (cd "owui" && uv run ruff check . && uv run ruff format --check . && uv run pytest); }

path_of() {
  case "$1" in
    claude-bridge) echo "services/claude-bridge" ;;
    owui) echo "owui" ;;
    *) echo "unknown component: $1" >&2; return 1 ;;
  esac
}

usage() { sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'; }

mode=all
base=
selected=
while [ $# -gt 0 ]; do
  case "$1" in
    --changed) mode=changed ;;
    --base) shift; base="$1" ;;
    -h|--help) usage; exit 0 ;;
    *) selected="$selected $1" ;;
  esac
  shift
done

cd "$(git rev-parse --show-toplevel)" || exit 1

if [ -z "$selected" ]; then
  if [ "$mode" = changed ]; then
    [ -n "$base" ] || base=$(git merge-base HEAD '@{upstream}' 2>/dev/null || git merge-base HEAD origin/main 2>/dev/null || true)
    if [ -n "$base" ]; then
      # Commits of the branch, then what is staged, modified or new.
      files=$( { git diff --name-only "$base" HEAD; git diff --name-only HEAD; git ls-files --others --exclude-standard; } 2>/dev/null )
    else
      echo "quality: no base to compare with: running every component" >&2
      files=ALL
    fi
    for name in claude-bridge owui; do
      dir=$(path_of "$name")
      if [ "$files" = ALL ] || echo "$files" | grep -q "^$dir/"; then selected="$selected $name"; fi
    done
    [ -n "$selected" ] || { echo "quality: no component changed, nothing to run"; exit 0; }
  else
    selected="claude-bridge owui"
  fi
fi

status=0
for name in $selected; do
  path_of "$name" >/dev/null || exit 2
  case "$name" in
    claude-bridge) run_claude_bridge || status=1 ;;
    owui) run_owui || status=1 ;;
  esac
done
exit "$status"
