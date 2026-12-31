#!/bin/bash
# draft.sh <scratch> <out png> model...   three Blender runs at a time, then one contact sheet
S="$1"; O="$2"; shift 2; BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
printf '%s\n' "$@" | xargs -P 3 -I{} bash -c '"'"$BL"'" -b --factory-startup -P run.py -- {} "'"$S"'/m3d/{}" draft > "'"$S"'/m3d_{}.log" 2>&1; grep -hE "DONE|Error|line [0-9]+, in" "'"$S"'/m3d_{}.log" | tail -4'
python - "$S" "$O" "$@" <<'P'
from PIL import Image
import sys; S,O,*M=sys.argv[1:]; s=Image.new('RGB',(4*480,len(M)*325),(70,74,80))
for r,m in enumerate(M):
    for c,k in enumerate(('full','v0','v1','side')):
        try: im=Image.open(f'{S}/m3d/{m}/{m}_{k}.png').convert('RGBA')
        except Exception: continue
        im.thumbnail((478,322)); s.paste(im,(c*480,r*325),im)
s.save(O)
P
python gallery.py "$S"
