# Karvon

3D ochiq dunyo: 15-asr Ipak yo'li, o'yinchi karvonboshi. Savdo, sarguzasht, hikoya.
Godot 4.7.2, GDScript. Avval Android va brauzer, keyin Windows (Steam).

**Boshlash:** `docs/BOSQICHLAR.md` dagi "Joriy vazifa" ni top va faqat shuni bajar.

## Hujjatlar (keragini o'qi, hammasini emas)

- `docs/DIZAYN.md`: umumiy ko'rinish va kelishilgan qarorlar.
- `docs/BOSQICHLAR.md`: vazifalar va har birining tayyor bo'lish sharti.
- `docs/DUNYO.md`: xarita, koordinatalar, vaqt, xavf, texnik chegara. 3D ishda kerak.
- `docs/SSENARIY.md`: hikoya va topshiriqlar. Faqat aytilgan bobni o'qi.
- `docs/VOQEALAR.md`: qaroqchilar, obro', voqealar, yon topshiriqlar.

## Kod

- `game/data/world.json`: barcha raqamlar. Balans faqat shu yerda o'zgaradi.
- `game/src/core/karvon.gd`: qoidalar, grafikasiz. 3D sahna va oynalar shu klassni chaqiradi, qoidani
  o'zida takrorlamaydi.
- `game/tests/bots.gd`: botlar yuzlab o'yin o'ynab, qoida va balansni tekshiradi.
- Namuna: github.com/Hoffenuz/avtodrom-v300 (kamera `camera_rig.gd`, kichik xarita `minimap.gd`, ob-havo
  `weather.gd`, tillar `loc.gd`, shader tayyorlash `shader_warmup.gd`, yig'ish `scripts/build.py`).

## Ish tartibi

- Qoida yoki raqam o'zgargach: `godot --headless --path game --import` (birinchi marta), keyin
  `godot --headless --path game -s tests/bots.gd`. "XATO" chiqsa, ish tugamagan.
- Vazifa tugagach `BOSQICHLAR.md` da belgila va "Joriy vazifa" ni yangila.
- Dizayn qarori o'zgarsa, hujjatni ham o'sha zahoti o'zgartir. Kod va hujjat bir-biriga zid bo'lmasin.
- Joriy bosqichga kirmaydigan g'oyani qo'shma, `DIZAYN.md` dagi "Keyinga" ga yoz.
- O'yin matni va topshiriqlar JSON'da, kodda emas. Fayl 300 qatordan oshsa, bo'l.
- Telefon byudjeti `DUNYO.md` oxirida. 30 FPS dan tushmasin.
- Foydalanuvchi ko'pincha telefondan ishlaydi: javob o'zbekcha, qisqa.
