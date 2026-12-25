# Ochiq dunyo

O'yinchi shahardan chiqib, istalgan tomonga yura oladi. Yo'l tavsiya, majburiyat emas. Dunyo
hududma-hudud ochiladi: har bob bitta yangi hudud. Cho'l buning uchun qulay: ochiq, lekin
to'ldirish arzon.

## O'lchamlar

- 1 birlik = 1 metr. **x** kunchiqarga, **y** shimolga. Markaz: Buxoro (0, 0).
- Chegara: x −2400…4500, y −1200…2200. Chegarada va hali ochilmagan hudud oldida bo'ron turadi, ortga qaytaradi.
- Yo'nalishlar haqiqiy xaritaga mos: Samarqand kunchiqarda, Xiva shimoli-g'arbda. Masofalar qisqartirilgan.

## Vaqt va tezlik

- **1 kun = 2 daqiqa:** 80 soniya kunduz, 40 soniya tun.
- **Karvon:** 5 m/s, ya'ni kuniga 600 m. O'yinchi Oqboshni minib, oldinda yuradi.
- **Ot (razvedka):** 10 m/s, 1.4 dan keyin. Karvon to'xtab kutadi, sen xohlagan joyga borib qaytasan.
- **4 baravar tezlik** tugmasi bor. Voqea, qaroqchi yoki yangi joy ko'rinsa, o'zi 1× ga qaytadi.
- Og'ir yuk sekinlashtiradi: yarmidan ko'p to'lsa, 30% gacha (`slow_when_full`).
- **Avto-yo'l:** bir marta o'zing o'tgan yo'lga keyin karvonni o'zi yuborsa bo'ladi. Kun, xarajat va xavf
  xuddi shunday hisoblanadi (`road.gd` dagi `depart` va `next_day`). Qaroqchi, voqea yoki yangi joy
  chiqsa, boshqaruv senga qaytadi.
- **Yo'lboshchi bilan:** xaritada yo'lboshchi yollansa, u oldinda yo'l bo'ylab ketadi, Oqbosh ortidan o'zi
  yuradi. O'yinchi karvonda **ikkinchi** va faqat tomosha qiladi. Tayoqcha bosilsa, jilov o'yinchida;
  qo'yib yuborilsa, yana ergashadi. Kun, voqea va qaroqchi odatdagidek (`guide.gd`, `beasts.gd`).
- **O'tkazib yuborish:** yo'lboshchi bilan yo'lda istalgan payt. Qolgan yo'l `Road.join` va `next_day` bilan hisoblanadi:
  bugungi yurilgan qism ikki marta sanalmaydi. Qaroqchi, voqea, topshiriq va mol so'ragan qishloqda to'xtaydi.
- **Arava va qum:** arava bor bo'lsa, qumda karvon sekinlashadi: har hududning `wheels` soni.
- **Yo'lsiz yurish:** yo'ldan chiqib, xohlagan tomonga ketsa ham har kuni xuddi shu qoidalar ishlaydi
  (`day_at`): yem, suv, xavf va voqea o'sha yerning hududiga qarab.
- **Qo'nish:** istalgan joyda to'xtab, tongni kutsa bo'ladi. Rabot va ovulda xavf yo'q. Ochiq cho'lda
  o'sha kunning xavfi qoladi, V09 va V11 shu paytda chiqadi.

## Yo'llar

