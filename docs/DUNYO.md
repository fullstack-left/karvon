# Ochiq dunyo

O'yinchi shahardan chiqib, istalgan tomonga yura oladi. Yo'l tavsiya, majburiyat emas. Dunyo
hududma-hudud ochiladi: har bob bitta yangi hudud. Cho'l buning uchun qulay: ochiq, lekin
to'ldirish arzon.

## O'lchamlar

- 1 birlik = 1 metr. **x** kunchiqarga, **y** shimolga. Markaz: Buxoro (0, 0).
- Chegara: x −2400…2100, y −1200…2200. Chegarada va hali ochilmagan hudud oldida bo'ron turadi, ortga qaytaradi.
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
- **Yo'lsiz yurish:** yo'ldan chiqib, xohlagan tomonga ketsa ham har kuni xuddi shu qoidalar ishlaydi
  (`day_at`): yem, suv, xavf va voqea o'sha yerning hududiga qarab.
- **Qo'nish:** istalgan joyda to'xtab, tongni kutsa bo'ladi. Rabot va ovulda xavf yo'q. Ochiq cho'lda
  o'sha kunning xavfi qoladi, V09 va V11 shu paytda chiqadi.

## Yo'llar

| ID | Nuqtalar | Uzunlik | Kun |
|---|---|---|---|
| `shoh_yoli` | Samarqand → Dabusiya → Karmana → Raboti Malik → Vobkent → Buxoro | 2 856 m | 5 |
| `qum_yoli` | Samarqand → Qarnob qudug'i → Buxoro | 1 802 m | 3 |
| `daryo_yoli` | Buxoro → Amul → (−1500, −600) → Tuyamo'yin → Hazorasp → Xiva | 4 158 m | 7 |
| `qizilqum` | Buxoro → Eski sardoba → Kechuv → Xiva | 2 403 m | 4 |

**Daryolar:**
- Zarafshon: (2100, 200) (1400, 760) (800, 1090) (450, 950) (150, 560) (−150, 250). Kechuvi yo'q,
  Buxorodan g'arbda qumga singib tugaydi: shimoliga shu yerdan aylanib o'tiladi.
- Amudaryo: (−500, −1000) (−680, −830) (−1450, −520) (−2020, 190) (−2060, 790) (−1790, 1190)
  (−1900, 1600) (−1950, 2100). Faqat Amul va Xiva kechuvidan o'tiladi. Kema 60 tanga, Xiva kechuvida
  Oqbosh bilan kelgandan pul olinmaydi.

## Kashf qilish

- Boshida xaritada faqat Samarqand, Buxoro va Shoh yo'li bor. Qolgani qum rangida.
- Joyga 150 m yaqin borilsa, xaritaga tushadi. Ko'rish nuqtasiga (**k**) chiqilsa, 500 m atrofi ochiladi.
- Uzoqdan belgi beriladi: minora, tutun, qushlar yoki kechasi olov. Ekranda strelka chiqmaydi.
- Topilgan rabot va ovul keyingi safarlarda dam olish joyi bo'ladi.
- Kundalikda "topildi: 7 / 24" hisobi turadi. Bir hududning hammasi topilsa, Oqboshga yangi bezak.

## Hududlar va xavf

Joy qaysi hududga kirishini yuqoridan pastga qarab, birinchi mos kelgan qator hal qiladi.

| Hudud | Qayerda | Xavf | Kun (N) | To'da, kishi | Suv ketadi |
|---|---|---|---|---|---|
| Shahar atrofi | Samarqand, Buxoro, Xivadan 250 m ichida | 0 | – | – | yo'q |
| Shoh yo'li | yo'ldan 120 m ichida | 10 | 5 | 2–4 | yo'q |
| Daryo yo'li | yo'ldan 120 m ichida | 12 | 7 | 2–4 | yo'q |
| Qal'alar o'lkasi [2] | x ≤ −1000 va y > 1500 | 45 | 2 | 4–8 | ha |
| Xorazm qirg'og'i | Amudaryoning g'arbi | 25 | 3 | 2–4 | yo'q |
| Qizilqum | x ≤ 0, Amudaryoning sharqi | 62 | 4 | 3–7 | ha |
| Zarafshon shimoli | x > 0 va y > 300 | 25 | 3 | 2–4 | yo'q |
| Qarnob cho'li | x > 0 va y ≤ 300 | 50 | 3 | 3–6 | ha |

Yuk qiymatining har 2 500 tangasiga to'da yana 1 kishiga ko'payadi.

**Hujum tekshiruvi har kuni bir marta:** `kunlik = 1 − (1 − xavf)^(1/N)`. `xavf` formulasi
[QOIDALAR.md](QOIDALAR.md) da. Shunda butun yo'l bo'yicha ehtimol o'yinchi ko'rgan foizga teng chiqadi.
Yo'l cho'zilsa, xavfli kunlar ham ko'payadi.

*Misol:* Qizilqum, 3 000 tangalik yuk, 5 qo'riqchi: 4 kunlik o'tishga 40%, kuniga 12%.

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
| `rustam_saroyi` | Rustam karvonsaroyi | r | 1700, −80 | Uy. Onasi, bepul tunash. S1, S2 da tirilib boradi |
| `rasadxona` | Ulug'bek rasadxonasi | k | 1880, 120 | Uzoqdan ko'rinadi, 4-bobda ochiladi |
| `dabusiya` | Dabusiya qal'asi | r | 1400, 650 | Tamg'a posti, yo'l savdosi |
| `karmana` | Karmana | r | 800, 1000 | Yo'l savdosi, Y5 kurashi |
| `raboti_malik` | Raboti Malik | r q | 450, 850 | Otaning muhri (1.5), sardoba |
| `vobkent` | Vobkent minorasi | k | 150, 450 | Yuqoridan 500 m ochiladi, Y2 |
| `buxoro` | Buxoro | sh | 0, 0 | Bozor, Zumrad, Minorai Kalon |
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

