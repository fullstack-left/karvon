# Ish bosqichlari

**Joriy vazifa: 3C.6 va 3B.7 (0.9.0 ni telefonlarda sinash va tuzatish)**

**Holat (25-dekabr, 0.9.0):** birinchi versiyaning kodi to'liq, kengayish (3C) ham ichida. Qolgani:
- Telefonda sinash: FPS, jang qiyinligi, ovozlar, ikki-to'rt telefonda birga o'ynash. Buni faqat o'yinchi qila oladi.
- Do'kon: `docs/DOKON.md` dagi olti qadam (akkaunt, kalit). Matn, rasm va AAB yig'ish tayyor.
- Uzoqdan o'ynash uchun vositachi serverni joylash (`server/README.md`).
- Odamlar: hamma qahramon ulangan, `_hd` nusxa faqat 5 tasida bor (`manba/odam`).

Har vazifa bitta suhbatga mo'ljallangan. Tugagach katakcha belgilanadi va "Joriy vazifa" yangilanadi.

**Yangi suhbatga yoziladigan gap:**

> fullstack-left/karvon reposini ula. CLAUDE.md ni o'qi va BOSQICHLAR.md dagi joriy vazifani bajar.

**Model:** Opus = yangi tizim, 3D, balans. Sonnet = oyna, matn, mayda tuzatish.

**Kim nima qiladi:** AI kod yozadi, botlar bilan tekshiradi, hujjatni yangilaydi. Sen telefonda sinaysan,
fikrlaringni to'plab bitta xabarda yozasan, do'konga qo'yasan.

---

## 1-bosqich. Qoidalar ✅

- [x] 1.1 Savdo, yo'l, xavf, buyurtma qoidalari (`karvon.gd`, `world.json`)
- [x] 1.2 Botlar bilan balans (`bots.gd`)
- [x] 1.3 Dizayn, ssenariy, dunyo va voqealar hujjatlari
- [x] 1.4 O'xshash o'yinlar va GitHub manbalarini o'rganish (`TADQIQOT.md`)
- [x] 1.5 Pul va savdo tizimi: xabar, buyurtma, qo'l tashlash, kira yuk, nasiya, ko'nikma
- [x] 1.6 Yo'l mantig'i: kunma-kun yurish, suv, obro', uchrashuv, 22 voqea, saqlash
- [x] 1.7 Muqaddimadan keyingi 1–2-bob va yon topshiriqlar mantig'i, botlar bilan oxirigacha

## 2-bosqich. Birinchi ochiq hudud

**Natija:** Zarafshon vohasida karvon bilan erkin yurasan. Bozor va hikoya hali yo'q.
**Kerakli hujjat:** `DUNYO.md`. Qoida yozilmaydi: hammasi `game/src/core/` da tayyor, sahna shuni chaqiradi.

**3D qanday yasaladi:** bulutda, telefondan turib. AI Blender'ni oynasiz, skript bilan ishlatadi
(`pip install bpy`), natijani Godot'da rasmga olib tekshiradi, GitHub APK yig'adi. Kompyuter faqat
yangi tayyor model olish yoki qo'lda chizish uchun yoqiladi. Kompyuter ekranini bosib ishlash yo'q: har
qadam skrinshot, limit ko'p ketadi. Haqiqiy FPS faqat telefonda o'lchanadi, bulutda videokarta yo'q.

- [x] **2.1 Loyiha va yig'ish** (Opus). Bo'sh 3D sahna. Push qilinsa, GitHub Actions brauzer versiyasi va
      Android APK yig'adi. *Tayyor:* havola yoki APK telefonda ochiladi, ekranda FPS ko'rinadi.
      *Natija:* telefonda ochildi, Adreno 710 da 60 FPS.
- [x] **2.2 Cho'l** (Opus). 128 metrli bo'laklar, qum tepalari, yo'l izi, chang ichida yo'qoladigan ufq.
      *Tayyor:* 1 800 metr uzilishsiz yuriladi, 30 FPS dan tushmaydi.
      *Natija:* uzilishsiz (`tests/ground.gd`), 30–50 ming uchburchak, 55–70 chaqiriq. Telefonda FPS hali o'lchanmagan.