| ID | Nuqtalar | Uzunlik | Kun |
|---|---|---|---|
| `shoh_yoli` | Samarqand → Dabusiya → Karmana → Raboti Malik → G'ijduvon → Vobkent → Buxoro | 2 857 m | 5 |
| `qum_yoli` | Samarqand → Qarnob qudug'i → Buxoro | 1 802 m | 3 |
| `kesh_yoli` | Samarqand → Taxtaqoracha dovoni → Shahrisabz | 928 m | 2 |
| `nasaf_yoli` | Shahrisabz → Nasaf → Buxoro | 2 093 m | 4 |
| `daryo_yoli` | Buxoro → Amul → (−1500, −600) → Tuyamo'yin → Hazorasp → Xiva | 4 158 m | 7 |
| `qizilqum` | Buxoro → Eski sardoba → Kechuv → Xiva | 2 403 m | 4 |
| `ilonotti` | Samarqand → (1726, 78) → (1850, 190) → (2010, 272) → Temur darvozasi → Mirzacho'l sardobasi → Chinoz → Toshkent | 2 309 m | 4 |
| `fargona_yoli` | Samarqand → (1726, 78) → (1850, 190) → (2010, 272) → Temur darvozasi → O'ratepa → Xo'jand qal'asi → Qo'qon | 2 764 m | 5 |
| `qamchiq_yoli` | Toshkent → Ohangaron → Qamchiq dovoni → Oqjar → Qo'qon | 1 369 m | 3 |

**Daryolar:**
- Zarafshon: (2100, 200) (1400, 760) (800, 1090) (450, 950) (150, 560) (−150, 250). Kechuvi yo'q,
  Buxorodan g'arbda qumga singib tugaydi: shimoliga shu yerdan aylanib o'tiladi.
- Amudaryo: (−500, −1000) (−680, −830) (−1450, −520) (−2020, 190) (−2060, 790) (−1790, 1190)
  (−1900, 1600) (−1950, 2100). Faqat Amul va Xiva kechuvidan o'tiladi. Kema 60 tanga, Xiva kechuvida
  Oqbosh bilan kelgandan pul olinmaydi.
- Sirdaryo: Farg'onadan Xo'jand yonidan o'tib, shimolga buriladi. Kemasi Chinoz va Oqjarda, pulsiz.
- Zarafshonning Samarqanddan yuqorisida bitta sayoz kechuv bor (`map.json` dagi `fords`): suv tuya tizzasidan, kema kerak emas.

**Tog'lar** `scripts/yer.py` dagi `TOG` ro'yxatidan: Nurota etagi va Molguzar (orasi Temur darvozasi), Turkiston, Qurama (Qamchiq), Chotqol,
Zarafshon tizmasi. Yo'l tizmani kesgan joyda dovon o'zi hosil bo'ladi.

**Xarita rasmi:** `scripts/xarita.py` haqiqiy uzunlik va kenglikdagi tizmalarni o'yin koordinatasiga egib chizadi
(`game/assets/ui/xarita/yer.webp`). Joylarning kichik rasmlari o'yin binolaridan olinadi (`tools/xarita_belgi.gd`),
izohi va yer nomlari `game/data/xarita.json` da. Yangi joy qo'shilsa, shu uchtasi ham yangilanadi.

## Kashf qilish

- Boshida xaritada faqat Samarqand, Buxoro, Shahrisabz va ular orasidagi yo'llar bor. Qolgani qum rangida.
- Joyga 150 m yaqin borilsa, xaritaga tushadi. Ko'rish nuqtasiga (**k**) chiqilsa, 500 m atrofi ochiladi.
- Uzoqdan belgi beriladi: minora, tutun, qushlar yoki kechasi olov. Ekranda strelka chiqmaydi.
- Topilgan rabot va ovul keyingi safarlarda dam olish joyi bo'ladi.
- Kundalikda "topildi: 7 / 30" hisobi turadi. Bir hududning hammasi topilsa, Oqboshga yangi bezak.

## Hududlar va xavf

Joy qaysi hududga kirishini yuqoridan pastga qarab, birinchi mos kelgan qator hal qiladi.

