#!/usr/bin/env bash
# Prints resume/index.html to the PDF the site links to.
set -euo pipefail
cd "$(dirname "$0")/.."
chrome=${CHROME:-$(command -v google-chrome || echo /run/host/opt/google/chrome/chrome)}
profile=$(mktemp -d); trap 'rm -rf "$profile"' EXIT
"$chrome" --headless=new --no-sandbox --disable-gpu --user-data-dir="$profile" --no-pdf-header-footer --virtual-time-budget=3000 \
  --print-to-pdf="$PWD/public/about/ethan-leones-resume.pdf" "file://$PWD/resume/index.html" 2>/dev/null
echo "Wrote public/about/ethan-leones-resume.pdf"