- [x] **2.3 Karvonboshi va kamera** (Opus). Otda yurish va chopish, joystik, orqadan kamera (avtodromdagi
      `camera_rig.gd` asosida). *Tayyor:* bir qo'lda boshqarsa bo'ladi.
      *Natija:* chap bosh barmoq yetadi, kamera o'zi ergashadi. Joystik yuqoriga surib qo'yib yuborilsa,
      qulflanadi va karvon o'zi yuradi (`tests/ride.gd`).
- [x] **2.4 Tuya** (Opus). Ikki o'rkachli yengil model, yurish harakati, yuk va to'qim. Oqbosh ajralib
      turadi, o'yinchi uni minadi. *Tayyor:* 3 ming uchburchakdan oshmaydi, yaqindan ham tuyaga o'xshaydi.
- [x] **2.5 Karvon** (Opus). 4–20 tuya ortingdan izma-iz yuradi, to'xtaydi, dam oladi.
      *Tayyor:* burilish va tepalikda bir-biriga kirib ketmaydi.
- [x] **2.6 Kun, tun va bo'ron** (Opus). 2 daqiqalik sutka, yulduzli osmon, Yetti qaroqchi va Temirqoziq
      haqiqiy joyida, qum bo'roni. *Tayyor:* tunda shimolni yulduzdan topsa bo'ladi.
- [x] **2.7 Shahar to'plami** (Opus). 49 xil bino, devor, minora, rasta, daraxt (`assets/bino`). Devor va darvozalar
      yo'llarga qarab o'zi quriladi (`plan.gd`). *Tayyor:* zamonaviy narsa yo'q, bozor maydoni 100–137 ming
      uchburchak, 130–150 chaqiriq. Telefonda FPS hali o'lchanmagan.
- [x] **2.8 Joylar** (Opus). 28 joyning hammasi terilgan (`joylar.json`), 3-hudud ham. *Tayyor:* `tests/places.gd`: binolar
      bir-biriga va yo'lga kirmaydi.
- [x] **2.9 Qoidalarni ulash** (Opus). Quyosh botganda `Road.day_at`, qaroqchi uchrashuvi va voqea oynasi.
      *Tayyor:* 3D dagi hujum soni botlar natijasiga mos.
- [x] **2.10 Ovoz va sayqal** (Sonnet). Qo'ng'iroq, qadam, shamol, olov, 4× tezlik, tugma harakati.
      *Tayyor:* 4× da ham ovoz buzilmaydi, ovozni o'chirsa bo'ladi.
- [x] **2.13 Xotira va qotish** (Opus). Telefonda xotira oqishi (MSAA + rang tuzatish), shaharga kirishdagi qotish,
      suhbatdan keyin sahnada qolish. *Tayyor:* `tests/scenes.gd` shu xatolarni ushlaydi. Telefonda tasdiqlash kerak.
- [x] **2.14 Yangi yerlar** (Opus). Shahrisabz, Taxtaqoracha, Nasaf, Urgut, G'ijduvon, Nurota, ikkita yangi yo'l,
      5 yangi mol. *Tayyor:* botlar balansi saqlangan, `tests/places.gd` toza.
- [x] **2.15 Ot, eshak, arava va yo'lboshchi** (Opus). *Tayyor:* `tests/guide.gd`: yo'lboshchi karvonni hamma yo'ldan
      ikki tomonga o'zi olib o'tadi, o'yinchi ikkinchi o'rinda.
- [ ] **2.12 Uch xil sifat** (Opus). Yengil, yaxshi, yuqori (`quality.gd`), 2K model va tabiat tayyor, Windows nusxasi
      GitHub'da yig'iladi (`karvon-windows.zip`). Qoldi: videokartali kompyuterda sinash.
      *Tayyor:* desktopda soya, tuman va o'simlik to'liq, telefonda 30 FPS saqlanadi.
