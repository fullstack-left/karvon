#!/bin/bash
# es.sh ustun kadr ... -> /tmp/es/k.png ; YANGI=1 qayta import qiladi; KENG = bitta katak balandligi (piksel)
D=$(dirname "$(readlink -f "$0")"); G=${GODOT:-/home/claude/godot/Godot_v4.7.2-stable_linux.x86_64}; C=$1; shift; S=/tmp/es; A=/home/claude/sanat; mkdir -p $S/m $S/o; cp $D/es.gd $D/es.json $S/
if [ -n "$YANGI" ]; then
 for f in $A/eshak/*.glb $A/eshak/eshak*.png $A/arava/*.glb $A/arava/arava.png $A/ot/ot.glb $A/ot/ot_*.png $A/ot/anjom.glb $A/ot/anjom.png; do [ -f $f ] && cp -u $f $S/m/; done; cp -u /home/claude/karvon/game/assets/tuya/{tuya.glb,tuya_oddiy.png,yuk.glb,yuk.png} $S/m/
 for q in harakatlar karvonboshi dehqon; do cp -u /home/claude/karvon/game/assets/odam/$q.glb $S/o/; cp -u /home/claude/karvon/game/assets/odam/$q.png $S/o/ 2>/dev/null; done
 timeout 300 $G --headless --path $S --import > $S/imp.log 2>&1; for m in ot eshak; do sed -i -z 's/_subresources={[^\n]*}\n/_subresources={"nodes": {"PATH:AnimationPlayer": {"optimizer\/enabled": false}}}\n/' $S/m/$m.glb.import; done; timeout 300 $G --headless --path $S --import >> $S/imp.log 2>&1; grep -E "ERROR|SCRIPT" $S/imp.log | grep -v -i "alsa\|vsync\|audio" | head; fi
[ $# = 0 ] && exit; rm -f $S/k_*.png
timeout 500 xvfb-run -a -s "-screen 0 1280x720x24" $G --path $S --rendering-driver opengl3 --rendering-method gl_compatibility -s es.gd -- $S/k "$@" > $S/k.log 2>&1
grep -E "SCRIPT ERROR|Parse Error|ERROR:" $S/k.log | grep -v -i "alsa\|vsync\|audio" | head -5
python3 - $# $C ${KENG:-420} <<'P'
import sys
from PIL import Image
n,c,H=map(int,sys.argv[1:4]); im=[Image.open(f'/tmp/es/k_{v:02d}.png').convert('RGB') for v in range(n)]; im=[i.resize((int(i.width*H/i.height),H),Image.LANCZOS) for i in im]
rows=[im[i:i+c] for i in range(0,n,c)]; W=max(sum(i.width for i in r) for r in rows); o=Image.new('RGB',(W,H*len(rows)),(40,40,40))
for y,r in enumerate(rows):
    x=0
    for i in r: o.paste(i,(x,H*y)); x+=i.width
o.save('/tmp/es/k.jpg',quality=88); print(o.size)
P
