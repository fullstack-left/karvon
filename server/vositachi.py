#!/usr/bin/env python3
"""Karvon uchun vositachi server: uzoqdagi do'stlar xona kodi bilan o'ynaydi.

    pip install websockets
    python3 vositachi.py [port]

Server o'yinni bilmaydi va hech narsa saqlamaydi: xona egasi va mehmonlar o'rtasida xatlarni uzatadi, xolos.
Birinchi xat matn: ["och"] yoki ["kir", "KOD"]. Keyin ikkilik xatlar: 4 bayt kimga (yoki kimdan), qolgani o'yinniki.
"""
import asyncio
import json
import os
import secrets
import sys
import time

import websockets

HARFLAR = "ABDEFGHKLMNPRTUXYZ2346789"  # chalkashtiradigan I, O, 0, 1 yo'q
KOD = 5
XONALAR = 500
KISHI = 8
XAT = 16 * 1024  # eng katta xat, bayt
TEZLIK = 240  # bir soniyada eng ko'p xat
KUTISH = 10  # birinchi xatgacha, soniya

xonalar = {}


class Xona:
    def __init__(self, ega):
        self.ega = ega
        self.mehmonlar = {}  # raqam -> ulanish
        self.keyingi = 2


def yangi_kod():
    while True:
        kod = "".join(secrets.choice(HARFLAR) for _ in range(KOD))
        if kod not in xonalar:
            return kod


async def yubor(ws, xat):
    try:
        await ws.send(xat if isinstance(xat, bytes) else json.dumps(xat))
    except websockets.ConnectionClosed:
        pass


async def tingla(ws, ish):
    """Har xatni `ish` ga beradi. Juda tez yozgan uziladi."""
    bosh, son = time.monotonic(), 0
    async for xat in ws:
        hozir = time.monotonic()
        if hozir - bosh > 1.0:
            bosh, son = hozir, 0
        son += 1
        if son > TEZLIK:
            await ws.close(1008, "juda tez")
            return
        await ish(xat)


async def ega(ws):
    if len(xonalar) >= XONALAR:
        await ws.close(4000, "aloqa")
        return
    kod = yangi_kod()
    xona = xonalar[kod] = Xona(ws)
    await yubor(ws, ["xona", kod])

    async def ish(xat):
        if isinstance(xat, bytes):
            if len(xat) < 5:
                return
            kimga, ichi = int.from_bytes(xat[:4], "little"), (1).to_bytes(4, "little") + xat[4:]
            manzillar = list(xona.mehmonlar.values()) if kimga == 0 else [m for r, m in xona.mehmonlar.items() if r == kimga]
            await asyncio.gather(*(yubor(m, ichi) for m in manzillar))
        else:
            gap = json.loads(xat)
            if isinstance(gap, list) and len(gap) == 2 and gap[0] == "haydash" and gap[1] in xona.mehmonlar:
                await xona.mehmonlar[gap[1]].close()

    try:
        await tingla(ws, ish)
    finally:
        del xonalar[kod]
        await asyncio.gather(*(m.close() for m in list(xona.mehmonlar.values())))


async def mehmon(ws, kod):
    xona = xonalar.get(kod)
    if xona is None:
        await ws.close(4000, "topilmadi")  # sababi yopilish xatida: o'yin uni shundan o'qiydi
        return
    if len(xona.mehmonlar) >= KISHI - 1:
        await ws.close(4000, "tola")
        return
    raqam = xona.keyingi
    xona.keyingi += 1
    xona.mehmonlar[raqam] = ws
    await yubor(ws, ["kirding", raqam])
    await yubor(xona.ega, ["keldi", raqam])

    async def ish(xat):
        if isinstance(xat, bytes) and len(xat) > 4:
            await yubor(xona.ega, raqam.to_bytes(4, "little") + xat[4:])

    try:
        await tingla(ws, ish)
    finally:
        xona.mehmonlar.pop(raqam, None)
        await yubor(xona.ega, ["ketdi", raqam])


async def ulanish(ws):
    try:
        salom = json.loads(await asyncio.wait_for(ws.recv(), KUTISH))
        if salom == ["och"]:
            await ega(ws)
        elif isinstance(salom, list) and len(salom) == 2 and salom[0] == "kir" and isinstance(salom[1], str):
            await mehmon(ws, salom[1][:12].upper())
    except (asyncio.TimeoutError, ValueError, TypeError, websockets.ConnectionClosed):
        pass


async def main(port):
    async with websockets.serve(ulanish, "", port, max_size=XAT, ping_interval=10, ping_timeout=10):
        print(f"vositachi {port}-portda", flush=True)
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main(int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("PORT", "8080"))))