| Hudud | Qayerda | Xavf | Kun (N) | To'da, kishi | Suv ketadi |
|---|---|---|---|---|---|
| Shahar atrofi | istalgan shahardan 250 m ichida | 0 | – | – | yo'q |
| Shoh yo'li | yo'ldan 120 m ichida | 10 | 5 | 2–4 | yo'q |
| Daryo yo'li | yo'ldan 120 m ichida | 12 | 7 | 2–4 | yo'q |
| Dovon yo'li | yo'ldan 150 m ichida | 50 | 2 | 2–4 | yo'q |
| Nasaf dashti | yo'ldan 130 m ichida | 62 | 3 | 2–5 | ha |
| Ilono'tti yo'li [2] | yo'ldan 120 m ichida | 48 | 4 | 4–8 | ha |
| Farg'ona yo'li [2] | yo'ldan 120 m ichida | 16 | 5 | 3–6 | yo'q |
| Qamchiq yo'li [2] | yo'ldan 130 m ichida | 40 | 3 | 4–9 | yo'q |
| Chotqol etagi [2] | x > 3250 va y > 780 | 42 | 3 | 5–9 | yo'q |
| Farg'ona vodiysi [2] | x > 3250 va y ≤ 780 | 24 | 3 | 3–7 | yo'q |
| Mirzacho'l [2] | x 2150…3250 | 50 | 3 | 4–8 | ha |
| Qal'alar o'lkasi [2] | x ≤ −1000 va y > 1500 | 45 | 2 | 4–8 | ha |
| Xorazm qirg'og'i | Amudaryoning g'arbi | 25 | 3 | 2–4 | yo'q |
| Qizilqum | x ≤ 0, Amudaryoning sharqi | 62 | 4 | 3–7 | ha |
| Zarafshon shimoli | x > 0 va y > 300 | 25 | 3 | 2–4 | yo'q |
| Qarnob cho'li | x > 0 va y ≤ 300 | 50 | 3 | 3–6 | ha |

Yuk qiymatining har 2 500 tangasiga to'da yana 1 kishiga ko'payadi.

**Hujum tekshiruvi har kuni bir marta:** `kunlik = 1 − (1 − xavf)^(1/N)`. `xavf` formulasi
[QOIDALAR.md](QOIDALAR.md) da. Shunda butun yo'l bo'yicha ehtimol o'yinchi ko'rgan foizga teng chiqadi.
Yo'l cho'zilsa, xavfli kunlar ham ko'payadi.

*Misol:* Qizilqum, 3 000 tangalik yuk, 5 qo'riqchi: 4 kunlik o'tishga 37%, kuniga 11%.

## Suv

Qoidasi [QOIDALAR.md](QOIDALAR.md) da. Suv bor joylar: shaharlar, Raboti Malik, Qarnob qudug'i, Qarnob
ovuli, Amul, Hazorasp, Kechuv, Oq tepa. **Eski sardobada** ta'mirgacha faqat 1 kunlik suv bor. Suv tugasa,
eng yaqin suvga Oqbosh o'zi yetaklaydi.

## Ob-havo

| Hodisa | Qayerda | Kuniga | Ta'siri |
|---|---|---|---|
| Qum bo'roni | Qizilqum, Qal'alar | 12% | 40 soniya ko'rish 40 m, voqea V01 |
| Qum bo'roni | Qarnob | 8% | xuddi shunday |
| Yomg'ir | Zarafshon, 1-bobda (bahor) | 6% | yo'l loy, tezlik 30% kam |
| Tun | hamma joy | har kuni | Qizilqum va Qal'alarda kompas o'chadi, yulduz kerak |

## Joylar

Turlari: **sh** shahar, **r** rabot (karvonsaroy), **q** quduq yoki suv, **k** ko'rish nuqtasi, **x** xaroba,
**o** ovul, **y** Yetti qaroqchidan birining qarorgohi, **s** sirli joy. ★ bu yerda yulduz toshi bor.

### 1-hudud: Zarafshon vohasi (1-bob) [1]

