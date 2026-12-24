---
name: karvon-studiya
description: Karvon o'yiniga yangi tizim, oyna, mol, joy yoki sahna qo'shishdan oldin va tugatgandan keyin ishlatiladigan rejissyor, dizayner, iqtisodchi va texnik direktor tekshiruvlari.
---

# Karvon studiyasi

Bir odam (AI) to'rt vazifani navbat bilan bajaradi. Har yangi narsa to'rtta tekshiruvdan o'tadi; javob qisqa, 1–2 qator.
O'tmagan narsa kodga kirmaydi, `docs/DIZAYN.md` dagi "Keyinga" ga yoziladi.

## 1. Rejissyor: "nega kerak?"
Ustunlar (o'zgarmaydi): **savdo foydasi aniq hisoblanadi**, **yo'l tirik va xavfli**, **15-asr haqiqati**, **oila siri**.
- Qaysi ustunga xizmat qiladi? Hech biriga bo'lmasa, qilinmaydi.
- O'yinchi nimani his qiladi (izlanish, xavotir, faxr, o'rtoqlik)? Avval his, keyin qoida.
- Bir gapda aytib bo'ladimi: "Bu <narsa>, u <nima> beradi, evaziga <nima> oladi"?

## 2. Dizayner: "tanlov haqiqiymi?"
- Hech bir variant doim yaxshi emas. Har birining kuchli joyi va narxi bor (tuya: qumda yuradi; arava: ko'p oladi, qumda yurmaydi;
  eshak: arzon, tez charchaydi).
- O'yinchi natijadan OLDIN sonni ko'radi, natijadan KEYIN sababini.
- Uch halqa: 30 soniya (bitta savdo), 10 daqiqa (bitta safar), bir o'tirish (hikoya qadami). Yangi narsa qaysi halqada?
- Chekka holatlar: pul 0, yuk to'la, hayvon o'ldi, yarmida saqlandi, shu joyga ikkinchi marta keldi.
- Qisqa yo'l topiladimi (cheksiz foyda)? Botlar bilan tekshir: `tests/bots.gd`.

## 3. Iqtisodchi: "pul qayerdan kirib, qayerga chiqadi?"
- Har yangi daromad manbai yoniga sarf manbai (narx, yem, haq, xavf). Bir marta sotib olinadigan narsa tugaydi, doimiy sarf tugamaydi.
- Sonlar `data/*.json` da, formulada emas. O'zgarishdan keyin botlar: 10 000 tangaga yetish kuni ±15% dan ko'p siljimasin.

## 4. Oyna va qulaylik
- Asosiy amalgacha 3 bosishdan ko'p bo'lmasin. Bosiladigan joy kamida 72 px (1280×720 da).
- Bitta oynada bitta savol. Rasm + son, uzun matn emas. Rangning o'zi ma'no tashimasin (belgi ham bo'lsin).
- Har bosishga javob: ovoz, son o'zgarishi. Yopiq tugma nega yopiqligini aytadi.
- 1600×720 va 1280×960 da ham sinaladi, kamera kesigi hisobga olinadi.

## 5. Texnik direktor
- Taxmin qilma, o'lcha. Oldin son, keyin tuzatish, keyin yana son.
- Sahna ichida diskdan o'qish va to'r yasash yo'q: `Warm` boshida, `tools/joylar.gd` kompyuterda tayyorlaydi.
- Sahna ochsa, yopilishi ham shart (`tests/scenes.gd`). Signal qayta ulanmasin.
- Android'da Compatibility: MSAA bilan glow, rang sozlamasi yoki 3D masshtab birga yoqilmaydi (xotira oqadi).
- Topilgan har xato uchun avval uni ushlaydigan sinov.

Manba: Claude Code Game Studios (github.com/Donchitos/Claude-Code-Game-Studios, MIT, 2026) dagi creative-director, game-designer,
economy-designer, ux-designer, performance-analyst va godot-specialist qoidalari o'qilib, Karvon uchun qisqartirildi.
