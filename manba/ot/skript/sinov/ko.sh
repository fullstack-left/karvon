#!/bin/bash
# ko.sh ustun kadr ... -> /tmp/ot_sinov/k.png ; YANGI=1 bo'lsa qayta import qiladi
D=$(dirname "$(readlink -f "$0")"); G=${GODOT:-/home/claude/godot/Godot_v4.7.2-stable_linux.x86_64}; C=$1; shift; S=/tmp/ot_sinov; O=$D/../..; mkdir -p $S/m $S/o
cp "$D/ko.gd" "$D/kam.json" $S/
if [ -n "$YANGI" ]; then cp $O/*.glb $O/ot_*.png $O/anjom*.png $S/m/; cp /home/claude/karvon/game/assets/tuya/tuya.glb $S/m/; for q in harakatlar karvonboshi qaroqchi bahrom; do cp /home/claude/karvon/game/assets/odam/$q.glb $S/o/; cp /home/claude/karvon/game/assets/odam/$q.png $S/o/ 2>/dev/null; done; timeout 300 $G --headless --path $S --import > $S/imp.log 2>&1; sed -i -z 's/_subresources={[^\n]*}\n/_subresources={"nodes": {"PATH:AnimationPlayer": {"optimizer\/enabled": false}}}\n/' $S/m/ot.glb.import; timeout 300 $G --headless --path $S --import >> $S/imp.log 2>&1; grep -E "ERROR|SCRIPT" $S/imp.log | grep -v -i "alsa\|vsync\|audio" | head; fi
rm -f $S/k_*.png
timeout 400 xvfb-run -a -s "-screen 0 1280x720x24" $G --path $S --rendering-driver opengl3 --rendering-method gl_compatibility -s ko.gd -- $S/k "$@" > $S/k.log 2>&1
grep -E "SCRIPT ERROR|Parse Error|ERROR:" $S/k.log | grep -v -i "alsa\|vsync\|audio" | head -5
python3 - $# $C ${KENG:-820} <<'P'
import sys
from PIL import Image
n,c,W=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); im=[Image.open(f'/tmp/ot_sinov/k_{v:02d}.png').convert('RGB') for v in range(n)]; r=-(-n//c)
im=[i.resize((W,int(i.height*W/i.width)),Image.LANCZOS) for i in im]; h=max(i.height for i in im)
o=Image.new('RGB',(W*c,h*r)); [o.paste(i,(W*(k%c),h*(k//c))) for k,i in enumerate(im)]; o.save('/tmp/ot_sinov/k.png')
P
