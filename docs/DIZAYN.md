# Karvon: o'yin dizayni

**Nomi:** Karvon. **Kichik sarlavha:** Qirqinchi tuya.

**Bir gapda:** ochiq cho'lda o'z karvoningni yetaklaysan, arzon olib qimmat sotasan, qaroqchilardan
omon o'tasan va 40 tuyasi bilan yo'qolgan otangni qidirasan.

**Kim uchun:** telefonda sarguzasht, strategiya va simulyator yoqtirganlar. Bitta safar 3–6 daqiqa,
birinchi versiya taxminan 1,5–2 soat (4-bosqichda o'lchanadi).

| Hujjat | Ichida nima |
|---|---|
| [QOIDALAR.md](QOIDALAR.md) | O'yin qonunlari: narx, pul, xavf, jang, obro', ko'nikma |
| [SSENARIY.md](SSENARIY.md) | Hikoya, qahramonlar, 5 bob, oxirlar |
| [DUNYO.md](DUNYO.md) | Ochiq dunyo xaritasi, joylar, vaqt, hududlar |
| [VOQEALAR.md](VOQEALAR.md) | Qaroqchi boshliqlari, yo'l voqealari, yon topshiriqlar |
| [BOSQICHLAR.md](BOSQICHLAR.md) | Ish rejasi va joriy vazifa |
| [TADQIQOT.md](TADQIQOT.md) | O'xshash o'yinlar va GitHub'dan saboqlar |

## O'yin sikli

1. **Shahar.** Narx, buyurtma va xabarlarni ko'rasan. Mol, tuya, qo'riqchi, suv olasan, qo'l tashlaysan.
2. **Xarita.** Yo'l tanlaysan: uzoq va xavfsiz (soliqli), qisqa va xavfli yoki o'zing topgan yo'l.
3. **Ochiq dunyo.** Karvon oldida o'zing yurasan. Yo'ldan chiqib, joylarni kashf qilasan.
4. **Voqea.** Qaroqchi, bo'ron, uchrashuv. Har birida tanlov bor.
5. **Yangi shahar.** Sotasan, ko'nikma o'rganasan, saroyni tiklaysan, hikoya bir qadam oldinga siljiydi.

## Zerikarli yuk tashish bo'lib qolmasligi uchun

1. **Qaroring yo'lda voqea chiqaradi.** Qisqa yo'l, postni aylanib o'tish, suvsizga yordam: har birining
   oqibati bor (22 ta voqea, to'rt guruhda obro').
2. **Yuk ham savol.** Og'iri sekinlashtiradi, yengil va qimmati qaroqchini chaqiradi.
3. **Yo'l tekin emas.** Yem, suv, maosh, soliq. Yo'l cho'zilsa, foyda yo'lda yeyiladi.
4. **Tezlatsa bo'ladi.** 4× tezlik va avto-yo'l bor, lekin qaroqchi, voqea va bozorda boshqaruv senda. 4× va qotirilgan
   dasta o'yinchi o'chirmaguncha qoladi: yangi kun, post yoki suhbat ularni o'chirmaydi (`tests/tez.gd`).

O'xshash o'yinlardan olingan yana uch qoida ([TADQIQOT.md](TADQIQOT.md)):

5. **Har o'zgarishning sababi ko'rinadi.** Narx, xavf, soliq nega o'zgargani doim yozib turiladi.
6. **Pul biror narsaga aylanadi.** Saroy bo'lak-bo'lak qaytadi va ko'z oldingda tiriladi.
7. **Hikoya va savdo navbatma-navbat.** Har 1–3 safarda bitta hikoya qadami.

Bularga hikoya va ochiq dunyo qo'shiladi:

- **Sir boshidan yoningda.** Kitob xaritasi birinchi daqiqadan minib yurgan tuyangning to'qimida.
- **Yulduz bilan yo'l topish.** Tunda Yetti qaroqchi va Temirqoziqni osmondan o'zing topasan.
- **Qo'l tashlash.** Dallol qo'lingni silkitadi, savdogarning yuzini o'qiysan. Bunaqasi boshqa o'yinda uchramadi.

## Birinchi versiya

- **Hikoya:** muqaddima, 1-bob, 2-bob. 39 tuya topilishi va to'qim yorilishi bilan tugaydi.
- **Dunyo:** Zarafshon vohasi va Qizilqum, 24 joy.
- **Shaharlar:** Samarqand, Buxoro, Xiva. Bozor va 2–3 odam bilan suhbat, ko'cha bo'ylab yurish keyin.
- **Mollar:** tuz (og'ir, arzon), qog'oz, gilam, mo'yna, ipak (yengil, qimmat).
- **Tizimlar:** savdo, buyurtma, xabar, qo'l tashlash, kira yuk, nasiya, xavf, suv, obro', 4 ko'nikma, 22 voqea,
  3 qaroqchi boshi, 7 yon topshiriq.
- **Maqsad:** 1 000 tangadan boshlab, 2 000 qarzni uzish va saroyni 10 000 ga uch bo'lakda qaytarish.

## Balans qanday tekshiriladi

Botlar har pushda yuzlab o'yin o'ynaydi (`scripts/test.sh`). Shartlar:

| Shart | Hozir |
|---|---|
| Tasodifiy bosgan yutmaydi | 200 kunda 0% |
| Ehtiyotkor ham, tavakkalchi ham yetadi, o'ylagan tezroq | 10 000 tangaga 61, 49 va 43 kun |
| Yangi o'yinchi ham hikoyani tugatadi | 12–20 safar |
| Bir yo'lda ketma-ket qatnash shart emas | O'rtacha 3 safar |
| Hech bir mol keraksiz emas | Har biri safarlarning 10% idan ko'pida |
| Shaharning o'zida tekin pul yo'q | Hamma mol, buyurtma, xabar va qo'l tashlash bilan sinalgan |

## Kelishilgan qarorlar

- Dunyo **ochiq**, lekin hududma-hudud ochiladi. Avval bitta kichik hudud chiroyli qilinadi.
- Jangda o'yinchi Sanjarni o'zi yuritadi (0.6.0 dan); istamasa, qo'riqchilarga topshiradi, unda foiz hal qiladi.
- Avval Android va brauzer, keyin Windows (Steam).
- Kontrabanda: soliqsiz kumush va tuz. Giyohvand modda va qon yo'q, yosh chegarasi 12+.
- Asosiy hikoya yakka o'yinchi uchun. Do'stlar bilan uchta alohida o'yin bor (25-dekabr, `KENGAYISH.md`): hikoya va saqlangan safarga tegmaydi.
- **Karvon bitta oyna** (24-dekabr): shaharda ham, yo'lda ham hayvonlar, odamlar, yuk, tezlik va mollar bir joyda
  ko'rinadi, ostida ishlar qatori va katta "Yo'lga chiqish". Bozor: tepada karvon, pastda shahar, bir xil mol
  bir ustunda. Mol rasmlari chizilgan (realistik), tugma belgilari namat uslubida qoladi.
- **Narx birjadagidek o'qiladi** (24-dekabr): yashil ▲ odatdagidan qimmat, qizil ▼ arzon, yonida foiz. Karvon qatorida
  foiz olgan narxingga nisbatan foyda yoki zarar. Yashil strelka karvonga oladi, qizili bozorga sotadi.
- **Xarita haqiqiy O'rta Osiyo**: tizma, daryo va cho'llar o'z joyida, shaharlar o'yin masofasiga moslab siljitilgan. Borish
  uchun shaharning o'zi bosiladi.
- Yo'lboshchi yollangan safarni tomosha qilish shart emas: "O'tkazib yuborish" bor. Vaqt va xavf kamaymaydi.
- Tuyadan boshqa eshak, ot va ot arava olinadi. Yo'lboshchi yollansa, karvon o'zi yuradi, o'yinchi ikkinchi.

## Versiyalar

| | 1-versiya | 2-versiya | 3-versiya |
|---|---|---|---|
| **Hikoya** | Muqaddima, 1–3-bob | 4-bob | 5–6-bob, uch xil oxir |
| **Dunyo** | Zarafshon, Shahrisabz, Qizilqum, Xorazm, Shosh va Farg'ona: 43 joy | Qal'alar o'lkasi: yana 4 joy | Butun xarita, yopiq Samarqand |
| **Savdo** | 12 mol, eshak, ot, arava, buyurtma, xabar, qo'l tashlash, kira, nasiya | Meva buziladi, chinni sinadi, ombor | Kontrabanda, qora bozor, pora |
| **Qaroqchi** | To'lash, gaplashish, qochish, jang; 3 boshliq | Yana 2 boshliq | Saf tortib taktik jang; yana 2 |
| **Kengayish** (0.9) | Karvonga hujum, o'z qal'asi, Suho o'yini, do'stlar bilan uch o'yin | – | – |
| **Karvonboshi** | Hamrohlar, obro', 4 ko'nikma | Ota ustoz: har ko'nikmaga maxsus usul | (ikkinchi karvon 0.7.0 da bor) |

## Keyinga

Shahar ichida yurish, yangi shaharlar (Qashqar, Hirot).
