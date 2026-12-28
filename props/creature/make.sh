#!/bin/bash
# One command from numbers to a checked game model: make.sh dusk_wolf OUT_DIR [TRIANGLES]
# STAGE=model builds only the GLB (safe to run for several characters at once); STAGE=view only takes Godot pictures.
cd "$(dirname "$0")" || exit 1; O="$2"; mkdir -p "$O"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; set -o pipefail
G="/c/Users/PC/Desktop/Godot_v4.8-stable_win64.exe/Godot_v4.8-stable_win64_console.exe"; s=$(date +%s)
if [ "$STAGE" != view ]; then
MODE=$(python -c "import sys; sys.path.insert(0,'.'); from load import design; print(getattr(design(sys.argv[1]),'BUILD_MODE','sdf'))" "$1")
if [ "$MODE" = "mesh" ]; then
python mesh_build.py $1 "$O" && "$B" -b --factory-startup --python-exit-code 1 -P rig.py -- "$O" 2>&1 | grep -E "FEET|RIG|Error|line" || exit 1
else
python sculpt.py $1 "$O" && timeout 240 "$B" -b --factory-startup --python-exit-code 1 -P retopo.py -- "$O" ${3:-11000} 2>&1 | grep -E "LIGHT|OPEN|FLOW|Quadri|Error|line" \
 && python finish.py $1 "$O" && "$B" -b --factory-startup --python-exit-code 1 -P rig.py -- "$O" 2>&1 | grep -E "FEET|RIG|Error|line" || exit 1
fi
echo "MODEL $(( $(date +%s)-s ))s"; fi
[ "$STAGE" = model ] && exit 0
N=$(python -c "import json,sys;print(json.load(open(sys.argv[1]))['name'])" "$O/rig.json")
cp "$O/$N.glb" ../viewer/ && cd ../viewer && "$G" --headless --path . --import 2>&1 | grep -iE "error" ; mkdir -p "$O/shots"
"$G" --path . --script res://creature.gd -- $N "$O/shots" 2>&1 | grep -iE "VIEW|error|at:"; cd "$O/shots"
magick montage $(for i in hero front side back face blink walk run run2 bite swipe strike howl roar attack spell death hurt; do [ -f $i.png ] && echo $i.png; done) -tile 4x -geometry 430x430+3+3 ../sheet.jpg; echo "ALL $(( $(date +%s)-s ))s"
