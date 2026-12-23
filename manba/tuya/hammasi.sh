#!/bin/bash
# Hammasini noldan yig'ish. Kerak: numpy, scipy, scikit-image, Pillow bor python3 va bpy (Blender 5.3) bor python.
# Ishlatish: BPY=/yo'l/bpy-python ./hammasi.sh
set -e
cd "$(dirname "$0")"; BPY=${BPY:-/tmp/bv/bin/python}; mkdir -p /tmp/tuya_ish
python3 1_haykal.py 1.0      # shakl: zich to'r
$BPY 2_tor.py                # yengil to'rlar va UV
python3 3_rang.py 2          # uch xil rang teksturasi
$BPY 4_yigish.py             # skelet, harakat, tuya.glb
python3 5_yuk_rang.py        # yuk teksturasi
$BPY 6_yuk.py                # yuk.glb
