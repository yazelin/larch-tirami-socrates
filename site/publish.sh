#!/usr/bin/env bash
# 組站並把 dist/ 推到 gh-pages 分支（檢查不過就停）
set -euo pipefail; cd "$(dirname "$0")/.."
python3 site/build.py
git fetch -q origin gh-pages 2>/dev/null || true
export GIT_INDEX_FILE="$(mktemp -u)"; trap 'rm -f "$GIT_INDEX_FILE"' EXIT
git --work-tree=dist add -f -A .
P=$(git rev-parse -q --verify origin/gh-pages || true)
C=$(git commit-tree "$(git write-tree)" ${P:+-p "$P"} -m "公開站：$(git rev-parse --short HEAD)")
git push origin "$C:refs/heads/gh-pages"
