# Kengayish: qal'a, qaroqchi yo'li, katta janglar, ko'p kishilik o'yin

> 25-dekabr, egasining so'rovi. Hammasi 0.9.0 da bor. Raqamlar `game/data/` da, bu yerda mantiq
> va ssenariy. Har qism `karvon-studiya` tekshiruvidan o'tgan: qaysi ustunga xizmat qiladi, tanlov haqiqiymi, pul qayerdan kirib, qayerga chiqadi.

| Qism | O'yinchi nimani his qiladi | Ustun | Versiya |
|---|---|---|---|
| Katta janglar | Buyruq beraman, chap beraman, otliq ustimga kelyapti | Yo'l xavfli | 0.9 |
| Boshqa karvonga hujum | "Olsam bo'ladi. Olaymi?" | Yo'l xavfli, savdo | 0.9 |
| O'z qal'asi | Cho'lda men qurgan shahar | Savdo, 15-asr | 0.9 |
| Sakkizinchi yulduz (qaroqchi bo'lib o'ynash) | O'sha kechani narigi tomondan ko'raman | Oila siri | 0.9 |
| Ko'p kishilik o'yin | Do'stim karvonini qo'riqlayapman yoki talayapman | Yo'l xavfli | 0.9 |

## 1. Katta janglar

**Yangi harakatlar.** *Chap berish:* 0,3 soniya zarba tegmaydi, 1,1 soniyada qaytadan. *Buyruq:* bitta tugma uch holatni almashtiradi:
**Saf** (tuyalar yonida turadi), **Hujum** (kimni ko'rsa, unga boradi), **Yonimda** (Sanjar bilan yuradi).

**Yangi dushmanlar.** *Nayzachi:* uzoqdan sanchadi, yaqiniga kirsang ojiz. *Qalqonli:* oldidan yengil zarba o'tmaydi, og'ir zarba yoki yondan
urish kerak. *Otliq:* chopib o'tib ketadi va qaytadi, o'q yoki og'ir zarba uni otdan yiqitadi. *Boshliq* yarim joni qolganda ikki odam chaqiradi va tezlashadi.

**Jang turlari.**

| Tur | Kim himoyada | Maqsad |
|---|---|---|
| Karvon himoyasi (bor) | Biz | Yukni bermaslik |
| Uya bosish (bor) | Ular | Hammasini yengish |
| Karvonga hujum | Ular: soqchi, nayzachi, qalqonli | Soqchilarni yengib, yukni olish |
| Qal'a himoyasi | Biz: devor, darvoza, minora | Darvoza yiqilmasin, ombor talanmasin |

## 2. Boshqa karvonga hujum

Karvonboshi ham talashi mumkin, lekin evaziga nomini beradi. Yo'lda o'tayotgan karvon yaqinlashsa, "Hujum" tugmasi chiqadi.

- **Oldin ko'rinadi:** yuki, qiymati, soqchilari, yutish ehtimoli va kimniki ekani.
- **Olinadi:** yutsang, yukning sig'gani. Yutqazsang, qo'riqchilarning bir qismi ketadi.
- **Badnomlik (0–100):** har hujum +15, ustiga har soqchi uchun +1. Amir muhri bosilgan karvon uchun hokimlar obro'si ham tushadi, qaroqchilarniki oshadi.
  Kuniga 1 kamayadi.
- **30 dan oshsa** postlar boj o'rniga ikki baravar oladi, savdogarlar buyurtma bermaydi. **60 dan oshsa** shahar darvozasi yopiq: jarima (badnomlik × 25
  tanga) yoki kechasi yashirincha kirish (50%, tutilsang jarima ikki baravar).
- *Nega doim foydali emas:* 5 ta hujum bitta shaharni yopadi, yopiq shahar esa ustaxona va saroy daromadini to'xtatadi.

## 3. O'z qal'asi

**Kimga:** Savdogar martabasidan. **Qayerda:** yirik shahardan uzoqda, uch joydan birini tanlaysan. Keyin o'zgarmaydi.

| Joy | Yaxshi tomoni | Yomon tomoni |
|---|---|---|
| Tashlandiq bog' (Zarafshon) | Suv mo'l: ekin 50% ko'p | Mehmon kam |
| Zomin etagi (Farg'ona yo'li) | Karvon ko'p: bozor 50% ko'p sotadi | Hujum tez-tez |
| Sarob vodiysi (Qizilqum) | Devor o'rnida qum: hujum ikki baravar kam | Suv kam, odam sekin keladi |