- [ ] **2.11 Telefon sinovi** (Opus). Oddiy va kuchli telefonda FPS, qizish, yuklanish vaqti.
      *Tayyor:* oddiy telefonda 20 daqiqa 30 FPS, yuklanish 15 soniyadan oshmaydi.

**O'tish sharti:** 4 GB xotirali telefonda 30 FPS **va** sen 10 daqiqa zerikmay yurasan. Zerikarli bo'lsa,
3-bosqichga o'tmaymiz: joylar va voqealar sonini shu yerda to'g'rilaymiz.

## 3-bosqich. Birinchi to'liq versiya

**Natija:** muqaddima, 1-bob va 2-bob boshidan oxirigacha o'ynaladi.
**Kerakli hujjat:** `SSENARIY.md`, `QOIDALAR.md`. Mantiq va matnlar tayyor, bu yerda oyna va sahnalar quriladi.

- [x] **3.1 Bozor oynasi** (Sonnet). Olish, sotish, foyda, narx sababi, buyurtma, kira yuk, nasiya, tuya,
      qo'riqchi, mesh.
      *Tayyor:* 15 ta qog'ozni olish yoki sotish 3 ta bosishdan oshmaydi.
- [x] **3.2 Xarita** (Sonnet). Kashf qilish, yo'l tanlash, kun, xarajat, xavf foizi, avto-yo'l.
      *Tayyor:* joylar `DUNYO.md` koordinatasida, avto-yo'l botlar bilan bir xil natija beradi.
- [x] **3.3 Saqlash** (Sonnet). `Karvon.to_save` ni faylga yozish: har shahar va tunashda o'zi. *Tayyor:* ilova o'chirilib qayta
      ochilsa, hammasi joyida.
- [x] **3.4 Qo'l tashlash sahnasi** (Opus). Dallol, uch xil yuz, uch tugma. *Tayyor:* 10 soniyadan
      oshmaydi, yuzdan kayfiyat bilinadi.
- [x] **3.5 Suhbat va kundalik** (Sonnet). `Story.journal`, `Story.endings` va gaplar oynasi, obro' va
      ko'nikma sahifasi. *Tayyor:* kundalik doim keyingi qadamni ko'rsatadi.
- [x] **3.6 Voqea oynasi** (Sonnet). `Events.text` va `Events.choices`. *Tayyor:* 22 voqeaning hammasi
      telefonda ochilib, tanlanadi.
- [x] **3.1b Yangi oynalar** (Opus). Karvon oynasi (shahar va yo'l), ikki qatorli bozor, savdo oynasi (surgich),
      karvonsaroyda olti karta, realistik mol rasmlari. *Tayyor:* `tests/windows.gd` hammasini bosib chiqadi.
- [x] **3.1c Birja ko'rinishi** (Opus). Karvon va bozor orasida yashil (olish) va qizil (sotish) strelkalar, 1, 5, 10 yoki
      hammasi; har narx yonida ▲ yoki ▼ foiz; savdo oynasida 21 kunlik narx chizig'i va boshqa shaharlar narxi.
      *Tayyor:* bitta mol 1 bosishda olinadi, bugun olingani shu narxda qaytadi (`tests/windows.gd`).
- [x] **3.2b Haqiqiy xarita** (Opus). Tog', cho'l, voha va daryolar haqiqiy joyida chizilgan rasm (`scripts/xarita.py`), shahar
      bosilsa yo'l kartasi ochiladi. *Tayyor:* 34 joyning rasmi va izohi bor, uzoq shaharga yo'l qaysi shahar orqali
      o'tishi aytiladi.
- [x] **3.2c Yo'lni o'tkazib yuborish** (Opus). Yo'lboshchi bilan yo'lda tugma: qolgan yo'l xaritada bir necha soniyada
      o'tadi, voqea va qaroqchida to'xtaydi. *Tayyor:* kun va xarajat o'zi yurgandagidek (`tests/guide.gd`).
- [x] **3.7 Muqaddima** (Opus). Birinchi 2 daqiqa: yulduz, otliqlar, bo'ron, "Qo'yib yubor" (`prologue.gd`).
      *Tayyor:* hech narsa tushuntirilmagan odam Samarqandga o'zi yetib keladi (`tests/prologue.gd`: hech narsa
      bosmagan ham yetadi). Odamda sinash 4.1 da.
