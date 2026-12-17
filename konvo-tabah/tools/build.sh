#!/usr/bin/env bash
# Rebuild index.html from the EDL and apply the colour grades (HyperFrames media-treatment).
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tools/build.py
COL='{"intensity":1,"adjust":{"contrast":0.14,"highlights":-0.12,"shadows":0.0,"blacks":-0.12,"temperature":0.08,"saturation":-0.06,"vibrance":0.04},"wheels":{"shadows":{"hue":195,"amount":0.14,"level":-0.03},"highlights":{"hue":36,"amount":0.1,"level":0}},"curves":{"master":[[0,0.02],[0.25,0.18],[0.75,0.82],[1,0.98]]},"secondaries":[{"key":{"hue":{"center":265,"range":35,"softness":20},"saturation":{"min":0.15,"max":1,"softness":0.1},"luma":{"min":0.05,"max":0.95,"softness":0.1}},"correction":{"hueShift":-10,"saturation":-0.15}},{"key":{"hue":{"center":25,"range":20,"softness":15},"saturation":{"min":0.1,"max":0.8,"softness":0.1},"luma":{"min":0.15,"max":0.9,"softness":0.1}},"correction":{"saturation":0.1,"luma":0.03}}],"details":{"vignette":0.3,"vignetteFeather":0.7,"grain":0.12,"grainSize":0.22}}'
BW='{"intensity":1,"adjust":{"saturation":-1,"contrast":0.3,"highlights":-0.1,"blacks":-0.15,"shadows":-0.05},"curves":{"master":[[0,0.02],[0.25,0.15],[0.75,0.85],[1,0.98]]},"details":{"vignette":0.35,"vignetteFeather":0.7,"grain":0.2,"grainSize":0.25}}'
HF="${HF:-npx hyperframes}"
$HF media-treatment --selector "video.col" --grading "$COL" --apply --json >/dev/null
$HF media-treatment --selector "video.bw" --grading "$BW" --apply --json >/dev/null
$HF media-treatment --selector "img.still" --grading "$COL" --apply --json >/dev/null
echo "graded"
