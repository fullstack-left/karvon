# Odamlar: hisobot (2-bosqich)

Rasmlar: `yuzlar.png` (Godot, suhbat kamerasi, telefon nusxasi), `yuzlar_hd.png` (Godot Forward+, desktop nusxasi),
`shakllar.png` (yuz harakati), `korinish.png` (1-bosqichdan, eski ko'rinish).

## Fayllar

| Fayl | Nima |
|---|---|
| `glb/<nom>.glb` | telefon nusxasi |
| `glb/<nom>_uzoq.glb` | uzoq nusxa (≤ 700 uchburchak, 20 m dan narida) |
| `glb/<nom>_hd.glb` | desktop nusxasi, 13–17 ming uchburchak |
| `glb/harakatlar.glb` | 18 klip, hammasi (telefon va HD) uchun bitta |
| `tekstura/<nom>.png`, `<nom>_n.png` | 1024 rang, 512 normal |
| `tekstura/<nom>_hd.png`, `_hd_n.png`, `_hd_orm.png` | 2048 rang, 2048 normal, 1024 ORM (R soya, G g'adir-budurlik, B metall) |

Har GLB da skelet tagida 2–3 to'r: `<nom>` (tana), `<nom>_bosh` (yuz, ko'z, og'iz, osilgan soqol) va bo'lsa `<nom>_qurol`.
Hammasi bitta teksturani ishlatadi. To'rlarda TANGENT bor, `ensure_tangents` kerak emas. Normal OpenGL ko'rinishida (Y yuqoriga),
Godot'da shundayligicha yoqiladi. HD GLB ichiga 1024 rasm solingan, asl 2048 alohida PNG da.

**Qurol:** `bahrom_qurol` qo'ldagi yalang'och qilich. Uning qilichi qinida ham bor, shuning uchun suhbatda va yo'lda `bahrom_qurol` ni
yashiring, faqat jangda ko'rsating. `qora_bori`, `qaroqchi`, `qoriqchi` va `chol` da qurol (tayoq) avvalgidek; `otirish` da yashirish kerak.

## Kim kim

| Model | Kim | Yaqin | Uzoq | HD |
|---|---|---|---|---|
@@JADVAL@@

`savdogar`, `savdogar_2`, `ayol`, `chol`, `qaroqchi_2`, `qoriqchi_2` endi ismsiz odamlar uchun (xaridor, to'y egasi, oqsoqol...).
`dehqon`: cho'pon, suvchi, otboqar, xizmatkor. `usta`: qog'ozgar, gumbazchi. `kemachi` aslida Rustam: `chol` qolsa ham bo'ladi.

## Yuz harakati

`<nom>_bosh` to'rida 4 shakl kaliti (blend shape), qiymati 0..1: `kiprik` (ko'z yumish), `ogiz` (og'iz ochish), `jilmay`, `qovoq` (qovoq solish).
Gapirishda `ogiz` 0,15–0,8 orasida yuradi, 1 baqirish. `kiprik` 0,08 s yopiladi, 0,12 s ochiladi, 2–6 s da bir marta.
Uzoq nusxada yo'q. gl_compatibility va Forward+ da ishladi.

```gdscript
var bosh: MeshInstance3D = skeleton.get_node(nom + "_bosh")
bosh.set("blend_shapes/ogiz", 0.4)
```

## Harakatlar

Yangi: `gaplashish_2` (5 s, bir qo'l, tinchroq), `tinglash` (4 s, bosh irg'aydi), `otirish_gap` (5 s, gulxan yonida gapirish). Hammasi halqa.
`minish_*` da musht, `yiqilish` va `otirish` da etak tuzatildi.
Eskilari: turish 2,5 s, yurish 1,33 s (1,08 m/s), yugurish 0,93 s (5,7 m/s), minish_turish 4 s, minish_yurish 2 s, gaplashish 2,93 s, sotish 3,97 s,
otirish 4 s, tayoq_turish 2,5 s, tayoq_yurish 1,33 s; bir martalik: hujum 2 s, himoya 1,23 s, zarba 0,33 s, yiqilish 2,37 s, salom 2,47 s.

**Diqqat:** `person.gd` da `WALK = 1.35`, `RUN = 3.6`. Kliplar 1,08 va 5,7 m/s uchun: shu sonlar qo'yilsa oyoq yerda sirpanmaydi
(yugurish 5,7 m/s dan sekin bo'lsa klip ham sekinlashadi, bu to'g'ri).
Minish kliplarida Root = egar o'rindig'i ustidagi nuqta.

## Tekshirildi

@@SINOV@@

## Manbalar va litsenziyalar

| Nima | Manba | Litsenziya |
|---|---|---|
| Tana, yuz shakllari, mimika (`expression/units`), vazn, niqoblar | github.com/makehumancommunity/mpfb2 (30c159e), `src/mpfb/data` | CC0 (assets). GPL kodidan hech narsa olinmagan |
| turish, yurish, yugurish, gaplashish, zarba, yiqilish | Quaternius UAL 1: github.com/J-Ponzo/gltf-universal-animation-library (e24c23c) | CC0 |
| hujum, himoya | Quaternius UAL 2: github.com/IAFahim/humanoid-clips (c7623d3) | CC0 (repozitoriy LICENSE.md) |
| Qolgan kliplar, kiyim, bosh kiyim, soqol, buyumlar, hamma tekstura | o'zimizniki, formuladan; foto ishlatilmagan | |

Kiyim uchun qaralgan: iranicaonline.org/articles/clothing-ix, sanat.orexca.com (Rahimova). Abr, kashta va kigiz qalpoq naqshlari keyingi
asrlardagi namunalarga ham suyanadi, 15-asr uchun taxminiy.

## Qayta yasash

`python skript/qahramonlar.py [--hd] [nom ...]`. Yuzlar `yuzlar.py`, odamlar `odamlar.py` va `odamlar2.py`, kiyim bo'laklari `bichim.py`.
Kerak: bpy, numpy, pillow, scipy; manbalar yo'li `MPFB` va `ODAM_SRC` da, oraliq fayllar `/tmp/odam_ish` da. Tekshirish: `tekshir.py`.

## Zaif joylari

@@ZAIF@@
