#!/bin/bash
# Hammasini noldan yig'ish. Kerak: numpy, scipy, scikit-image, Pillow bor python3 va bpy (Blender 5.3) bor python.
# Ishlatish: BPY=/yo'l/bpy-python ./hammasi.sh
set -e
cd "$(dirname "$0")"; BPY=${BPY:-/tmp/bv/bin/python}; mkdir -p /tmp/ot_ish
python3 1_haykal.py 1.0      # shakl: zich to'r
$BPY -I 2_tor.py             # yengil to'rlar va UV
python3 3_rang.py ${SIFAT:-2} # to'rt xil rang teksturasi
$BPY -I 4_yigish.py          # skelet, harakat, ot.glb
if [ -f 6_anjom.py ]; then
python3 5_anjom_rang.py      # anjom teksturasi
$BPY -I 6_anjom.py           # anjom.glb
fi