| ID | Joy | Tur | x, y | Nima bor |
|---|---|---|---|---|
| `samarqand` | Samarqand | sh | 1800, −50 | Bozor, Registon, Nosirning do'koni |
| `rustam_saroyi` | Rustam karvonsaroyi | r | 1666, −76 | Uy. Onasi, bepul tunash. S1, S2 da tirilib boradi |
| `rasadxona` | Ulug'bek rasadxonasi | k | 1880, 120 | Uzoqdan ko'rinadi, 5-bobda ochiladi |
| `dabusiya` | Dabusiya qal'asi | r | 1400, 650 | Tamg'a posti, yo'l savdosi |
| `karmana` | Karmana | r | 800, 1000 | Yo'l savdosi, Y5 kurashi |
| `raboti_malik` | Raboti Malik | r q | 450, 850 | Otaning muhri (1.5), sardoba |
| `vobkent` | Vobkent minorasi | k | 150, 450 | Yuqoridan 500 m ochiladi, Y2 |
| `buxoro` | Buxoro | sh | 0, 0 | Bozor, Zumrad, Minorai Kalon |
| `gijduvon` | G'ijduvon bozori | o | 330, 660 | Yo'l savdosi, kulollar |
| `shahrisabz` | Shahrisabz | sh | 1560, −930 | Bozor: meva, bug'doy va sopol arzon |
| `taxtaqoracha` | Taxtaqoracha dovoni | k q | 1760, −520 | Buloq, yuqoridan 500 m ochiladi |
| `nasaf` | Nasaf qal'asi | r q | 700, −1010 | Dasht o'rtasida suv, yo'l savdosi |
| `urgut` | Urgut chinorlari | s ★ | 2010, −330 | Qari chinorlar tagida buloq |
| `nurota` | Nurota chashmasi | o q ★ | 620, 1650 | Shimoldagi tiniq chashma |
| `qarnob_qudugi` | Qarnob qudug'i | q | 900, −60 | Qum yo'lining o'rtasi |
| `qorovul_tepa` | Qorovul tepa | k x | 1300, 250 | Qulagan minora, Qarnob shu yerdan ko'rinadi |
| `benetnash_jari` | Bo'ri jari | y ★ | 700, −420 | Benetnash |
| `qarnob_ovuli` | Qarnob ovuli | o | 1200, −500 | Suv, tunash, Y1 |
| `tashlandiq_bog` | Tashlandiq bog' | s ★ | 950, 620 | Quruq hovuz ostida yo'lak |

### 2-hudud: Qizilqum va Xorazm (2-bob) [1]

| ID | Joy | Tur | x, y | Nima bor |
|---|---|---|---|---|
| `amul` | Amul kechuvi | r q | −700, −900 | Kema, tamg'a posti, yo'l savdosi |
| `tuyamoyin` | Tuyamo'yin darasi | y ★ | −2100, 150 | Tor dara, Mizar |
| `hazorasp` | Hazorasp qal'asi | r | −2150, 800 | Yo'l savdosi, Y3 "Ming ot" |
| `xiva` | Xiva | sh | −2000, 1330 | Bozor, Shokir, Hayvak qudug'i |
| `kechuv` | Xiva kechuvi | r q | −1750, 1180 | Kemachi |
| `eski_sardoba` | Eski sardoba | q x ★ | −900, 650 | 1 kunlik suv, Y7 ta'miri |
| `quruq_quduq` | Quruq quduq | q | −400, 250 | Qazilsa suv chiqishi mumkin (V03) |
| `oq_tepa` | Oq tepa va ovul | o k | −950, 1240 | Oyto'ldi, iz C |
| `qirq_tuya` | Qirq tuya vodiysi | s | −1200, 1240 | 2.8, ikki izdan keyin |
| `bori_qarorgohi` | Qora Bo'ri qarorgohi | y ★ | −600, 1100 | Dubhe (Qora Bo'ri), 2.4 dan keyin xaritada |
| `sarob_vodiysi` | Sarob vodiysi | s ★ | −1350, 700 | Voha sarobi, haqiqiysi bitta |

### 3-hudud: Kunchiqar (3-bob) [2]

