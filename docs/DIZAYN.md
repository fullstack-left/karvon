# Karvon: o'yin dizayni

**Nomi:** Karvon. **Kichik sarlavha:** Qirqinchi tuya.

**Bir gapda:** ochiq cho'lda o'z karvoningni yetaklaysan, arzon olib qimmat sotasan, qaroqchilardan
omon o'tasan va 40 tuyasi bilan yo'qolgan otangni qidirasan.

**Kim uchun:** telefonda sarguzasht, strategiya va simulyator yoqtirganlar. Bitta safar 3–6 daqiqa,
birinchi versiya taxminan 1,5–2 soat (4-bosqichda o'lchanadi).

| Hujjat | Ichida nima |
|---|---|
| [SSENARIY.md](SSENARIY.md) | Hikoya, qahramonlar, 5 bob, oxirlar |
| [DUNYO.md](DUNYO.md) | Ochiq dunyo xaritasi, joylar, vaqt, xavf, ob-havo |
| [VOQEALAR.md](VOQEALAR.md) | Qaroqchilar, obro', yo'l voqealari, yon topshiriqlar |
| [BOSQICHLAR.md](BOSQICHLAR.md) | Ish rejasi va joriy vazifa |

## O'yin sikli

1. **Shahar.** Narx va buyurtmalarni ko'rasan. Mol, tuya, qo'riqchi, suv olasan.
2. **Xarita.** Yo'l tanlaysan: uzoq va xavfsiz (soliqli), qisqa va xavfli yoki o'zing topgan yo'l.
3. **Ochiq dunyo.** Karvon oldida o'zing yurasan. Yo'ldan chiqib, joylarni kashf qilasan.
4. **Voqea.** Qaroqchi, bo'ron, uchrashuv. Har birida tanlov bor.
5. **Yangi shahar.** Sotasan, karvonni kuchaytirasan, hikoya bir qadam oldinga siljiydi.

## Zerikarli yuk tashish bo'lib qolmasligi uchun

1. **Qaroring yo'lda voqea chiqaradi.** Qisqa yo'l, postni aylanib o'tish, suvsizga yordam: har birining
   oqibati bor (20 ta voqea, to'rt guruhda obro').
2. **Yuk ham savol.** Og'iri sekinlashtiradi, yengil va qimmati qaroqchini chaqiradi.
3. **Yo'l tekin emas.** Ozuqa, suv, maosh, soliq. Yo'l cho'zilsa, foyda yo'lda yeyiladi.
4. **Tezlatsa bo'ladi.** 4× tezlik va avto-yo'l bor, lekin qaroqchi, post va bozorda boshqaruv senda.

Bularga hikoya va ochiq dunyo qo'shiladi:

- **Sir boshidan yoningda.** Kitob xaritasi birinchi daqiqadan minib yurgan tuyangning to'qimida.
- **Yulduz bilan yo'l topish.** Tunda Yetti qaroqchi va Temirqoziqni osmondan o'zing topasan.
- **Har 2–3 daqiqada yangi narsa:** joy, voqea, buyurtma yoki hikoya izi.

## Birinchi versiya

- **Hikoya:** muqaddima, 1-bob, 2-bob. 39 tuya topilishi va to'qim yorilishi bilan tugaydi.
- **Dunyo:** Zarafshon vohasi va Qizilqum, 24 joy.
- **Shaharlar:** Samarqand, Buxoro, Xiva. Bozor va 2–3 odam bilan suhbat, ko'cha bo'ylab yurish keyin.
- **Mollar:** tuz (og'ir, arzon), qog'oz, gilam, mo'yna, ipak (yengil, qimmat).
- **Tizimlar:** savdo, buyurtma, xavf, suv, obro', 12 voqea, 3 qaroqchi boshi, 7 yon topshiriq.
- **Maqsad:** 1 000 tangadan boshlab, 2 000 qarzni uzish va 10 000 ga saroyni qaytarish.

## Asosiy qoidalar

Raqamlar `game/data/world.json` da, mantiq `game/src/core/karvon.gd` da.

- **Xavf** = hudud xavfi × (0,5 + yuk/(yuk + 1500)) × (1 − 0,7 × qo'riqchi/(qo'riqchi + 4)),
  3–70% orasida. O'yinchi foizni oldindan ko'radi.
- **Muddatli buyurtma.** Shahar bitta molga 60% ko'p to'laydi, lekin 4–7 kun ichida. Busiz xavfsiz
  yo'l doim ustun bo'lardi.
- **Bozor to'yinadi.** Ko'p sotsang narx tushadi, kunlar o'tib tiklanadi.
- **Shahar buyurtma qilgan molini sotmaydi**, aks holda o'sha joyda olib-sotib tekin pul bo'ladi.
- **O'yin tugab qolmaydi.** Yutqazsang yuk kamayadi, pulsiz qolsang karvonsaroyda ishlaysan.

## Kelishilgan qarorlar

- Dunyo **ochiq**, lekin hududma-hudud ochiladi. Avval bitta kichik hudud chiroyli qilinadi.
- Jang boshida foiz bilan hal bo'ladi, taktik jang keyin.
- Avval Android va brauzer, keyin Windows (Steam).
- Kontrabanda: soliqsiz kumush va tuz. Giyohvand modda va qon yo'q, yosh chegarasi 12+.
- Ko'p o'yinchili rejim qilinmaydi.

## Versiyalar

| | 1-versiya | 2-versiya | 3-versiya |
|---|---|---|---|
| **Hikoya** | Muqaddima, 1–2-bob | 3-bob | 4–5-bob, uch xil oxir |
| **Dunyo** | Zarafshon, Qizilqum, Xorazm: 24 joy | Qal'alar o'lkasi: yana 4 joy | Butun xarita, yopiq Samarqand |
| **Savdo** | 5 mol, buyurtma, tamg'a | Meva (buziladi), chinni (sinadi), mish-mishlar | Kontrabanda, qora bozor, pora |
| **Qaroqchi** | To'lash, jang, gaplashish; 3 boshliq | Qochish (yuk tashlash); yana 2 | Saf tortib taktik jang; yana 2 |
| **Karvonboshi** | Hamrohlar, obro' | Ota ustoz bo'ladi, birinchi ko'nikmalar | To'liq daraxt: muzokara, iztoparlik, tungi yurish, tuya parvarishi |

## Keyinga

Shahar ichida yurish, yangi shaharlar (Toshkent, Qashqar, Hirot).