### Mukammallashtirish rejasi (24-dekabr)

O'yin boshidan ko'rib chiqildi va o'xshash o'yinlar bilan solishtirildi (`TADQIQOT.md`, "Ikkinchi qarash"). Tartib: avval
o'yinchi ketib qoladigan joylar, keyin zerikadigan joylar, keyin bezak.

- [x] **3.13 Birinchi safar yo'l-yo'riqsiz tushunarli** (Opus). Hozir bosiladigan narsa yonib turadi: Odamlar, Savdo, qog'oz, xarita,
      Buxoro. Matnli dars yo'q. Yangi narsa birinchi chiqqanda bitta gap. *Tayyor:* sinov qo'li faqat yonib turgan joyni
      bosib, 1.1 ni tugatadi.
- [x] **3.14 Jangda qaror** (Opus). Uch marta dushman harakati ko'rinadi, o'yinchi javobini tanlaydi. To'g'ri o'qisa yutish ehtimoli
      oshadi, adashsa kamayadi. *Tayyor:* hech narsa bosmagan eski foizda qoladi, botlar balansi o'zgarmaydi.
- [x] **3.15 Qo'l tashlash 3D da** (Opus). Chizma yuz o'rniga bozordagi savdogar, kayfiyati yuzida. *Tayyor:* uch kayfiyat rasmda ajraladi.
- [x] **3.16 Voqealar ko'rinadi** (Opus). 22 voqeaning har birida o'z sahnasi: buyum, hayvon, odam (`data/sahna.json`).
      *Tayyor:* bo'sh cho'l fonida voqea qolmaydi.
- [x] **3.17 Yo'l tirik** (Opus). Qarshidan karvon, ot-aravali dehqon, yolg'iz otliq, qushlar. Karvon bilan salomlashsa, xabar eshitiladi.
      *Tayyor:* har kuni kamida bitta uchrashuv, telefonda FPS tushmaydi.
- [x] **3.18 Sahnalarning o'z o'yini** (Opus). 1.5 mash'ala bilan devor, 2.2 yulduz topish, 2.7 izdan yurish, 2.8 qo'ng'iroq ovozi,
      Y5 kurash. *Tayyor:* eplay olmagan ham hikoyada qotib qolmaydi.
- [x] **3.19 Pul ko'zga ko'rinadi** (Opus). Rustam karvonsaroyi S1, S2 va 2.9 dan keyin 3D da o'zgaradi; kundalikda har safarning
      foydasi yozilgan hisob daftari. *Tayyor:* uch bosqich uch xil ko'rinadi.
- [x] **3.20 Qolgan sahna o'yinlari** (Opus). 2.6 kecha ombori va Y1 qo'ylar (hisori qo'y modeli bilan).
      *Tayyor:* `tests/plays.gd` da bor.

- [x] **3.8 1-bob** (Opus). 1.1–1.7 va Y1 (To'rtko'z), Y2, Y5 ning yarmi.
      *Tayyor:* 4–6 safar, 30–40 daqiqada tugaydi.
- [x] **3.9 Qizilqum hududi** (Opus). 2-hududning 11 joyi, Amudaryo, kechuv.
      *Tayyor:* Buxorodan Xivaga ikkala yo'l bilan uzilishsiz boriladi.
- [x] **3.10 2-bob, birinchi yarmi** (Opus). 2.1–2.5.
      *Tayyor:* suvi tugagan yoki jangda yutqazgan o'yinchi ham 2.6 ga yetadi.
- [x] **3.11 2-bob, ikkinchi yarmi** (Opus). 2.6–2.9 va Y3, Y4, Y6, Y7, Y5 ning qolgani.
      *Tayyor:* to'qimni bergan ham, bermagan ham 2.9 gacha boradi.
      3.8–3.11 ni `tests/whole.gd` haqiqiy o'yinda (oyna, sahna, yo'l, jang bilan) ikki xil tanlov bilan boshidan 2.9 gacha yurib
      chiqadi. Bobning necha daqiqa ketishini odam o'lchaydi (2.11, 4.1).
