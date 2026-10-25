#!/usr/bin/env bash
# Package every skill as <skill-name>.zip (root folder = skill folder) for upload to claude.ai.
# Usage: scripts/package_skills.sh [output-dir]   (default: dist)
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${1:-dist}"
case "$OUT" in /*) ;; *) OUT="$ROOT/$OUT" ;; esac
mkdir -p "$OUT"

count=0
for skill_md in "$ROOT"/plugins/*/skills/*/SKILL.md; do
  [ -f "$skill_md" ] || continue
  skill_dir="$(dirname "$skill_md")"
  name="$(basename "$skill_dir")"
  rm -f "$OUT/$name.zip"
  (cd "$(dirname "$skill_dir")" && zip -qr "$OUT/$name.zip" "$name" -x '*.DS_Store')
  echo "Packaged $name -> $OUT/$name.zip"
  count=$((count + 1))
done

if [ "$count" -eq 0 ]; then
  echo "No skills found under plugins/*/skills/*/SKILL.md" >&2
  exit 1
fi
