#!/usr/bin/env python3
"""Hujjat va ma'lumot bir-biriga zid bo'lmasin.

  python3 scripts/hujjat.py          tekshiradi (sinovda shu ishlaydi)
  python3 scripts/hujjat.py --yoz    jadvallarni game/data dan qayta yozadi

Jadvallar docs/ ichida <!-- nomi --> ... <!-- /nomi --> orasida turadi.
"""
import json
import math
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bad = []


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


W, MAP, EVENTS, STORY, NEWS = (
    json.loads(read("game/data/%s.json" % n)) for n in ("world", "map", "events", "story", "news"))
MULK = json.loads(read("game/data/mulk.json"))
GROUPS = {"savdogar": "savdogarlar", "kochmanchi": "ko'chmanchilar", "hokim": "hokimlar", "qaroqchi": "qaroqchilar"}


def num(x):
    return ("%g" % x).replace("-", "−").replace(".", ",")


def money(x):
    return format(int(x), ",").replace(",", " ")


def span(v):
    return "%s–%s" % (num(v[0]), num(v[1])) if isinstance(v, list) else num(v)


def signed(v):
    return ("+" if (v[0] if isinstance(v, list) else v) > 0 else "") + span(v)


# --- ta'sirlarni so'z bilan --------------------------------------------------

def effect(fx):
    out = []
    for k, v in fx.items():
        if k == "money":
            out.append(signed(v) + " tanga")
        elif k == "guard_pay":
            out.append("har qo'riqchiga %s tanga" % num(v))
        elif k == "tax":
            out.append("tamg'a" if v == 1 else "%s baravar tamg'a" % num(v))
        elif k == "goods":
            out += ["%s %s" % (span(n), "ta mol" if g == "tasodifiy" else W["goods"][g]["name"].lower()) for g, n in v.items()]
        elif k == "offer":
            out.append("%s ta mol %s%% arzon" % (span(v["units"]), num(v["cut"] * 100)))
        elif k == "lose":
            out.append("yuk −%s%%" % num(v * 100))
        elif k == "camels":
            out.append(signed(v) + " tuya")
        elif k == "guards":
            out.append(signed(v) + " qo'riqchi")
        elif k == "skins":
            out.append(signed(v) + " mesh")
        elif k == "water":
            out.append("suv to'ladi" if v == "full" else signed(v) + " kunlik suv")
        elif k == "days":
            out.append("%s kun ketadi" % num(v))
        elif k == "delay":
            out.append("yarim kun ketadi" if v == 300 else "%s kun ketadi" % num(v / MAP["speed"]))
        elif k == "rep":
            out += ["%s %s" % (GROUPS[g], signed(n)) for g, n in v.items()]
        elif k == "xp":
            out.append(signed(v) + " tajriba")
        elif k == "fight":
            out.append("keyingi jangda +%s%%" % num(v * 100))
        elif k == "sell":
            out.append("keyingi savdoda +%s%%" % num(v * 100))
        elif k == "calm":
            out.append("%s kun tinch" % num(v))
        elif k == "hear":
            out.append("yangi xabar")
        elif k == "gang":
            out.append("%s qaroqchi" % num(v))
    return ", ".join(out) or "hech narsa"


def events():
    zones = {z["id"]: z["name"] for z in MAP["zones"]}
    rows = ["| ID | Voqea | Qayerda | Tanlov va natija |", "|---|---|---|---|"]
    for i, e in EVENTS.items():
        where = "Cho'l" if e.get("storm") else ", ".join(zones[z] for z in e.get("where", []) if z != "qalalar") or "Hamma yo'l"
        if "quiz" in e:
            text = "%d ta topishmoqdan biri, 3 javob. *To'g'ri:* %s. *Xato:* %s" % (
                len(e["quiz"]), effect(e["out"][0]["fx"]), effect(e["out"][1]["fx"]))
        else:
            parts = []
            for c in e["choices"]:
                o = [effect(x.get("fx", {})) for x in c["out"]]
                p = round(c.get("p", 1) * 100)
                name = c["text"] if c["text"][-1] in "?!" else c["text"] + ":"
                parts.append("*%s* %s" % (name, o[0] if len(o) == 1 else "%d%%: %s; %d%%: %s" % (p, o[0], 100 - p, o[1])))
            text = ". ".join(parts)
        rows.append("| %s | **%s** | %s | %s |" % (i, e["name"], where, text))
    return rows


def need(n):
    out = []
    for k, v in n.items():
        if k == "done":
            out += v
        elif k == "started":
            out += [x + " boshlangan" for x in v]
        elif k == "money":
            out.append(money(v) + " tanga")
        elif k == "title":
            out.append(MULK["titles"][v]["name"])
        elif k == "shops":
            out.append("%d ustaxona" % v)
        elif k == "shop":
            out.append(MULK["shops"][v]["name"])
        elif k == "outlaw":
            out += ["%s %d" % ({"raids": "karvon", "fear": "dahshat", "den": "uya"}[x], v[x]) for x in v]
        elif k == "fort":
            out.append("qal'a, %d-qadam" % v)
        elif k == "debt":
            out.append("qarz puli")
        elif k == "clues":
            out.append("A, B, C izlaridan %d tasi" % v)
        elif k == "entered":
            out += ["%d-marta kirish" % x for x in v.values()]
        elif k == "flag":
            out.append({"bahrom": "Bahrom", "karmana_kurash": "Y5", "qala_himoya": "birinchi qamal"}[v])
        elif k == "flag_is":
            out += [STORY["bosses"][f[8:]]["name"] + " yengilgan" for f in v]
    return ", ".join(out) or "–"


