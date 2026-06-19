#!/usr/bin/env bash
REPO="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$REPO/skills"
DST="$HOME/.claude/skills"

mkdir -p "$DST"

for skill in "$SRC"/*/; do
  name="$(basename "$skill")"
  if [ -d "$DST/$name" ]; then
    echo "skip: $name (zaten var)"
  else
    cp -r "$skill" "$DST/$name"
    echo "copied: $name"
  fi
done
