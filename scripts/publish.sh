#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/build.py
if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "This folder is not a Git repository. Copy its contents into your cloned sundayawine.github.io repository first." >&2
  exit 1
fi
git add -A
if git diff --cached --quiet; then
  echo "No changes to publish."
  exit 0
fi
git commit -m "${1:-Update research portfolio}"
git push origin HEAD
printf '\nPublished to GitHub. Visit https://sundayawine.github.io/ after deployment.\n'
