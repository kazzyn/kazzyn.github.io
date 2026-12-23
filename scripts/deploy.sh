#!/usr/bin/env bash
# Builds the site and pushes dist/ to the gh-pages branch, which GitHub Pages serves.
set -euo pipefail
cd "$(dirname "$0")/.."
VITE_SITE_URL=https://noicetiful.github.io npm run build
touch dist/.nojekyll
git fetch -q origin gh-pages
export GIT_INDEX_FILE="$(git rev-parse --absolute-git-dir)/deploy-index" # leaves your own staged files alone
trap 'rm -f "$GIT_INDEX_FILE"' EXIT
rm -f "$GIT_INDEX_FILE"
git --work-tree=dist add -A -f .
commit=$(git commit-tree "$(git write-tree)" -p FETCH_HEAD -m "Site built from $(git rev-parse --short HEAD)")
git push -q origin "$commit:refs/heads/gh-pages"
echo "Pushed. https://noicetiful.github.io updates in about a minute."
