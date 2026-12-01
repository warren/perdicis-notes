#!/usr/bin/env bash
# Restage #publish notes from the Obsidian vault into content/, commit, and push to v4.
# Pushing to v4 triggers .github/workflows/deploy.yml, which builds Quartz and deploys GitHub Pages.
#
# Usage: misc/publish.sh [--dry-run | --sync-only]
#   --dry-run    restage and show what changed, but don't commit or push.
#   --sync-only  just bring this clone up to date with GitHub (clean content/, fetch, rebase).
# Vault/repo paths come from PERDICIS_VAULT_PATH / PERDICIS_REPO_PATH, else misc/paths.py.
# Attachments come from PERDICIS_ATTACHMENTS_PATH (default: <vault>/Attachments).
set -euo pipefail
cd "$(dirname "$0")/.."

# Start from a clean content/ (a previous dry run or failed run may have left changes).
git checkout -q -- content && git clean -fdq content
git checkout -q v4
# --no-fork-point: never silently drop local commits the remote doesn't have yet.
git fetch -q origin v4
git rebase -q --no-fork-point FETCH_HEAD
[[ "${1:-}" == "--sync-only" ]] && exit 0

# Drop all notes (not images) so unpublished notes disappear; index.md is hand-written and restored.
find content -maxdepth 1 -name '*.md' ! -name index.md -delete
python3 misc/get_notes.py | grep -E -v '^(PUBLISH|SKIPPED) '
git checkout -q -- content/index.md

git add -A content
if git diff --cached --quiet; then
  changed=0
  echo "No changes since the last commit."
else
  changed=1
  echo "=== Changes to publish ==="
  git -c core.quotePath=false diff --cached --name-status --no-renames -- content |
    awk -F'\t' '{ sub(/^content\//, "", $2); l = ($1=="A") ? "new:    " : ($1=="D") ? "removed:" : "edited: "; print "  " l " " $2 }'
fi
if [[ "${1:-}" == "--dry-run" ]]; then
  git reset -q content && git checkout -q -- content && git clean -fdq content
  unpushed=$(git rev-list --count FETCH_HEAD..HEAD)
  [[ $unpushed -gt 0 ]] && echo "$unpushed earlier commit(s) not on GitHub yet; publishing would push them too."
  echo "(dry run: nothing committed or pushed)"
  exit 0
fi
[[ $changed -eq 1 ]] && git commit -q -m "Quartz sync: $(date '+%b %-d, %Y, %-I:%M %p')"
if [[ $(git rev-list --count FETCH_HEAD..HEAD) -eq 0 ]]; then
  echo "Site is already up to date."
  exit 0
fi
git push -q origin v4
echo "Pushed to v4. Deploy: https://github.com/warren/perdicis-notes/actions"