| ID | Joy | Tur | x, y | Nima bor |
|---|---|---|---|---|
| `choponota` | Cho'ponota kechuvi | k | 1975, 185 | Sayoz kechuv, maqbara |
| `temur_darvozasi` | Temur darvozasi | y q | 2350, 400 | Tor dara, Ulug'bek yozuvi, 3.2 jangi |
| `mirzachol_sardoba` | Mirzacho'l sardobasi | q | 2800, 790 | Cho'l o'rtasidagi suv |
| `chinoz` | Chinoz kechuvi | r q | 3070, 1050 | Sirdaryo kemasi, tunash |
| `toshkent` | Toshkent | sh | 3400, 1400 | Bozor: po'lat, mo'yna, bug'doy arzon. Usta Botir, Temirxona |
| `konsoy` | Konsoy | y ★ | 3900, 1640 | Eski kumush koni, 3.3b hujumi |
| `ohangaron` | Ohangaron | o q | 3720, 1140 | Temirchilar qishlog'i, yo'l savdosi |
| `qamchiq` | Qamchiq dovoni | k q | 3980, 900 | Eng baland dovon, 3.7 |
| `oqjar` | Oqjar kechuvi | r q | 4110, 640 | Sirdaryoning yuqori kemasi |
| `qoqon` | Qo'qon | sh | 4150, 330 | Bozor: ipak, quruq meva arzon. Vayrona, sen bilan tiklanadi, Atlasxona |
| `xojand` | Xo'jand qal'asi | r o q | 3520, 400 | Tamg'a posti, qal'a, yo'l savdosi |
| `oratepa` | O'ratepa | r q | 2920, 150 | Tunash, suv |
| `zomin` | Zomin archazori | s q ★ | 2720, −60 | Archazor, buloq |

### O'z qal'asi uchun uch joy

Yo'ldan 96 metr narida, karvon doim yonidan o'tadi. Besh qadamning har biri tayyor yig'ilgan (`joylar.json` dagi `forts`, `world/forts.gd`).

| ID | Joy | Tur | x, y | Nima bor |
|---|---|---|---|---|
| `qala_bog` | Bog' qo'rg'oni | f | 1158, 680 | Suv mo'l, karvon kam |
| `qala_zomin` | Zomin qo'rg'oni | f | 2720, 343 | Karvon ko'p, qaroqchi ham |
| `qala_sarob` | Sarob qo'rg'oni | f | −1528, 928 | Tinch, suv oz |

### 4-hudud: Qal'alar o'lkasi (4-bob) [2]

| ID | Joy | Tur | x, y | Nima bor |
|---|---|---|---|---|
| `ayozqala` | Ayozqal'a | k x ★ | −1500, 1900 | 4.2 jumbog'i |
| `tuproqqala` | Tuproqqal'a | x ★ | −1800, 1780 | 4.3, sandiq |
| `jonbosqala` | Jonbosqal'a | y ★ | −1100, 1750 | Merak |
| `kohna_kanal` | Ko'hna kanal | s ★ | −1350, 1600 | Aliot, yer osti yo'li |

**Yulduz toshlari:** 12 ta. 1-versiyada 6, 2-versiyada 4, 3-versiyada 2 (Fekda, Megrez). Har biri kundalikda
osmonning bir bo'lagini yoritadi va 4.2, 4.3 jumboqlariga ishora beradi. Hammasi topilsa, Oqboshga
yulduzli yopinchiq.

### Uch iz bitta joyga olib boradi

Qirq tuya vodiysi (−1200, 1240) xaritada shunday topiladi:
- **Iz A:** Eski sardobadan shimolga 590 m (1 kun), kunbotarga 300 m.
- **Iz B:** Kechuvdan kunchiqarga 550 m (1 kunga yaqin).
- **Iz C:** Oq tepadan kunbotarga 250 m.

## Yo'l bo'yidagi mayda topilmalar

Har 300–400 metrda ko'zga tashlanadigan bitta narsa bo'lsin. Shunda cho'l bo'sh tuyulmaydi. Har topilma
bir martalik, 1-versiyada jami 30 ta.