def quests():
    rows = ["| ID | Nomi | Kerak | Qayerda | Turi |", "|---|---|---|---|---|"]
    for i, q in STORY["quests"].items():
        kind = "asosiy" if q.get("main") else "yon"
        rows.append("| %s | %s | %s | `%s` | %s |" % (i, q["title"], need(q.get("need", {})), q["place"], kind))
    return rows


def prices():
    towns = list(W["cities"])
    rows = ["| Mol | Og'irligi | %s | Qaroqchiga qiziqligi |" % " | ".join(MAP["places"][t]["name"] for t in towns),
            "|---|---|" + "---|" * len(towns) + "---|"]
    for g, spec in W["goods"].items():
        cost = [spec["price"] * W["cities"][t][g] for t in towns]
        cells = ["**%d**" % round(c) if c == min(cost) else "%d" % round(c) for c in cost]
        rows.append("| %s | %d | %s | × %s |" % (spec["name"], spec["weight"], " | ".join(cells), num(spec["heat"])))
    return rows


def news():
    rows = ["| Xabar | Yana qayerda | Ta'siri | Kun |", "|---|---|---|---|"]
    for n in NEWS.values():
        places = [MAP["places"][c]["name"] for c in n.get("cities", [])]
        places += [z["name"] for z in MAP["zones"] if z["id"] in n.get("zones", [])]
        places += [MAP["roads"][r]["name"] for r in n.get("roads", [])]
        fx = ["%s × %s" % (W["goods"][g]["name"].lower(), num(f)) for g, f in n.get("goods", {}).items()]
        if len(fx) == len(W["goods"]):
            fx = ["hamma mol × %s" % num(list(n["goods"].values())[0])]
        fx += ["xavf " + signed(n["danger"])] if "danger" in n else []
        fx += ["tamg'a × " + num(n["tax"])] if "tax" in n else []
        fx += ["yo'l +%s kun" % num(n["longer"] / MAP["speed"])] if "longer" in n else []
        text = re.sub(r"\{(shahar|yol)\}", places[0], n["text"])
        rows.append("| %s | %s | %s | %s |" % (text, ", ".join(places[1:]) or "–", ", ".join(fx), span(n["days"])))
    return rows


TABLES = {"docs/VOQEALAR.md": {"voqealar": events}, "docs/SSENARIY.md": {"tartib": quests},
          "docs/QOIDALAR.md": {"narxlar": prices, "xabarlar": news}}


def tables(write):
    for path, parts in TABLES.items():
        text = read(path)
        for name, make in parts.items():
            m = re.search(r"(<!-- %s -->\n)(.*?)(<!-- /%s -->)" % (name, name), text, re.S)
            if not m:
                bad.append("%s: %s jadvali uchun joy yo'q" % (path, name))
                continue
            fresh = "\n%s\n\n" % "\n".join(make())
            if m[2] != fresh and not write:
                bad.append("%s: %s jadvali eskirgan (scripts/hujjat.py --yoz)" % (path, name))
            text = text[:m.start(2)] + fresh + text[m.end(2):]
        if write:
            with open(os.path.join(ROOT, path), "w", encoding="utf-8") as f:
                f.write(text)


# --- qo'lda yozilgan raqamlar ------------------------------------------------

def ok(cond, text):
    if not cond:
        bad.append(text)


def places():
    text = read("docs/DUNYO.md")
    val = lambda t: int(t.replace("−", "-"))
    found = {m[0]: ([val(m[3]), val(m[4])], "★" in m[2]) for m in re.findall(
        r"^\| `(\w+)` \| ([^|]+) \| ([^|]+) \| (−?\d+), (−?\d+) \|", text, re.M)}
    ok(set(found) == set(MAP["places"]), "DUNYO.md: joylar map.json bilan bir xil emas: %s" % (set(found) ^ set(MAP["places"])))
    for i, (at, star) in found.items():
        p = MAP["places"].get(i, {})
        ok(p.get("at") == at and p.get("star", False) == star, "DUNYO.md: %s koordinatasi yoki yulduzi boshqa" % i)
    for z in MAP["zones"][1:]:
        ok(re.search(r"^\| %s[^|]*\|[^|]+\| %d \| %d \| %d–%d \|" % (re.escape(z["name"]), z["danger"], z["days"], *z["gang"]), text, re.M),
           "DUNYO.md: %s hududi raqamlari boshqa" % z["name"])