**Besh qadam:** O'tov, Qo'rg'oncha, Qal'a, Qal'a-qishloq, Shaharcha. Har qadam 3D da ko'rinadi: devor, darvoza, burj, uylar, rastalar, bog'.

**Odamlar.** Qal'a bo'sh turmaydi: yo'lda uchragan, qarzdan qochgan, usta izlagan odamlar keladi. Ularga uy, non va tinchlik kerak.
Joy bo'lsa va non yetsa, har 4 kunda bir oila keladi. Och qolsa yoki qal'a talansa, ketadi.

**Kasblar.** Har kasbga bino va odam kerak. Odam cheklangan, shuning uchun hammasiga yetmaydi: tanlov shu.

| Kasb | Bino | Kuniga beradi | Kerak |
|---|---|---|---|
| Dehqon | Ekinzor | 5 non | – |
| Kulol | Kulolxona | 0,5 sopol | – |
| To'quvchi | To'quvxona | 0,35 gilam | – |
| Temirchi | Temirchixona | 0,3 po'lat | – |
| Bog'bon | Bog' | 0,9 meva | – |
| Soqchi | Qorovulxona | Himoya 3 | 1 non ortiq |
| Tabib | Shifoxona | Yaralangan qo'riqchi 2 kunda tuzaladi, odam ketmaydi | – |
| Rastachi | Bozor | Ombordagi moldan kuniga 60 tangalik sotadi, 15% arzon | Mol |

**Pul qayerga chiqadi:** bino (400 dan 14 000 gacha), usta chaqirish (150), non yetmasa g'alla sotib olish. **Qayerdan kiradi:** bozor xazinasi va
o'zing olib ketib, katta shaharda qimmatroq sotadigan mol. O'zing sotsang ko'proq, bozor sotsa tashvishsiz.

**Hujum.** Boylik oshgan sari to'da keladi (18–35 kunda bir). Bir kun oldin chopar yetib keladi. Yaqinda bo'lsang (2 kun), borib o'zing himoya qilasan:
devor, darvoza va minorali jang. Bormasang, devor va soqchilar soni hal qiladi.

### Ssenariy: "Yulduz qo'rg'on"

| ID | Nomi | Nima bo'ladi | Tanlov |
|---|---|---|---|
| Q1 | Bo'sh yer | Samarqandda chol eski yer hujjatini ko'rsatadi: "Otang shu yerda qal'a qurmoqchi edi, uch joyni belgilagan" | Uch joydan biri |
| Q2 | Birinchi oila | Qarzdan qochgan kulol oilasi bilan. Orqasidan Nosirning odami keladi | Qarzini to'lash (300) yoki yashirish (hokim −0,5) |
| Q3 | Suv qayerda | Quduqchi uch joyni ko'rsatadi, bittasida chuchuk suv | Qarab topish |
| Q4 | Sobiq qaroqchi | Benetnashning odami soqchi bo'lmoqchi | Ishonish (kuchli soqchi, 20% xiyonat) yoki rad etish |
| Q5 | Birinchi qamal | Merakning odamlari | Qal'a himoyasi jangi |
| Q6 | Bozor kuni | Zumrad birinchi karvonni boshlab keladi | Boj olish yoki "ikki yil bojsiz" (odam tez ko'payadi) |
| Q7 | Nom | Odamlar yig'ilib, qal'aga nom qo'yadi | Yulduz qo'rg'on, Rustamobod yoki Oqbosh qal'a |

## 4. Sakkizinchi yulduz: qaroqchi bo'lib o'ynash

Bosh menyuda ikkinchi o'yin. **1446-yil yozi**, asosiy hikoyadan uch yil oldin. Yetti qaroqchining yonida ko'zga zo'rg'a ko'rinadigan sakkizinchi
yulduz bor: **Suho**. Qadimda ko'z shu yulduz bilan sinalgan. O'yinchi shu laqabni olgan yigit: yoqib yuborilgan ovuldan Mizar topgan bola.

**Halqa:** ayg'oqchi xabari (mo'ljal) → pistirma jangi → o'ljani bo'lish → uyada kuchayish.

