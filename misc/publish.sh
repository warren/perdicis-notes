#!/usr/bin/env bash
# Restage #publish notes from the Obsidian vault into content/, commit, and push to v4.
# Pushing to v4 triggers .github/workflows/deploy.yml, which builds Quartz and deploys GitHub Pages.
#
# Usage: misc/publish.sh [--dry-run]
#   --dry-run  restage and show what changed, but don't commit or push.
# Vault/repo paths come from PERDICIS_VAULT_PATH / PERDICIS_REPO_PATH, else misc/paths.py.
set -euo pipefail
cd "$(dirname "$0")/.."

# Start from a clean content/ (a previous dry run or failed run may have left changes).
git checkout -q -- content && git clean -fdq content
git checkout -q v4
# --no-fork-point: never silently drop local commits the remote doesn't have yet.
git fetch -q origin v4
git rebase -q --no-fork-point FETCH_HEAD

# Drop all notes (not images) so unpublished notes disappear; index.md is hand-written and restored.
find content -maxdepth 1 -name '*.md' ! -name index.md -delete
python3 misc/get_notes.py | grep -E -v '^(PUBLISH|SKIPPED) '
git checkout -q -- content/index.md

git add -A content
if git diff --cached --quiet; then
  echo "Nothing changed; site is already up to date."
  exit 0
fi
echo "=== Changes to publish ==="
git diff --cached --stat
if [[ "${1:-}" == "--dry-run" ]]; then
  git reset -q content && git checkout -q -- content && git clean -fdq content
  echo "(dry run: not committed; content/ restored)"
  exit 0
fi
git commit -q -m "Quartz sync: $(date '+%b %-d, %Y, %-I:%M %p')"
git push origin v4
echo "Pushed. Deploy: https://github.com/warren/perdicis-notes/actions"
