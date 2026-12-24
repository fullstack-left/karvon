#!/bin/bash
# Aravani yig'ish. Avval ot va eshak skriptlari joyida bo'lsin (shakl.py, harakat.py, anjom_lib.py).
set -e; cd "$(dirname "$0")"; BPY=${BPY:-/tmp/bv/bin/python}
python3 1_rang.py; $BPY -I 2_arava.py ot; $BPY -I 2_arava.py eshak
