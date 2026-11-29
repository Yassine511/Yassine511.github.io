#!/usr/bin/env bash
# Usage: tools/js/make-poster.sh <glb path from site root> <out.png> <width> <height> [fit]
# Needs the local server (python -m http.server 8640 from the site root) and Chrome.
set -e
CHROME="${CHROME:-/c/Program Files/Google/Chrome/Application/chrome.exe}"
SRC="$1"; OUT="$2"; W="${3:-1600}"; H="${4:-1000}"; FIT="${5:-0.78}"
"$CHROME" --headless=new --disable-gpu-sandbox --use-angle=swiftshader --enable-unsafe-swiftshader --hide-scrollbars \
  --default-background-color=00000000 --window-size="$W,$H" --virtual-time-budget=15000 \
  --screenshot="$OUT" "http://127.0.0.1:8640/tools/js/poster.html?src=$SRC&fit=$FIT"