def rules():
    text = read("docs/QOIDALAR.md")
    b, r = W["bandits"], W["risk"]
    for m in re.findall(r"^\| (\d+) \| (\d+)% \| (\d+)% \| (\d+)% \| (\d+)% \|$", text, re.M):
        ours = (int(m[0]) + 0.3) ** b["power"]
        for gang, shown in zip((3, 5, 7, 10), m[1:]):
            ok(round(100 * ours / (ours + gang ** b["power"])) == int(shown), "QOIDALAR.md: %s qo'riqchi, %d qaroqchi foizi boshqa" % (m[0], gang))
    rows = re.findall(r"^\| ([\d ]+) \| (\d+) \| (\d+)% \| (\d+)% \| (\d+)% \|$", text, re.M)
    ok(len(rows) >= 4, "QOIDALAR.md: xavf jadvali topilmadi")
    for heat, guards, *shown in rows:
        heat, guards = int(heat.replace(" ", "")), int(guards)
        greed = r["greed"][0] + r["greed"][1] * heat / (heat + r["rich_cargo"])
        cover = 1 - r["guards_max_cut"] * guards / (guards + r["guards_half"])
        for danger, s in zip((10, 50, 62), shown):
            ok(round(min(max(danger * greed * cover, r["min"]), r["max"])) == int(s), "QOIDALAR.md: xavf %d/%d boshqa" % (heat, guards))
    c, t = W["credit"]["limit"], W["tamga"]
    for want in ("%d%% qimmat" % (W["orders"]["bonus"] * 100), "+1 da %d, +2 da %d, +3 da %s" % (c[1], c[2], money(c[3])),
                 "Qog'ozi %d kun" % t["valid"], "%d%% ushlaydi: jarima %d%%" % (round(t["caught"] * 100), round(t["fine"] * 100)),
                 "`%d%% − %d%% × yutish ehtimoli`" % (b["ransom"] * 100, b["ransom_less"] * 100),
                 "yutish ehtimoli +%d%%. Omadsizlik" % (b["grudge"] * 100), "**%d kun tinch**" % r["calm_days"],
                 "tushiradi, har olingani", "Kuniga %d%% tiklanadi" % (W["market"]["settle_per_day"] * 100),
                 "%s tangada bitta ochko" % (", ".join(money(x) for x in W["xp"][:6]) + " …"),
                 "yuk %d tangadan kam qolsa" % W["broke"], "Tuya %d tangaga olinadi, %d ga sotiladi" % (
                     W["camel"]["price"], round(W["camel"]["price"] * W["camel"]["resale"]))):
        ok(want in text, "QOIDALAR.md: \"%s\" topilmadi yoki raqami boshqa" % want)


def scenario():
    text = read("docs/SSENARIY.md")
    heads = re.findall(r"^### ([\d.]+b?|S\d) ", text, re.M)
    first = [i for i in STORY["quests"] if i[0] in "12S"]
    ok(set(first) <= set(heads), "SSENARIY.md: yozilmagan topshiriq: %s" % (set(first) - set(heads)))
    ok({h for h in heads if h[0] in "12S"} <= set(first), "story.json da yo'q topshiriq: %s" % ({h for h in heads if h[0] in "12S"} - set(first)))
    known = set(heads) | set(STORY["quests"]) | set(re.findall(r"^\| (?:\*\*)?([VY]\d+)", read("docs/VOQEALAR.md"), re.M))
    for path in ("docs/SSENARIY.md", "docs/VOQEALAR.md", "docs/DUNYO.md", "docs/BOSQICHLAR.md"):
        for i in re.findall(r"\b[VY]\d+b?\b", read(path)):
            ok(i in known, "%s: %s degan voqea yoki topshiriq yo'q" % (path, i))
    for quote in re.findall(r'"([^"]+)"', text):
        for line in re.split(r"(?<=[.!?…]) ", re.sub(r"\s+", " ", quote)):
            ok(len(line) <= 90, "SSENARIY.md: gap uzun (%d): %s" % (len(line), line[:50]))


def markdown():
    for path in ["README.md", "CLAUDE.md"] + ["docs/" + f for f in sorted(os.listdir(os.path.join(ROOT, "docs")))]:
        text, width = read(path), 0
        ok("—" not in text, path + ": uzun tire bor")
        for n, line in enumerate(text.split("\n"), 1):
            cells = line.count("|") if line.startswith("|") else 0
            ok(not cells or not width or cells == width, "%s:%d jadval ustuni boshqa" % (path, n))
            width = cells
        for link in re.findall(r"\]\(([^)#]+)\)", text):
            ok(link.startswith("http") or os.path.exists(os.path.join(ROOT, os.path.dirname(path), link)), "%s: %s yo'q" % (path, link))
        for name in re.findall(r"`((?:docs|game|scripts)/[\w./]+)`", text):
            ok(os.path.exists(os.path.join(ROOT, name)), "%s: %s fayli yo'q" % (path, name))


tables("--yoz" in sys.argv)
for check in (places, rules, scenario, markdown):
    check()
print("\n".join("XATO: " + b for b in bad) or "NATIJA: hujjatlar ma'lumotga mos")
sys.exit(1 if bad else 0)
