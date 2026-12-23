"""MakeHuman (MPFB2, CC0) asosiy tanasi: to'r, "target" lar, bo'g'imlar. Birlik metr, Y yuqoriga, Z oldinga."""
import gzip
import json
import os

import numpy as np

MB = os.environ.get("MPFB", "/tmp/odam_src/mpfb2/src/mpfb/data")
_kesh = {}


def obj():
    """Nuqtalar (metr), yuzlar (4 burchakli), UV va yuz-UV."""
    if "obj" in _kesh:
        return _kesh["obj"]
    v, vt, f, ft, g, gr = [], [], [], [], "", []
    for q in open(MB + "/3dobjs/base.obj"):
        p = q.split()
        if not p:
            continue
        if p[0] == "v":
            v.append([float(x) for x in p[1:4]])
        elif p[0] == "vt":
            vt.append([float(x) for x in p[1:3]])
        elif p[0] == "g":
            g = p[1]
        elif p[0] == "f":
            a = [x.split("/") for x in p[1:]]
            f.append([int(x[0]) - 1 for x in a])
            ft.append([int(x[1]) - 1 for x in a])
            gr.append(g)
    _kesh["obj"] = (np.array(v) * 0.1, f, np.array(vt), ft, np.array(gr))
    return _kesh["obj"]


def target(nom):
    """Bitta .target fayli: (nuqta raqamlari, siljish)."""
    if nom not in _kesh:
        i, d = [], []
        with gzip.open(f"{MB}/targets/{nom}.target.gz", "rt") as fa:
            for q in fa:
                p = q.split()
                if len(p) == 4 and p[0][0] != "#":
                    i.append(int(p[0]))
                    d.append([float(x) for x in p[1:]])
        _kesh[nom] = (np.array(i, int), np.array(d).reshape(-1, 3) * 0.1)
    return _kesh[nom]


def tana(jins="male", yosh=0.0, irq=(0.5, 0.5, 0.0), mushak=0.5, vazn=0.5, yuz=None):
    """yosh: 0 = 25 yosh, 1 = qari. irq: osiyo, kavkaz, afrika. mushak, vazn: 0..1.
    yuz: {"nose/nose-hump-incr": 0.3, "eyes/*-eye-scale-incr": 0.2, ...}; '*' ikkala tomon."""
    v = obj()[0].copy()

    def q(nom, k):
        if abs(k) > 1e-4:
            i, d = target(nom)
            v[i] += d * k

    yoshlar = [("young", 1 - yosh), ("old", yosh)]
    m = [("minmuscle", max(0, 1 - 2 * mushak)), ("averagemuscle", 1 - abs(2 * mushak - 1)), ("maxmuscle", max(0, 2 * mushak - 1))]
    w = [("minweight", max(0, 1 - 2 * vazn)), ("averageweight", 1 - abs(2 * vazn - 1)), ("maxweight", max(0, 2 * vazn - 1))]
    for y, ky in yoshlar:
        for r, kr in zip(("asian", "caucasian", "african"), irq):
            q(f"macrodetails/{r}-{jins}-{y}", ky * kr)
        for a, ka in m:
            for b, kb in w:
                q(f"macrodetails/universal-{jins}-{y}-{a}-{b}", ky * ka * kb)
    for nom, k in (yuz or {}).items():
        if "*" in nom:
            q(nom.replace("*", "l"), k)
            q(nom.replace("*", "r"), k)
        else:
            q(nom, k)
    return v


def guruh():
    if "guruh" not in _kesh:
        _kesh["guruh"] = json.load(open(MB + "/mesh_metadata/basemesh_vertex_groups.json"))
    return _kesh["guruh"]


def bogim(v, nom):
    a, b = guruh()["joint-" + nom][0]
    return v[a:b + 1].mean(0)


def vazn_jadvali():
    """Tayyor "game_engine" suyak vaznlari (CC0): suyak -> (nuqtalar, vazn)."""
    if "vazn" not in _kesh:
        w = json.load(open(MB + "/rigs/standard/weights.game_engine.json"))["weights"]
        _kesh["vazn"] = {k: (np.array([x[0] for x in q], int), np.array([x[1] for x in q], float)) for k, q in w.items()}
    return _kesh["vazn"]
