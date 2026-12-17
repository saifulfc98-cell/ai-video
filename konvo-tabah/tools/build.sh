#!/usr/bin/env bash
# Rebuild index.html from the EDL and apply the colour grade (HyperFrames media-treatment).
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tools/build.py
GRADE='{"preset":"muted-editorial","intensity":0.55,"adjust":{"temperature":0.18,"tint":0.05,"contrast":0.08,"shadows":0.08,"saturation":-0.12},"details":{"vignette":0.18,"grain":0.1,"grainSize":0.2}}'
BG='{"preset":"muted-editorial","intensity":0.55,"adjust":{"exposure":-0.45,"temperature":0.18,"saturation":-0.2},"effects":{"blur":0.7},"details":{"vignette":0.35}}'
npx hyperframes media-treatment --selector "video.footage" --grading "$GRADE" --apply --json >/dev/null
npx hyperframes media-treatment --selector ".photo img" --grading "$GRADE" --apply --json >/dev/null
npx hyperframes media-treatment --selector "img.card-bg" --grading "$BG" --apply --json >/dev/null
echo "graded"
