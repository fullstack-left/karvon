#!/usr/bin/env python3
"""Suhbatlar to'liqmi: game/data/talk.json ni story.json, world.json va ssenariy bilan solishtiradi.

  python3 scripts/gaplar.py

Gap: {"who", "text"} va ixtiyoriy shart: "need" (bayroq bo'lsa), "unless" (bayroq bo'lmasa).
"""
import itertools
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINE, LABEL, HINT = 90, 28, 60
RESULTS = ("won", "lost", "paid", "fled")
bad, texts = [], []  # texts: (qayerda, matn)


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


def once(pairs):
    keys = [k for k, _ in pairs]
    bad.extend("talk.json: \"%s\" ikki marta yozilgan" % k for k in set(keys) if keys.count(k) > 1)
    return dict(pairs)


def ok(cond, text):
    if not cond:
        bad.append(text)
    return cond


def same(where, got, want):
    ok(not set(want) - set(got), "%s: yetishmaydi: %s" % (where, ", ".join(sorted(set(want) - set(got)))))
    ok(not set(got) - set(want), "%s: ortiqcha: %s" % (where, ", ".join(sorted(set(got) - set(want)))))


def text(where, t, most=LINE):
    if not ok(isinstance(t, str) and t.strip(), where + ": bo'sh matn"):
        return
    ok(len(t) <= most, "%s: %d belgi, ko'pi %d: %s" % (where, len(t), most, t))
    ok(t == " ".join(t.split()), "%s: ortiqcha bo'shliq: %s" % (where, t))
    ok(re.fullmatch(r"[A-Za-z0-9 .,:;!?'\"%+-]+", t), "%s: begona belgi: %s" % (where, t))
    ok(t.count('"') % 2 == 0, "%s: qo'shtirnoq yopilmagan: %s" % (where, t))
    ok("Sanjar" not in t, "%s: o'yinchi ismi o'zgarishi mumkin, matnga yozilmaydi: %s" % (where, t))
    texts.append((where, t))


def lines(where, say, least, most):
    if not ok(isinstance(say, list), where + ": ro'yxat emas"):
        return
    for i, x in enumerate(say, 1):
        ok(set(x) <= {"who", "text", "need", "unless"}, "%s, %d-gap: noma'lum maydon" % (where, i))
        ok(x.get("who") in TALK["people"], "%s, %d-gap: noma'lum odam: %s" % (where, i, x.get("who")))
        speakers.add(x.get("who"))
        for key in ("need", "unless"):
            ok(key not in x or x[key] in FLAGS, "%s, %d-gap: noma'lum bayroq: %s" % (where, i, x.get(key)))
        text("%s, %d-gap" % (where, i), x.get("text"))
    used = sorted({x[key] for x in say for key in ("need", "unless") if key in x})
    for on in itertools.product((False, True), repeat=len(used)):  # har holatda ham soni to'g'ri
        flags = dict(zip(used, on))
        n = sum(flags.get(x.get("need"), True) and not flags.get(x.get("unless"), False) for x in say)
        ok(least <= n <= most, "%s: %d ta gap, %d–%d bo'lishi kerak %s" % (where, n, least, most, flags or ""))


def flags(node):
    """story.json qo'yadigan hamma bayroq."""
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "flag" and isinstance(v, dict):
                yield from v
            else:
                yield from flags(v)


def quests():
    same("quests", TALK["quests"], STORY["quests"])
    for q, spec in STORY["quests"].items():
        mine = TALK["quests"].get(q)
        if not mine or not ok(set(mine) - {"ride"} == {"say", "ends"}, q + ": \"say\" va \"ends\" bo'lishi kerak"):
            continue
        lines(q, mine["say"] + mine.get("ride", []), 2, 10 if "ride" in mine else 6)
        same(q, mine["ends"], spec["ends"])
        for e, end in mine["ends"].items():
            where, real = "%s %s" % (q, e), spec["ends"].get(e, {})
            button = "wait" not in spec and not real.get("hidden")
            same(where, end, ("label", "hint", "say") if button else ("say",))
            lines(where, end.get("say"), 0, 3)
            if button:
                text(where + " tugmasi", end.get("label"), LABEL)
                if end.get("hint") != "":
                    text(where + " izohi", end.get("hint"), HINT)


