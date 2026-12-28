#!/usr/bin/env bash
# wasm version of the game with pygbag.
# output in build/web/
set -euo pipefail

cd "$(dirname "$0")"

STAGE="webapp"
rm -rf "$STAGE" build/web
mkdir -p "$STAGE"

# only ship what the game needs
cp main.py "$STAGE"/
cp -r games assets "$STAGE"/
find "$STAGE" -name '__pycache__' -type d -prune -exec rm -rf {} +

# pygbag packs the folder containing main.py
pygbag "$STAGE/main.py"

echo
echo "Done! Serve locally with:  cd build/web && python -m http.server 8000"
echo "Then open http://localhost:8000 (click the canvas to give it keyboard focus)."
