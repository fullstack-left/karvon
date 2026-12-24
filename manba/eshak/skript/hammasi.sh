#!/bin/bash
# Eshakni noldan yig'ish. Kerak: numpy, scipy, scikit-image, Pillow bor python3 va bpy (Blender) bor python. ~5 daqiqa.
set -e
cd "$(dirname "$0")"; BPY=${BPY:-/tmp/bv/bin/python}; mkdir -p /tmp/eshak_ish
python3 1_haykal.py 1.0; $BPY -I 2_tor.py; python3 3_rang.py ${SIFAT:-2}; $BPY -I 4_yigish.py; python3 tekshir.py
python3 5_anjom_rang.py; $BPY -I 6_anjom.py
