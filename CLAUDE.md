# Karvon

3D ochiq dunyo: 15-asr Ipak yo'li, o'yinchi karvonboshi. Savdo, sarguzasht, hikoya.
Godot 4.7.2, GDScript. Avval Android va brauzer, keyin Windows (Steam).

**Boshlash:** `docs/BOSQICHLAR.md` dagi "Joriy vazifa" ni top va faqat shuni bajar.

## Hujjatlar (keragini o'qi, hammasini emas)

- `docs/BOSQICHLAR.md`: vazifalar va har birining tayyor bo'lish sharti.
- `docs/DIZAYN.md`: umumiy ko'rinish, kelishilgan qarorlar, versiyalar.
- `docs/QOIDALAR.md`: o'yin qonunlari. Pul, savdo, xavf yoki jangga tegsa kerak.
- `docs/DUNYO.md`: xarita, koordinatalar, vaqt, texnik chegara. 3D ishda kerak.
- `docs/SSENARIY.md`: hikoya va topshiriqlar. Faqat aytilgan bobni o'qi.
- `docs/VOQEALAR.md`: qaroqchi boshliqlari, yo'l voqealari, yon topshiriqlar.
- `docs/RIVOJ.md`: martaba, ustaxona, o'z saroying, jang, topshiriqlar, Kunchiqar va yangi 3-bob. 3B ishida kerak.
- `docs/KENGAYISH.md`: katta janglar, karvonga hujum, o'z qal'asi, qaroqchi yo'li, ko'p kishilik o'yin. 3C ishida kerak.
- `docs/TADQIQOT.md`: o'xshash o'yinlardan saboqlar. Yangi tizim o'ylashdan oldin qara.

## Kod

Qoidalar grafikasiz va tayyor. 3D sahna va oynalar ularni chaqiradi, qoidani o'zida takrorlamaydi.

- `game/data/`: hamma raqam va matn. `world.json` raqamlar, `map.json` xarita, `news.json` xabarlar,
  `events.json` voqealar, `story.json` topshiriqlar.
- `game/src/core/karvon.gd`: bitta o'yinning holati. Yangi maydon `SAVED` ro'yxatiga ham yoziladi.
- Shu papkada: `land.gd` xarita, `road.gd` kunlar, `beasts.gd` eshak, ot, arava va yo'lboshchi, `bandits.gd` uchrashuv, `events.gd` voqea, `market.gd`
  narx, `estate.gd` martaba, ustaxona, saroy va aslaha (`data/mulk.json`), `news.gd` xabar, `deals.gd` bitimlar, `story.gd` topshiriq, `effects.gd` tanlov oqibati.
- 3D ochiq dunyo uchun: `Road.wander`, har kun oxirida `Road.day_at(k, joy, o'tilgan_joylar)`, shaharda
  `Road.enter`. Avto-yo'l uchun: `Road.depart` va `Road.next_day`.
- 3D model: Blender oynasiz (`pip install bpy`), skript bilan. Binolar
  `assets/bino` (manbasi `manba/bino`), qaysi joyda nima turishi `data/joylar.json`. Rasmga olish: `xvfb-run godot --rendering-driver opengl3`.
