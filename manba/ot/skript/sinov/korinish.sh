#!/bin/bash
# korinish.png varag'i: hamma kadr Godot'da (gl_compatibility). Avval YANGI=1 ko.sh bilan import qilingan bo'lsin.
D=$(dirname "$(readlink -f "$0")"); S=/tmp/ot_sinov; mkdir -p $S/v; rm -f $S/v/*
A=(yurish:.12:min:jiyron:yaqin:karvonboshi:boy chopish:.42:min:qora:yaqin:qaroqchi:oddiy turish:0:egar:oq:yaqin:-:boy
 turish:0:uch:jiyron turish:0:yon:jiyron turish:0:old:jiyron turish:0:orqa:jiyron turish:0:bosh:jiyron
 turish:0:uch:jiyron turish:0:uch:qora turish:0:uch:oq turish:0:uch:saman
 turish:0:min:saman:yaqin:-:oddiy turish:0:minyon:oq:yaqin:-:boy turish:0:bosh:saman:yaqin:-:boy turish:0:minyon:qora:yaqin:qaroqchi:oddiy turish:0:minold:jiyron:yaqin:karvonboshi:boy turish:0:oyoq_:jiyron:yaqin:karvonboshi:boy
 yurish:.0:yur:jiyron yurish:.125:yur:jiyron yurish:.25:yur:jiyron yurish:.375:yur:jiyron yelish:0:yur:saman yelish:.125:yur:saman yelish:.25:yur:saman yelish:.4:yur:saman
 chopish:0:yur:qora chopish:.133:yur:qora chopish:.267:yur:qora chopish:.4:yur:qora chopish:.6:yur:qora chopish:.8:yur:qora
 hurkish:.13:yur:oq hurkish:.27:yur:oq hurkish:.45:yur:oq turish:.0:yur:oq turish:.45:uchorqa:oq turish:.5:uch:oq
 turish:0:uch:jiyron:orta turish:0:uch:jiyron:uzoq yurish:.3:oyin:jiyron:yaqin:karvonboshi:boy yelish:.3:min:saman:yaqin:bahrom:oddiy)
KENG=300 $D/ko.sh 8 "${A[@]}"; for f in $S/k_*.png; do mv $f $S/v/a${f##*k}; done
TUYA=1 KENG=300 $D/ko.sh 2 turish:0:juft:oq:yaqin:-:boy turish:0:juftyon:saman; for f in $S/k_*.png; do mv $f $S/v/b${f##*k}; done
python3 $D/varaq.py
