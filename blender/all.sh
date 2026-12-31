#!/bin/bash
# all.sh <work dir> <python packages with etcpak> [models...]: bakes and exports at full quality, JOBS models at a time (default 2, each waits until 7 GB of memory are free), then compresses the textures into <work dir>/game
S="$1"; export PYTHONPATH="$2"; shift 2; export S BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; M="$*"; [ -z "$M" ] && M=$(grep -oE '^@model\("\w+' models.py | cut -d'"' -f2); mkdir -p "$S/m3d" "$S/game"
one() { m=$1; for i in $(seq 30); do f=$(awk '/MemFree/{print int($2/1048576)}' /proc/meminfo); [ "$f" -ge 7 ] && break; sleep 5; done; "$BL" -b --factory-startup -P run.py -- $m "$S/m3d/$m" > "$S/m3d/$m.log" 2>&1; grep -hE "DONE|Error|line [0-9]+, in" "$S/m3d/$m.log" | grep -oE "^DONE \w+|'fam.*|.*Error.*|.*line .*" | tr '\n' ' '; echo; python fat.py "$S/m3d" "$S/game" $m && cp "$S/m3d/$m"/tr_$m*.fam "$S/m3d/$m"/tr_$m*.mat.json "$S/game/"; }
export -f one; printf '%s\n' $M | xargs -P ${JOBS:-2} -I{} bash -c 'one {}'
