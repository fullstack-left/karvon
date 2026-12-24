"""Modellarni yasaydi:  /tmp/bv/bin/python yasa.py [nom ...]   (bo'sh bo'lsa hammasi). Har biri yaqin va _uzoq."""
import importlib
import sys
import time
import traceback

import asos

R = {}
for m in ("shahar", "yol", "ulug", "yodgor", "mayda", "buyum"):
    try:
        R.update(importlib.import_module(m).ROYXAT)
    except ModuleNotFoundError as x:
        print("yo'q:", x)
UZOQSIZ = set()
for m in ("mayda", "buyum"):
    if m in sys.modules:
        UZOQSIZ |= sys.modules[m].UZOQSIZ
nomlar = [n for n in R if not sys.argv[1:] or any(n == a or (a.endswith("*") and n.startswith(a[:-1])) for a in sys.argv[1:])]
yomon = 0
for n in nomlar:
    for u in (False, True):
        if u and n in UZOQSIZ:
            continue
        t0 = time.time()
        try:
            R[n](asos.Tor(n, u))
        except Exception:
            traceback.print_exc()
            yomon += 1
        if time.time() - t0 > 8:
            print(f"   ({time.time() - t0:.0f} s)", flush=True)
sys.exit(yomon > 0)