### 3-hudud: Qal'alar o'lkasi (3-bob) [2]

| ID | Joy | Tur | x, y | Nima bor |
|---|---|---|---|---|
| `ayozqala` | Ayozqal'a | k x ★ | −1500, 1900 | 3.2 jumbog'i |
| `tuproqqala` | Tuproqqal'a | x ★ | −1800, 1780 | 3.3, sandiq |
| `jonbosqala` | Jonbosqal'a | y ★ | −1100, 1750 | Merak |
| `kohna_kanal` | Ko'hna kanal | s ★ | −1350, 1600 | Aliot, yer osti yo'li |

**Yulduz toshlari:** 12 ta. 1-versiyada 6, 2-versiyada 4, 3-versiyada 2 (Fekda, Megrez). Har biri kundalikda
osmonning bir bo'lagini yoritadi va 3.2, 3.3 jumboqlariga ishora beradi. Hammasi topilsa, Oqboshga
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

- Yer 128 metrli bo'laklarga bo'linadi (7×7 ta), uzog'i chang ichida yo'qoladi. Yurganda hech narsa
  yaratilmaydi: ortda qolgan bo'lak oldinga ko'chadi (`terrain.gd`).
- Relyef telefonda hisoblanmaydi. `scripts/yer.py` uni `map.json` dan oldindan `game/data/yer.bin` ga yozadi:
  har 4 metrda balandlik, yo'l, ko'kat, daryo bo'yi. Xarita o'zgarsa, skript qayta ishga tushiriladi.
- Oyoq ostidagi balandlik: `Ground.height(joy)`. Buta va o'tlar rasmini `scripts/osimlik.py` chizadi.
- Soya xaritasi o'chiq: u butun sahnani uch marta chizdiradi. Tuya va odam tagiga yumaloq soya qo'yiladi.
- Ko'rish masofasi 350 m. Shahar va minoralar uzoqdan sodda soya bo'lib ko'rinadi.
- Bir kadrda: 120 ming uchburchak, 150 ta chizish chaqirig'i, 15 ta material atrofida.
- Yaqin ko'rinadigan tuya 12 tagacha, qolgani yengil nusxa.
- Boshlang'ich sinov telefoni: 4 GB xotira. Shart: 30 FPS.

## Shahar qurish to'plami

Manba: egasining "Mashinalar shahri" loyihasidagi Charxobod shaharchasi (o'z skriptlari bilan yasalgan).
Butun shaharcha 3,85 million uchburchak va 307 material, telefonga to'g'ri kelmaydi. Shuning uchun tayyor
shahar emas, binolar alohida olinadi: `python3 scripts/bino.py bino.blend chiqish_papkasi`.

| Nusxa | Asli | Yaqin | Uzoq | Karvonda nima bo'ladi |
|---|---|---|---|---|
| `hovli` | 29 130 | 5 979 | 470 | Boy hovli, Rustam karvonsaroyi |
| `ayvonli_uy` | 5 996 | 2 500 | 245 | Uy, choyxona |
| `dokon` | 10 746 | 3 000 | 266 | Bozor do'koni, Nosirning do'koni |
| `madrasa` | 43 606 | 7 000 | 460 | Madrasa, katta karvonsaroy |
| `minora` | 25 982 | 4 000 | 377 | Shahar darvozasi ustidagi burj (soati olingan) |
| `darvoza` | 7 452 | 1 800 | 183 | Hovli va mahalla darvozasi |
| `devor`, `supa`, `ishkom` | 7 020 | 1 958 | 238 | Ko'chani to'ldirish |

- **Olib tashlandi:** asfalt, yo'l chizig'i, svetofor, soat, temir panjara, mashina ko'targich.
  Mashinalar, yo'l belgilari va bekat umuman olinmaydi.
- **Yo'l:** asfalt o'rniga bosilgan tuproq, chetida ariq. Bozor va Registonda pishiq g'isht.
- **Yetishmaydi, yangidan yasaladi:** dumaloq minora (Vobkent va Minorai Kalon), qal'a devori, Raboti Malik
  peshtoqi, sardoba gumbazi, quduq, bozor rastasi.
- **Shaharlar farqi:** Buxoro qumrang g'isht va kam koshin, Samarqand moviy koshin va gumbaz, Xiva paxsa
  devor va yog'och ustun.
- **Shahar budjeti:** bir kadrda yaqin nusxa 8 tagacha, 60 metrdan uzog'i `_uzoq` nusxa. **Soya qimmat:**
  sinov ko'chasi soyasiz 28 ming uchburchak va 18 chaqiriq, soya bilan 87 ming va 59. Shuning uchun soya
  faqat eng yaqin binolardan, bitta bosqichli (`SHADOW_ORTHOGONAL`) qilinadi.
- **Material:** jami ikkita, `rang` (nuqta rangi) va `naqsh` (koshin). Godot'da `rang` materialiga
  `vertex_color_use_as_albedo` yoqiladi, aks holda binolar oppoq chiqadi.