def bosses():
    same("bosses", TALK["bosses"], list(STORY["bosses"]) + [""])
    for b, spec in TALK["bosses"].items():
        name = b or "oddiy qaroqchi"
        same(name, spec, ("warning", "say") + RESULTS)
        for key in ("warning",) + RESULTS:
            variants = spec.get(key) if b == "" else [spec.get(key)]
            ok(b != "" or len(variants) == 4, "%s %s: 4 xil bo'lishi kerak" % (name, key))
            for t in variants:
                text("%s %s" % (name, key), t)
        ok(b != "" or len(spec["say"]) == 4, name + " say: 4 xil bo'lishi kerak")
        for say in spec["say"] if b == "" else [spec["say"]]:
            lines(name, say, 1, 3)


def rest():
    same("prologue", TALK["prologue"], ("M.1", "M.2", "M.3"))
    for m, say in TALK["prologue"].items():
        lines(m, say, 1, 12)
    same("towns", TALK["towns"], WORLD["cities"])
    for town, said in TALK["towns"].items():
        ok(6 <= len(said) <= 8, "%s: %d ta gap, 6–8 bo'lishi kerak" % (town, len(said)))
        for t in said:
            text(town, t)
    lines("camp", TALK["camp"], 0, 14)
    lines("camp_suho", TALK["camp_suho"], 0, 14)
    ok(10 <= len(TALK["camp"]) <= 14, "camp: 10–14 ta gap bo'lishi kerak")
    for i, say in enumerate(TALK["titles"], 1):
        lines("martaba %d" % i, say, 1, 4)
    for who, said in TALK["guide"].items():
        speakers.add(who)
        same("guide " + who, said, ("start", "road", "dry", "end"))
        for t in said["start"] + said["road"] + said["dry"] + [said["end"]]:
            text("guide " + who, t)
    for kind, said in TALK["yol"].items():
        ok({"nom", "salom"} <= set(said) <= {"nom", "salom", "xabar"} and len(said["salom"]) >= 2, "yol %s to'liq emas" % kind)
        for t in said["salom"] + said.get("xabar", []):
            text("yol " + kind, t)
    for p, who in TALK["people"].items():
        ok(p in speakers, "people: %s hech qayerda gapirmaydi" % p)
        ok(set(who) == ({"name", "role", "model"} if p else {"name", "role"}) and (p == "" or who["name"] and who["role"] and os.path.exists(os.path.join(ROOT, "game", "assets", "odam", who.get("model", "") + ".glb"))), "people: %s to'liq emas" % p)


def repeats():
    """Bir xil gap faqat bitta topshiriqning turli oxirlarida takrorlansa bo'ladi."""
    seen = {}
    for where, t in texts:
        first = seen.setdefault(t, where)
        ok(first == where or first.split()[0].strip(",") == where.split()[0].strip(","),
           "%s va %s: bir xil gap: %s" % (first, where, t))


def scenario():
    """SSENARIY.md dagi "Gaplar" so'zma-so'z shu yerda yoki story.json da bo'lsin."""
    told = " ".join(t for _, t in texts) + " " + json.dumps(STORY, ensure_ascii=False)
    for part in re.split(r"^(?=###? )", read("docs/SSENARIY.md"), flags=re.M):
        head = re.match(r"### ([MS]?\.?[\d.]+)", part)
        if not head or head[1] not in list(STORY["quests"]) + list(TALK["prologue"]) or "**Gaplar:**" not in part:
            continue
        said = re.split(r"^- \*\*", part.split("**Gaplar:**")[1], flags=re.M)[0]
        for quote in re.findall(r'"([^"]+)"', re.sub(r"\s+", " ", said)):
            for sentence in re.split(r"(?<=[.!?]) ", quote):
                ok(sentence in told, "SSENARIY.md %s: gap talk.json da yo'q: %s" % (head[1], sentence))


try:
    TALK = json.loads(read("game/data/talk.json"), object_pairs_hook=once)
except (OSError, ValueError) as e:
    print("XATO: talk.json o'qilmadi: %s" % e)
    sys.exit(1)
STORY, WORLD = json.loads(read("game/data/story.json")), json.loads(read("game/data/world.json"))
FLAGS, speakers = set(flags(STORY)), set()

same("talk.json", TALK, ("people", "quests", "bosses", "prologue", "towns", "camp", "camp_suho", "guide", "yol", "titles"))
if not bad:
    for check in (quests, bosses, rest, repeats, scenario):
        check()
print("\n".join("XATO: " + b for b in bad) or "NATIJA: suhbatlar to'liq")
sys.exit(1 if bad else 0)