| Son | Nima | Qanday o'zgaradi |
|---|---|---|
| **Odam** | To'da kattaligi, 40 gacha | Yollash 60 tanga, har kuni non |
| **Sadoqat** | 0–100. 25 dan past: kechasi odam ketadi | O'lja ulushi (30, 50 yoki 70%), yutqazish, och qolish |
| **Dahshat** | Katta mo'ljallar ochiladi | Har yutuq |
| **Quvg'in** | 100 da amir navkarlari uyani bosadi | Har hujum oshiradi, yashirinish kamaytiradi |

**Qoida (Qora Bo'riniki):** muhri yo'q kambag'al karvonga tegilmaydi. Tegsang bo'ladi, lekin sadoqat tushadi va hikoya boshqacha tugaydi.

| ID | Nomi | Nima bo'ladi |
|---|---|---|
| R1 | Suho | Mizar bolani sinaydi: osmonda nechta yulduz? Birinchi pistirma: tuz karvoni |
| R2 | Qora bozor | O'ljani kim oladi? Xaridorning barmog'ida Nosir sarrofning uzugi |
| R3 | Muhri yo'q karvon | Yo'lda oila: bir tuya, ikki bola. *Tanlov:* o'tkazish yoki olish |
| R4 | Fekda | Yangi kelgan yettinchi. Pulni ko'p sochadi. *Tanlov:* kuzatish yoki ishonish |
| R5 | Uch halqali xat | Shohmurodning buyrug'i: "Qirq tuyali karvonda Hirot oltini bor" |
| R6 | Qirq tuya | Bo'ron kechasi. Rustam bilan yuzma-yuz. Hech kim o'lmaydi, lekin oltin ham yo'q |
| R7 | Oq bosh | Suho bo'ronda yolg'iz ketayotgan oq boshli tuyani ko'radi. *Tanlov:* ushlash yoki yo'l berish. To'qimdagi chokni ham ko'radi |
| R8 | Sakkizinchi | Fekda sotqin. Qora Bo'ri aldanganini biladi. *Tanlov:* Fekdani quvish yoki o'zing ketish. Oxiri asosiy o'yinga ko'prik: uch yildan keyin Samarqandda bir yigit oq boshli tuyani yetaklab chiqadi |

**Nega ishlaydi:** asosiy hikoya buzilmaydi (4-bobgacha aytiladigan sir aytilmaydi: Rustamning tirikligi yo'q), lekin Qora Bo'rining so'zida
turishi, Nosirning uzugi va Fekdaning sotqinligi asosiy o'yinda boshqacha eshitiladi.

## 5. Ko'p kishilik o'yin

| Rejim | Kishi | Qoida |
|---|---|---|
| **Birga himoya** | 1–4 | Karvonni to'lqin-to'lqin qaroqchilardan himoya. Har to'lqindan keyin kuch tanlanadi. Hisob: to'lqin soni |
| **Karvon va qaroqchi** | 2–8 | Ikki tomon. Qaroqchilar besh tuyadan yukni olib qochadi, karvonchilar qaytaradi. Uch daqiqa, keyin joy almashadi. Bo'sh o'rinda botlar |
| **Poyga** | 2–8 | Ochiq dunyoda otda, belgidan belgiga |

- **Kod:** `game/src/net/` (`link` sim, `finder` xona qidirish, `party` xona, `arena` jang, `echo` mehmon ko'rgani, `race` poyga), sonlar `data/birga.json`.
- **Ulanish:** bitta Wi-Fi yoki telefon tarqatgan internet orqali. O'yin yaqindagi xonalarni o'zi topadi, manzil yozish shart emas.
- **Uzoqdan:** xona kodi bilan, vositachi server orqali (`server/README.md`). Server manzili bo'lmasa, bu tugma ko'rinmaydi. Brauzer versiyasida faqat shu yo'l ishlaydi.
- **Kim hisoblaydi:** xonani ochgan telefon. Qolganlari faqat barmoq harakatini yuboradi, shuning uchun natija hammada bir xil.
- **Uzilsa:** o'rnini bot oladi, o'yin to'xtamaydi. 60 soniya ichida qaytsa, o'z o'rniga qaytadi.

## Tartib

1. Jang (harakat, dushman, turlar) 2. Karvonga hujum 3. Qal'a 4. Sakkizinchi yulduz 5. Ko'p kishilik o'yin. Har biridan keyin sinov va APK.