- [x] **3.12 Tillar** (Sonnet). O'zbek, rus, ingliz. Bosh menyu va sozlamada tanlanadi, birinchi ochilishda qurilma tili olinadi.
      *Tayyor:* uch tilda ham matn tugma va oynaga sig'adi.

**O'tish sharti:** sen boshidan oxirigacha xatosiz o'ynab chiqasan.

## 3B-bosqich. Rivojlanish va sarguzasht (24-dekabr sinovidan keyin)

Mantiq va ssenariy: [RIVOJ.md](RIVOJ.md). Tartib o'zgarmaydi, har qismda sinov.

- [x] **3B.1 Martaba, ustaxona, o'z saroying, aslaha** (Opus). *Tayyor:* `tests/growth.gd`: botlar 23, 56, 142 va 341-kunda martabaga
      yetadi, pul keraksiz bo'lib qolmaydi. Oyna `screens/mulk.gd`, 3D saroy `world/inns.gd`.
- [x] **3B.2 Jang sahnasi** (Opus). Sanjarni o'yinchi boshqaradi: `src/battle/` (kod), `data/jang.json` (sonlar), `tests/jang.gd` (usta qo'l
      yutadi, faqat uradigan kech bosqichda qiynaladi, qarab turgan yutqazadi). Telefondagi FPS hali o'lchanmagan.
- [x] **3B.3 Topshiriqlar taxtasi** (Opus). Ov, kuzatuv, qidiruv, xazina, xat, katta buyurtma: `core/board.gd`, `data/taxta.json`,
      `src/game/errands.gd`, `world/spots.gd`, `ui/pointer.gd` (masofa va strelka), `tests/taxta.gd` oltitasini ham oxirigacha bajaradi.
- [x] **3B.4 Kunchiqar** (Opus). Toshkent, Qo'qon va 11 joy, uch yo'l, ikki kechuv, po'lat va atlas, 3-bob (10 topshiriq). *Tayyor:*
      `tests/story.gd` 30 o'yinning 30 tasida 3-bobni tugatadi, `tests/guide.gd` uch yo'lni ikki tomonga yuradi.
- [x] **3B.5 Shaharlar jonliroq** (Opus). Kirishda uchish (`screens/arrival.gd`, belgi joyi `joylar.json` dagi `belgi`), Oqsaroy peshtoqi va ikki
      maqbara (`yodgor.py`), Qo'qon saroying bilan birga uch bosqichda tiklanadi (`World.grow`).
- [x] **3B.6 Ikkinchi karvon** (Opus). `core/second.gd`, Mulk oynasining Saroy bo'limida; talansa, taxtaga "qaytar" topshirig'i chiqadi.
- [ ] **3B.7 Telefon sinovi va tuzatish** (Opus). O'yinchi 0.7.0 ni o'ynaydi: FPS (jang, Toshkent, dovon), jang qiyinligi, zerikkan joylari.
      *0.7.1:* 4× va qotirilgan dasta yangi kunda ham qoladi (`tests/tez.gd`), sekinlashsa sababi aytiladi, ilova ikonkasi (`manba/ikonka`).
- [x] **3B.8 Hunar chizig'i va hayvonlar** (Opus). H1, H2, H3, H3b, H4 (`tests/story.gd`), jayron va tulki (`world/wild.gd`, `tests/wild.gd`), ot razvedkasi
      (`core/scout.gd`, `play/scouting.gd`), ovozlar balandligi va halqalari o'lchandi (shox va bo'ri 5 dB pasaytirildi).

