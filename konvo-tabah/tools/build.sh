#!/usr/bin/env bash
# Rebuild index.html from the EDL and apply the colour grade (HyperFrames media-treatment).
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tools/build.py
GRADE='{"intensity":1,"adjust":{"contrast":0.12,"highlights":-0.15,"shadows":0.05,"blacks":-0.05,"temperature":0.12,"saturation":-0.15,"vibrance":0.08},"wheels":{"shadows":{"hue":195,"amount":0.12,"level":-0.02},"highlights":{"hue":38,"amount":0.1,"level":0}},"curves":{"master":[[0,0.04],[0.25,0.2],[0.75,0.8],[1,0.97]]},"secondaries":[{"key":{"hue":{"center":265,"range":35,"softness":20},"saturation":{"min":0.15,"max":1,"softness":0.1},"luma":{"min":0.05,"max":0.95,"softness":0.1}},"correction":{"hueShift":-12,"saturation":-0.25}},{"key":{"hue":{"center":25,"range":20,"softness":15},"saturation":{"min":0.1,"max":0.8,"softness":0.1},"luma":{"min":0.15,"max":0.9,"softness":0.1}},"correction":{"saturation":0.08,"luma":0.03}}],"details":{"vignette":0.28,"vignetteFeather":0.7,"grain":0.14,"grainSize":0.22}}'
BG='{"intensity":1,"adjust":{"contrast":0.12,"highlights":-0.15,"shadows":0.05,"blacks":-0.05,"temperature":0.12,"saturation":-0.15,"vibrance":0.08,"exposure":-0.45},"wheels":{"shadows":{"hue":195,"amount":0.12,"level":-0.02},"highlights":{"hue":38,"amount":0.1,"level":0}},"curves":{"master":[[0,0.04],[0.25,0.2],[0.75,0.8],[1,0.97]]},"secondaries":[{"key":{"hue":{"center":265,"range":35,"softness":20},"saturation":{"min":0.15,"max":1,"softness":0.1},"luma":{"min":0.05,"max":0.95,"softness":0.1}},"correction":{"hueShift":-12,"saturation":-0.25}},{"key":{"hue":{"center":25,"range":20,"softness":15},"saturation":{"min":0.1,"max":0.8,"softness":0.1},"luma":{"min":0.15,"max":0.9,"softness":0.1}},"correction":{"saturation":0.08,"luma":0.03}}],"details":{"vignette":0.4,"grain":0.14,"grainSize":0.22},"effects":{"blur":0.7}}'
npx hyperframes media-treatment --selector "video.footage" --grading "$GRADE" --apply --json >/dev/null
npx hyperframes media-treatment --selector ".photo img" --grading "$GRADE" --apply --json >/dev/null
npx hyperframes media-treatment --selector "img.card-bg" --grading "$BG" --apply --json >/dev/null
echo "graded"
