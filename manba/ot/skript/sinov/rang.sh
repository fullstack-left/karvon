#!/bin/bash
# rang.sh [nusxa: - mid_ far_] rang:ko'rinish ... -> /tmp/ot_sinov/r.png
D=$(dirname "$(readlink -f "$0")"); G=${GODOT:-/home/claude/godot/Godot_v4.7.2-stable_linux.x86_64}; K=$1; shift
python3 "$D/rang.py" "$K"; cp "$D/rang.gd" "$D/kam.json" /tmp/ot_sinov/; A=(); for q in "$@"; do A+=("$D/../../ot_$q"); done; A=("${A[@]/:/.png:}")
rm -f /tmp/ot_sinov/r_*.png
timeout 200 xvfb-run -a -s "-screen 0 1280x720x24" $G --path /tmp/ot_sinov --rendering-driver opengl3 --rendering-method gl_compatibility -s rang.gd -- /tmp/ot_sinov/r.bin /tmp/ot_sinov/r "${A[@]}" > /tmp/ot_sinov/r.log 2>&1
grep -E "SCRIPT ERROR|Parse Error" /tmp/ot_sinov/r.log
python3 - $# <<'P'
import sys
from PIL import Image
n=int(sys.argv[1]); im=[Image.open(f'/tmp/ot_sinov/r_{v}.png').convert('RGB') for v in range(n)]; c=min(n,3) if n!=4 else 2; r=-(-n//c)
o=Image.new('RGB',(820*c,720*r)); [o.paste(i,(820*(k%c),720*(k//c))) for k,i in enumerate(im)]; o.save('/tmp/ot_sinov/r.png')
P
