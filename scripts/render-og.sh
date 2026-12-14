#!/usr/bin/env bash
# Renders docs/assets/og/og.html to docs/assets/og/og.png (1200x630) with headless Chrome.
# docs/assets/og/og.html 을 헤드리스 Chrome 으로 og.png(1200x630)로 렌더링한다.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
og="$root/docs/assets/og"
chrome="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
"$chrome" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 \
  --window-size=1200,630 --screenshot="$og/og.png" "file://$og/og.html" 2>/dev/null
file "$og/og.png"