## 3C-bosqich. Kengayish (25-dekabr so'rovi)

Mantiq va ssenariy: [KENGAYISH.md](KENGAYISH.md).

- [x] **3C.1 Katta janglar** (Opus). Chap berish, buyruq, nayzachi, qalqonli, otliq, to'rt tur jang (`src/battle/`, `flights.gd`), `tests/jang.gd` hammasini
      usta va bo'sh qo'l bilan o'ynaydi.
- [x] **3C.2 Karvonga hujum** (Opus). `core/raid.gd`, `src/game/robbery.gd`, `tests/talon.gd`: uch xil karvon va yopiq darvozaning uch yo'li.
- [x] **3C.3 O'z qal'asi** (Opus). Besh qadam, sakkiz kasb, bozor, qamal, Q1-Q7: `core/fort.gd`, `src/game/lord.gd`, `world/forts.gd`,
      `screens/qala.gd`. `tests/qala.gd` balansni, `tests/qorgon.gd` o'yindagi yo'lini tekshiradi.
- [x] **3C.4 Sakkizinchi yulduz** (Opus). Bosh menyudan alohida o'yin, R1-R8: `core/outlaw.gd`, `src/game/band.gd`, `screens/den.gd`. `tests/suho.gd`: uch xil
      fe'lli botlar va o'yindagi yo'li.
- [x] **3C.5 Ko'p kishilik o'yin** (Opus). Birga himoya, Karvon va qaroqchi, Poyga: `src/net/`, `screens/party.gd`. Bitta Wi-Fi'da xonani o'zi topadi,
      uzoqdan kod bilan (`server/`). `tests/birga.gd` uch nusxada uch o'yinni oxirigacha o'ynaydi, biri o'chib qaytadi.
- [ ] **3C.6 Telefonlarda sinash.** Ikki-to'rt haqiqiy telefon bitta Wi-Fi'da; server qayerga qo'yilishini egasi hal qiladi.

## 4-bosqich. Odamlarda sinash

- [ ] **4.1** 5–10 tanish. Yonida jim o'tirasan, hech narsa tushuntirmaysan. Qayerda to'xtab qolganini yozasan.
- [ ] **4.2** Topilgan muammolar (Sonnet, qiyinlari Opus).
- [ ] **4.3** itch.io'da brauzer versiyasi, 30–50 notanish odam.
- [ ] **4.4** O'lchov: birinchi 2 daqiqada ketganlar, 1-bobni tugatganlar, ertasi kuni qaytganlar.

**O'tish sharti:** yarmidan ko'pi 1-bobni tugatadi. Bu chegara taxminiy, birinchi natijadan keyin aniqlashtiramiz.

## 5-bosqich. Chiqarish va davomi

- [ ] **5.1** Google Play sahifasi: ikonka, 6 skrinshot, 30 soniyalik video.
- [ ] **5.2** To'lov usuli (sen hal qilasan).
- [ ] **5.3** 4-bob va Qal'alar o'lkasi [2].
- [ ] **5.4** 5- va 6-bob, uch xil oxir [3].
- [ ] **5.5** Steam: Windows versiya, 100 $ to'lov.
- [ ] **5.6** `DIZAYN.md` dagi "Keyinga" ro'yxatidan bittadan.

---

## Limitni tejash qoidalari

1. Bitta suhbat, bitta vazifa. Tugagach yangi suhbat.
2. Kod to'g'ridan-to'g'ri GitHub'ga yoziladi, chatga ko'chirilmaydi.
3. Xato va fikrlar 5–10 tasi bitta xabarda, skrinshot bilan.
4. Raqam o'zgarsa, avval `scripts/test.sh`, keyin telefon.
5. Tayyor tekin model va ovoz bo'lsa, shuni olamiz. Litsenziyasi `LITSENZIYA.md` ga yoziladi.