| Topilma | Ehtimol | Mukofot |
|---|---|---|
| Ko'milgan sandiq | 35% | 20–80 tanga |
| Tashlandiq yuk | 25% | 2–4 ta tuz yoki qog'oz |
| Eski qabr toshi yoki yozuv | 20% | Kundalikka bir satr hikoya |
| Suv izi | 10% | Eng yaqin quduq xaritaga tushadi |
| Tuya suyaklari | 10% | Hech narsa. Faqat jimlik |

## Telefon uchun texnik chegara

- Yer bitta to'r: yaqinda mayda, uzoqda yirik halqalar, uzog'i chang ichida yo'qoladi. Yurganda hech narsa
  yaratilmaydi: to'r karvon bilan suriladi, ortda qolgan o'simlik oldinga ko'chadi (`terrain.gd`, `scatter.gd`).
- Relyef telefonda hisoblanmaydi. `scripts/yer.py` uni `map.json` dan oldindan `game/data/yer.bin` ga yozadi:
  har 4 metrda balandlik, yo'l, ko'kat, daryo bo'yi. Xarita o'zgarsa, skript qayta ishga tushiriladi.
- Oyoq ostidagi balandlik: `Ground.height(joy)`. Qayerda nima o'sishini `flora.gd` hal qiladi: Qizilqumda saksovul va juzg'un,
  Qarnobda yantoq va isiriq, Zarafshonda to'qay, terak va tut qatorlari. Rasm va shakllar manbasi `manba/tabiat`.
- Yengil darajada soya xaritasi o'chiq: u butun sahnani uch marta chizdiradi. Tuya va odam tagiga yumaloq soya
  qo'yiladi. "Yaxshi" va "yuqori" darajada haqiqiy soya bor (`quality.gd`).
- Ko'rish masofasi 350 m. Shahar va minoralar uzoqdan sodda soya bo'lib ko'rinadi.
- Bir kadrda: yengil darajada 120 ming uchburchak; yaxshi darajada rasmda 180 ming, soya xaritasida yana 170 ming (eng og'iri
  jang). 3D chizish chaqirig'i 150 tagacha, oynalar yana 40 ta (shaharda 90).
- Skriptlar: serverda bir kadrda 0,3–0,7 ms (`game/tools/tezlik.gd`), chegara `game/tests/speed.gd` da. Telefon bir necha
  baravar sekin, shuning uchun har kadrda o'zgarmagan narsa qayta hisoblanmaydi.
- Butun ekranni yopgan oyna (bozor, saroy, kundalik, xarita) ortida 3D chizilmaydi (`ui/cover.gd`).
- Kamera ortidagi odam va hayvon siyrak qimirlaydi (`Quality` dagi "unseen").
- Yaqin ko'rinadigan tuya 12 tagacha, qolgani yengil nusxa.
- Boshlang'ich sinov telefoni: 4 GB xotira. Shart: 30 FPS.

## Shahar qurish to'plami

49 xil bino `game/assets/bino` da, manbasi va o'lchamlari `manba/bino` da. Hammasi ikkita material: `rang` va `naqsh`.
Qaysi joyda nima turishi `game/data/joylar.json` da: `[model, x, y, burilish]`, x yo'l bo'ylab, y chapga.

- **Shahar devori** qo'lda chizilmaydi: `plan.gd` xaritadagi yo'llarni topib, har biriga darvoza qo'yadi, orasini devor
  va burj bilan yopadi. Yo'l o'zgarsa, darvoza ham ko'chadi.
- **Uylar** devor bo'ylab o'zi joylashadi, ko'chaga va maydonga chiqmaydi.
- **Bozor maydoni** (`view`, `stand`, `folk`): shahar oynasi ochilganda orqada shu maydon ko'rinadi.
- `places.gd` 44 metrlik katakdagi binolarni bitta to'rga birlashtiradi, uzoqdagisini sodda nusxa bilan almashtiradi.

Egasining Charxobod binolari ham tayyor (`python3 scripts/bino.py bino.blend papka`): keyin boy hovli va
karvonsaroy uchun ishlatiladi.
