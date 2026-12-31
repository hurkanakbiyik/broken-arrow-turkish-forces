#!/bin/bash
# all.sh <scratch> [models...]: full quality, three at a time; the gallery follows
S="$1"; shift; BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; M="$*"; [ -z "$M" ] && M=$(grep -oE '^@model\("\w+' models.py | cut -d'"' -f2)
printf '%s\n' $M | xargs -P 3 -I{} bash -c '"'"$BL"'" -b --factory-startup -P run.py -- {} "'"$S"'/m3d/{}" > "'"$S"'/m3d_{}.log" 2>&1; grep -hE "DONE|Error|line [0-9]+, in" "'"$S"'/m3d_{}.log" | cut -c1-60; python gallery.py "'"$S"'" > /dev/null 2>&1'
