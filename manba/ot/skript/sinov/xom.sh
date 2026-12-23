#!/bin/bash
# xom.sh kirish.npz ko'rinishlar... -> /tmp/ot_sinov/x.png (varaq)
D=$(dirname "$(readlink -f "$0")"); G=${GODOT:-/home/claude/godot/Godot_v4.7.2-stable_linux.x86_64}; I=$1; shift
python3 "$D/xom.py" "$I" /tmp/ot_sinov/x.bin ${KV:-v} ${KF:-f}; cp "$D/xom.gd" /tmp/ot_sinov/
rm -f /tmp/ot_sinov/x_*.png
timeout 200 xvfb-run -a -s "-screen 0 1280x720x24" $G --path /tmp/ot_sinov --rendering-driver opengl3 --rendering-method gl_compatibility -s xom.gd -- /tmp/ot_sinov/x.bin /tmp/ot_sinov/x "$@" > /tmp/ot_sinov/x.log 2>&1
grep -E "SCRIPT ERROR|Parse Error" /tmp/ot_sinov/x.log
python3 - "$@" <<'P'
import sys
from PIL import Image
im=[Image.open(f'/tmp/ot_sinov/x_{v}.png').convert('RGB') for v in sys.argv[1:]]; n=len(im); c=min(n,3) if n!=4 else 2; r=-(-n//c)
o=Image.new('RGB',(820*c,720*r)); [o.paste(i,(820*(k%c),720*(k//c))) for k,i in enumerate(im)]; o.save('/tmp/ot_sinov/x.png')
P