- Dunyo `game/src/world/`: `ground.gd` balandlik va yer belgilari, `terrain.gd` bo'laklar, `flora.gd` qayerda nima o'sadi, `scatter.gd` buta va daraxt, `meadow.gd` o't, `stones.gd` tosh,
  `rider.gd` yurish, `camera_rig.gd` kamera, `clock.gd` vaqt, `heaven.gd` osmon, `storm.gd` bo'ron; barmoqlar `game/src/ui/touch.gd`.
  `map.json`, `joylar.json` yoki bino o'zgarsa, `scripts/dunyo.sh /yo'l/godot` (joylar `assets/joylar` ga tayyor yig'iladi).
- O'yin oqimi `game/src/game/`: `game.gd` navbat, oynalar, topshiriq; `journey.gd` minib yurishni kunlik qoidaga ulaydi;
  `encounter.gd` voqea va qaroqchi; `tally.gd` oqibatlar ro'yxati; `warm.gd` yuklanish; `prologue.gd` birinchi ikki daqiqa; `leader.gd` yo'lboshchi va yo'lni o'tkazish; `guard.gd` FPS va xotira qorovuli; otda razvedka `core/scout.gd` va `play/scouting.gd`; `save.gd`, `options.gd`.
- Tillar: manba o'zbekcha, tarjima `data/til/ru.json` va `en.json` (`ui` kalit bilan, `gap` o'zbekcha matn bilan, `shakl` ismlarning kelishigi), o'quvchisi `ui/loc.gd`.
  Matn qo'shilsa yoki o'zgarsa: `python3 scripts/til.py --kam ru`, `--kam en`, keyin `tests/til.gd`. Matnni kodga yozma.
- Topshiriqlar taxtasi: qoida `core/board.gd` (`data/taxta.json`), o'yindagi yurishi `src/game/errands.gd`, yerdagi joyi `world/spots.gd`, masofa ko'rsatkichi `ui/pointer.gd`.
- Oynalar `game/src/ui/screens/`, karvon oynasi `caravan_panel.gd`, xarita `map_sheet.gd` (`data/xarita.json`, rasmi `scripts/xarita.py`), narx strelkasi va chizig'i `trend.gd`, bo'laklari `kit.gd`, rasmlar `assets/ui/rasm` (`scripts/rasm.py`), matni `data/ui.json`, suhbatlar `data/talk.json`.
- Sahna o'yinlari `game/src/play/` (asosi `play.gd`: devor, yulduz, iz, qo'ng'iroq, kurash, oq ot, ombor, qo'ylar), `story.json` da "play" bilan ulanadi. Jang
  `game/src/game/fight.gd` boshlaydi, `game/src/battle/` olib boradi (`battle` jang, `captain` o'yinchi, `minds` boshqalar, `fighter` bitta odam, `battle_screen` barmoq va belgilar, `flights` o'q va qochgan ot; rejimlar himoya, uya, karvon, qala; sonlar `data/jang.json`), birinchi safarda yonadigan joy `nudge.gd`, har safar foydasi `core/ledger.gd`.
- Karvonga hujum: qoida `core/raid.gd` (`data/qaroqchi.json`, `k.infamy` badnomlik), o'yindagi yurishi `src/game/robbery.gd`, sinov `tests/talon.gd`.
- O'z qal'asi: qoida `core/fort.gd` (`data/qala.json`, `k.fort`), yurishi `src/game/lord.gd`, 3D `world/forts.gd` (devor va uylar `joylar.json` dagi `forts`,
  har qadam tayyor yig'ilgan, odamlari `sahna.json` da `qala_1..5`), oynasi `screens/qala.gd`; sinovlar `tests/qala.gd`, `tests/qorgon.gd`.
- Suho (qaroqchi bo'lib o'ynash, alohida o'yin va fayl `suho.sav`): qoida `core/outlaw.gd` (`k.outlaw`, sonlar `data/qaroqchi.json` da `suho`), yurishi `src/game/band.gd`,
  uyasi `screens/den.gd`, topshiriqlari R1-R8 (`"suho": true`), mo'ljali taxta ishi `talon`; sinov `tests/suho.gd`.
- Do'stlar bilan o'ynash: `src/net/` (`party.gd` xona va xatlar, `link.gd` Wi-Fi va server, `arena.gd` jang, `race.gd` poyga), oynasi `screens/party.gd`, sonlar
  `data/birga.json`, vositachi `server/`; sinovlar `tests/birga.gd` (uch nusxa), `tests/vositachi.gd`. Xona egasi hisoblaydi, mehmon faqat barmog'ini yuboradi.
- Kunchiqar (3-hudud): shaharga kirish uchishi `ui/screens/arrival.gd` (`joylar.json` da `belgi`), Qo'qon bosqichlari `sahna.json` da `qoqon_1..3` (`World.grow`),
  ikkinchi karvon `core/second.gd` (`mulk.json` da `second`), obidalar manbasi `manba/bino/skript/yodgor.py`. Yangi mol `world.json` da `region` bilan ochiladi.
- Voqea sahnalari `data/sahna.json` (kim, nima, qayerda, kamera), quruvchisi `scenery.gd`. Yo'lovchilar `traffic.gd`, qushlar `birds.gd`, jayron va tulki `wild.gd` (to'ri `manba/yovvoyi/yasa.py`, `tools/yovvoyi.gd`),
  otaning saroyi `World.settle_home` ("uy_0".."uy_3"). Buyumlar manbasi `manba/bino/skript/buyum.py`, yangi harakatlar `manba/odam/skript/kliplar2.py`.
- Joylar: `plan.gd` devor, darvoza va uylarni yo'lga qarab joylaydi, `places.gd` ularni bir necha to'rga
  birlashtirib chizadi. Sahnalar `stage.gd` (suhbat, gulxan, jang, bozor maydoni), odam `person.gd` (`assets/odam`).
- Tezlik: `.claude/skills/karvon-tezlik`, o'lchov `game/tools/tezlik.gd`, sinov `tests/speed.gd`. Butun ekranli oyna foni `ui/cover.gd`.
- Sifat `quality.gd`: 0 yengil, 1 yaxshi (soya), 2 yuqori (desktop, Forward+). Chizishga oid har bir son shu jadvaldan.
- Karvon `caravan.gd`, yo'lboshchi `guide.gd`, hamma hayvon va arava `camel.gd` (`assets/tuya`, `assets/hayvon`). Compatibility'da MSAA bilan glow yoki rang tuzatishni birga yoqma: xotira oqadi (godot#126228). Yangi 3D fayldan keyin `scripts/import.py`.
- Bosh sahna `game/scenes/main.tscn`, ekrandagi FPS `game/src/ui/fps.gd`. Commit nomida `[apk]` bo'lsa, GitHub
  APK yig'adi: Releases, "sinov" (`.github/workflows/build.yml`). Har pushda emas, katta qism bitganda.
- Namuna: github.com/Hoffenuz/avtodrom-v300 (kamera `camera_rig.gd`, kichik xarita `minimap.gd`, ob-havo
  `weather.gd`, tillar `loc.gd`, shader tayyorlash `shader_warmup.gd`, yig'ish skripti `build.py`).
- Ilova ikonkasi `game/assets/brend` (`karvon.ico`, `ikonka-256.png`, `android-*`), manbasi `manba/ikonka`.

## Ish tartibi

- Har o'zgarishdan keyin `scripts/test.sh /yo'l/godot`. "XATO" yoki "ERROR" chiqsa, ish tugamagan.
- JSON o'zgarsa, `python3 scripts/hujjat.py --yoz` hujjatdagi jadvallarni yangilaydi.
- Yangi xato topilsa, avval uni ushlaydigan sinov yoziladi, keyin tuzatiladi.
- Vazifa tugagach `docs/BOSQICHLAR.md` da belgila va "Joriy vazifa" ni yangila.
- Dizayn qarori o'zgarsa, hujjatni ham o'sha zahoti o'zgartir. Kod va hujjat bir-biriga zid bo'lmasin.
- Joriy bosqichga kirmaydigan g'oyani qo'shma, `docs/DIZAYN.md` dagi "Keyinga" ga yoz.
- O'yin matni va topshiriqlar JSON'da, kodda emas. Fayl 300 qatordan oshsa, bo'l.
- GPL kodidan ko'chirma (`docs/TADQIQOT.md`).
- Telefon byudjeti `docs/DUNYO.md` da ("Telefon uchun texnik chegara"). 30 FPS dan tushmasin.
- Foydalanuvchi ko'pincha telefondan ishlaydi: javob o'zbekcha, qisqa.
