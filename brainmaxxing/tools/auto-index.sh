#!/bin/bash
# auto-index.sh — regenerate the root brain index from the files in the vault.
# Groups notes by top-level directory and emits bare wikilinks (no descriptions).
# Usage: sh /home/hermes/brain/tools/auto-index.sh [brain-dir]
set -eu

BRAIN_DIR="${1:-${BRAIN_DIR:-/home/hermes/brain}}"
INDEX="$BRAIN_DIR/index.md"

[ -d "$BRAIN_DIR" ] || exit 0
[ -f "$INDEX" ] || exit 0

# Every note except the root index itself (relative path without .md)
disk=$(cd "$BRAIN_DIR" && find . -name '*.md' -type f ! -path './index.md' \
    | sed 's|^\./||; s|\.md$||' | sort)

# Wikilinks already listed in the index (handles multiple links per line)
indexed=$(grep -o '\[\[[^]]*\]\]' "$INDEX" | sed 's/^\[\[//; s/\]\]$//' | sort)

[ "$disk" = "$indexed" ] && exit 0

dirs=$(printf '%s\n' "$disk" | grep '/' | cut -d/ -f1 | sort -u || true)
standalone=$(printf '%s\n' "$disk" | grep -v '/' || true)

tmp=$(mktemp)
{
  echo "# Brain"
  for section in $dirs; do
    files=$(printf '%s\n' "$disk" | awk -F/ -v s="$section" '
      $0 == s || $1 == s { print }' || true)
    [ -z "$files" ] && continue
    header=$(printf '%s' "$section" | sed 's/^./\U&/')
    printf '\n## %s\n' "$header"
    printf '%s\n' "$files" | while IFS= read -r f; do
      [ -n "$f" ] && echo "- [[$f]]"
    done
  done
  # standalone notes that are not the index file of a directory
  other=$(printf '%s\n' "$standalone" | while IFS= read -r f; do
    [ -z "$f" ] && continue
    case " $(echo $dirs | tr '\n' ' ') " in *" $f "*) ;; *) echo "$f" ;; esac
  done)
  if [ -n "$other" ]; then
    printf '\n## Other\n'
    printf '%s\n' "$other" | while IFS= read -r f; do
      [ -n "$f" ] && echo "- [[$f]]"
    done
  fi
  echo
} > "$tmp"
mv "$tmp" "$INDEX"
echo "auto-index: rebuilt $INDEX"
