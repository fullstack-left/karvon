# O'yin qonunlari

> Kod aynan shu qonunlarni bajaradi (`game/src/core/`), botlar har pushda tekshiradi. Raqamlar
> `game/data/` dagi JSON fayllarda. Pul tanga hisobida. Bu yerda aytilgan hamma narsa 1-versiyada bor.

## 1. Vaqt, yuk, tezlik

- Karvon kuniga **600 metr** yuradi. Shahardagi savdo vaqt olmaydi.
- Har tuya **10 og'irlik** ko'taradi. Boshida 4 tuya, ko'pi bilan 12 (tuyaxona qaytgach 20).
- Yuk yarmidan oshsa, karvon sekinlashadi: to'la karvon **30% sekin**. 4 kunlik yo'l 6 kun bo'ladi.
- Tuya 240 tangaga olinadi, 144 ga sotiladi. Oxirgi ikkitasi sotilmaydi.

**Boshqa hayvonlar** (`world.json` dagi `beasts`, kodda `beasts.gd`). Har biri bitta ishda yaxshi:

| Hayvon | Narxi | Yuk | Yem, kuniga | Ko'pi | Foydasi | Kamchiligi |
|---|---|---|---|---|---|---|
| Eshak | 95 | 4 | 1 | 6 | Eng arzon yuk joyi | Cho'lda suvni 6% ko'p ichadi |
| Ot | 320 | 0 | 3 | 3 | Xavf −8%, qochish va aylanib o'tish +7% | Yuk tashimaydi, suv +10% |
| Ot arava | 460 | 24 | 6 | 2 | Ikki yarim tuyacha yuk | Qumda sekin (Qizilqumda ikki baravar), suv +15%, qochish −5% |

Sotilganda narxining 60% i qaytadi. Jangda yutqazilsa, avval eshak, arava yoki ot ketadi, tuya emas.

**Yo'lboshchi.** Yo'l tanlashda yollanadi: kuniga 9 tanga, bir safarga. Karvonni o'zi boshlab boradi
(o'yinchi ikkinchi o'rinda), xavf 15% kamayadi. Oyto'ldi hamroh bo'lgach, bu tekin.

## 2. Narx

`narx = odatiy narx × xabar × bozor to'lishi`

- **Odatiy narx** har shaharda har xil: mol qayerda chiqsa, o'sha yerda arzon.

<!-- narxlar -->

| Mol | Og'irligi | Samarqand | Buxoro | Xiva | Shahrisabz | Toshkent | Qo'qon | Qaroqchiga qiziqligi |
|---|---|---|---|---|---|---|---|---|
| Tuz | 2 | 30 | 21 | **11** | 25 | 29 | 26 | × 0,5 |
| Qog'oz | 1 | **36** | 72 | 90 | 66 | 81 | 75 | × 0,7 |
| Gilam | 2 | 195 | **105** | 188 | 180 | 195 | 180 | × 1 |
| Mo'yna | 1 | 252 | 198 | 126 | 225 | **117** | 216 | × 1 |
| Ipak | 1 | 180 | 264 | 336 | 228 | 300 | **156** | × 1,4 |
| Bug'doy | 2 | 18 | 20 | 22 | **10** | 11 | 17 | × 0,3 |
| Quruq meva | 1 | 56 | 86 | 101 | 52 | 75 | **45** | × 0,5 |
| Sopol | 2 | 121 | 138 | 150 | **80** | 138 | 127 | × 0,7 |
| Ziravor | 1 | 336 | **238** | 336 | 350 | 392 | 364 | × 1,3 |
| Chinni | 2 | **240** | 320 | 400 | 336 | 432 | 288 | × 1,3 |
| Po'lat | 2 | 240 | 260 | 270 | 230 | **130** | 220 | × 0,8 |
| Atlas | 1 | 432 | 396 | 504 | 450 | 468 | **252** | × 1,5 |

<!-- /narxlar -->

- **Bozor to'lishi.** Har sotilgan mol narxni tushiradi, har olingani ko'taradi. Kuniga 12% tiklanadi.
  Narx odatiyning 20% idan past, 180% idan baland bo'lmaydi.
- **Sotuvchi haqi:** sotganda 6% kam olasan.
- **Narx tarixi:** bozor oxirgi 21 kunni eslaydi (`Karvon.history`). O'yin boshlanganda oldingi kunlar ham bor,
  birinchi kun narxi odatdagidan 16% gacha farq qilishi mumkin.
- **Har o'zgarishning sababi bor** va ekranda ko'rinadi: "to'y", "ko'p sotding", "buyurtma".
- Jo'nashdan oldin jami narx va **foyda** ko'rsatiladi (olgan narxingga nisbatan).

*Misol:* Samarqandda 10 ta ipak 1 914 tanga, 20 tasi 4 071. Xivada 10 tasi 2 956, 20 tasi 5 482.

## 3. Savdo kuni

- Bugun olgan molingni **shu shaharda bugun sotolmaysan**. Fikringdan qaytsang, olgan narxingda qaytarasan.
- Shahar buyurtma qilgan molini o'zi sotmaydi.
- **Qo'l tashlash.** Shaharda bir marta, bitta mol uchun. Dallol qo'llaringizni silkitadi, savdogarning
  yuziga qaraysan: qovog'i soliq (1–3%), oddiy (2–5%), xursand (3–7%). 2, 4 yoki 6% so'raysan. Ko'p
  so'rasang, "yo'q" deydi. Ikki marta "yo'q" bo'lsa, gap tugadi.

## 4. Buyurtma va va'da

- Har shaharda o'rtacha 7 kunda bitta buyurtma chiqadi: **60% qimmat** oladi, 4–7 kun kutadi.
- Boshida faqat o'zing turgan shaharnikini ko'rasan. Zumrad bilan tanishgach, hammasini.
- **Va'da berish** (boshqa shahardan): yana +5% va savdogarlar obro'si +0,5. Bajarmasang −1.

*Misol:* Xivada 8 ta ipak oddiy kuni 2 400, buyurtmada 4 040, va'da bilan 4 168 tanga.

## 5. Xabarlar

O'rtacha 3–4 kunda bitta chiqadi, bir vaqtda ko'pi bilan 4 ta. Karvonsaroyda 2 tasini, Zumrad bilan
hammasini eshitasan. Xabar **doim rost**, lekin sen yetguncha tugashi mumkin. Shuning uchun eng foydali
yo'l har safar boshqacha.

<!-- xabarlar -->

| Xabar | Yana qayerda | Ta'siri | Kun |
|---|---|---|---|
| Samarqandda katta to'y: gilam va ipak talash. | Buxoro, Xiva, Toshkent | gilam × 1,35, ipak × 1,3 | 8–12 |
| Samarqandga elchilar keldi. Sovg'aga ipak va mo'yna qidirishyapti. | Buxoro | ipak × 1,4, mo'yna × 1,25 | 7–11 |
| Siyobdagi qog'oz ustaxonasi yondi. Samarqandda qog'oz yo'q hisobi. | – | qog'oz × 1,7 | 9–14 |
| Buxoroda yangi madrasa ochildi, talabalarga qog'oz kerak. | Xiva | qog'oz × 1,5 | 9–14 |
| Tuz karvoni kelmadi. Samarqandda tuz ikki baravar qimmat. | Buxoro | tuz × 1,9 | 8–12 |
| Ko'lda tuz ko'p chiqdi. Xivada tuz suvtekin. | – | tuz × 0,55 | 8–12 |
| Samarqandga shimol savdogarlari keldi, mo'yna so'rab yurishibdi. | Buxoro | mo'yna × 1,4 | 7–11 |
| Ovchilar mo'ynani ko'p olib keldi. Xivada narxi tushdi. | – | mo'yna × 0,65 | 7–11 |
| Xitoydan katta ipak karvoni keldi. Samarqandda ipak arzon. | – | ipak × 0,65 | 7–11 |
| Gilamdo'zlar tayyor ishini chiqardi. Buxoroda gilam arzon. | – | gilam × 0,65 | 7–11 |
| Samarqand bozorida yong'in bo'ldi, do'konlar gilam va qog'ozsiz qoldi. | Buxoro, Xiva | gilam × 1,5, qog'oz × 1,3 | 8–12 |
| Samarqandda katta sayil: hamma narsa tez sotilyapti. | Buxoro, Xiva, Toshkent | tuz × 1,15, qog'oz × 1,15, gilam × 1,15, mo'yna × 1,15, ipak × 1,15 | 5–8 |
| Toshkentga dasht xonidan elchi keldi. Atlas va chinni qidirishyapti. | – | atlas × 1,4, chinni × 1,3 | 7–11 |
| Konlardan temir ko'p keldi. Toshkentda po'lat arzon. | – | po'lat × 0,65 | 7–11 |
| Shahrisabz bog'larida hosil mo'l. Quruq meva va bug'doy arzonladi. | Samarqand | quruq meva × 0,7, bug'doy × 0,7 | 8–12 |
| Qo'qonda yangi rasta quryaptilar. Po'lat va sopol talash. | – | po'lat × 1,4, sopol × 1,3 | 8–12 |
| Dovonda ko'chki tushdi. Qamchiq yo'li bir kunga uzaydi. | – | yo'l +1 kun | 7–11 |
| Ilono'tti yo'lida yangi to'da paydo bo'ldi. Karvonlar aylanib o'tyapti. | Qizilqum, Qarnob cho'li | xavf +14 | 8–12 |
| Hokim Ilono'tti yo'liga otliq chiqardi. Qaroqchilar jimib qoldi. | Qizilqum, Qarnob cho'li | xavf −22 | 8–12 |
| Shoh yo'lida tamg'achi almashdi: soliq ikki baravar. | Daryo yo'li | tamg'a × 2 | 8–12 |
| Amudaryo toshdi. Kemalar sekin, Daryo yo'li ikki kunga cho'zildi. | – | yo'l +2 kun | 8–12 |
| Oqsaroyda ta'mir boshlandi, ustalar ko'paydi. Shahrisabzda qog'oz va ziravor qimmatladi. | – | qog'oz × 1,45, ziravor × 1,3 | 8–12 |
| Buxoroda non qimmat: bug'doy yetib kelmayapti. | Xiva | bug'doy × 1,8, quruq meva × 1,25 | 8–12 |
| Hind karvoni keldi. Buxoroda ziravor arzon, chinni ham ko'p. | – | ziravor × 0,65, chinni × 0,85 | 7–11 |
| Buxoroda xumdonlar yorildi, sopol talash. | Xiva, Samarqand | sopol × 1,6, chinni × 1,15 | 8–12 |

<!-- /xabarlar -->

## 6. Yo'l bo'yidagi savdo

Dabusiya, G'ijduvon, Karmana, Nasaf, Amul va Hazorasp vaqti-vaqti bilan ozgina mol so'raydi va o'rtacha
narxdan **50% qimmat** oladi. Bu faqat uzoq, xavfsiz yo'llarda bor: ular sekin, lekin yo'l-yo'lakay savdo bo'ladi.

## 7. Kira yuk

Begona odam yukini haq evaziga tashish. **Pul kerak emas**, faqat bo'sh joy.

- Haqi: og'irlik × kun. 20 og'irlikni Buxoroga eltish 100 tanga. Shoshilinch bo'lsa 1,5 baravar.
- Yo'lda qancha qismi talansa, haqi shuncha kamayadi. Yarmi yo'qolsa yoki kechiksang, haq yo'q, obro' −0,5.

## 8. Nasiya

Savdogarlar obro'si +1 da 300, +2 da 800, +3 da 2 000 tangagacha mol olasan. Narxi 10% qimmat, muddati
12 kun. Kechiksang, birinchi kirgan shahringda puli olib qo'yiladi va obro' −1.

## 9. Xarajatlar

| Nima | Qancha |
|---|---|
| Yem | Har tuyaga kuniga 3, eshakka 1, otga 3, aravaga 6 |
| Yo'lboshchi | Kuniga 9, bir safarga |
| Qo'riqchi | Yollash 40, kuniga 3 |
| Mesh | 30, bir marta |
| Tamg'a | Yuk qiymatining 3%. Qog'ozi 10 kun, ko'rsatilgan yukkagina o'tadi |
| Postni aylanib o'tish | 35% ushlaydi: jarima 10%, hokimlar obro'si −1 |
| Kema (Amul) | 60 |

Pul yetmasa, qo'riqchilar ketadi. Yemga ham yetmasa, karvon 30% sekin yuradi.

## 10. Suv

- Boshida 3 kunlik. Har mesh +1 kun, ko'pi bilan 5 ta. Cho'lda kuniga 1 kunlik ketadi.
- Quduq, daryo va shaharda to'ladi. Eski sardobada ta'mirgacha faqat 1 kunlik suv bor.
- Suv tugasa: karvon 40% sekin yuradi, har kuni 1 qo'riqchi ketadi.
- Qizilqum 4 kun: sardoba bilan zo'rg'a yetadi. Bitta bo'ron chiqsa, meshsiz yetmaydi.

## 11. Xavf

`xavf = hudud xavfi × (0,2 + 1,3 × yuk / (yuk + 1500)) × (1 − 0,7 × qo'riqchi / (qo'riqchi + 3))`

Natija 3–70% orasida. *Yuk* = qiymati × qaroqchiga qiziqligi. Hudud xavfi `DUNYO.md` da. Bo'sh karvon hech kimga kerak emas, boy karvon chaqiradi.

| Yuk, tanga | Qo'riqchi | Shoh yo'li | Qarnob | Qizilqum |
|---|---|---|---|---|
| 0 | 0 | 3% | 10% | 12% |
| 1 000 | 0 | 7% | 36% | 45% |
| 1 000 | 5 | 4% | 20% | 25% |
| 3 000 | 5 | 6% | 30% | 37% |
| 8 000 | 10 | 6% | 30% | 37% |

- Bir hujumdan keyin **4 kun tinch**. Bir kunda hujum ham, voqea ham bo'lmaydi.
- Foizni jo'nashdan oldin ko'rasan va u aynan shu foiz.

## 12. Qaroqchi bilan uchrashuv

**1-qadam. Ufqda chang.** 10 soniya bor (Oyto'ldi bilan 30).
- *Saf tortish:* yutish ehtimoli +10%.
- *Aylanib o'tish:* 25% (Oyto'ldi bilan 45%), yarim kun ketadi. Tutilsang, saf tortishga ulgurmaysan.

**2-qadam. Yuzma-yuz.**
- *To'lash:* yuk qiymatining `50% − 35% × yutish ehtimoli`. Kuchli karvondan kam so'rashadi.
- *Gaplashish:* qaroqchilar obro'si +1 da 50% ehtimol bilan, +2 da doim to'lov yarmiga tushadi.
- *Qochish:* arzon va og'ir mol tashlanadi, karvon yarim bo'shaydi. 4 tuya bilan 50%, 12 tuya bilan 30%.
- *Jang:* `yutish = q^1,3 / (q^1,3 + t^1,3)`, q = qo'riqchi + 0,3, t = to'da. Bahrom bilan +10%.
  Bu foiz faqat jang qo'riqchilarga topshirilganda tashlanadi.
- *Jangni o'zi boshqarsa* (`data/jang.json`, `src/battle/`): oqibat ko'rgani bilan bir xil. Olib ketilgan har tuya yuki shuncha ulush
  yukni oladi (ko'pi `lost_most` 60%), yiqilgan qo'riqchilarning `stay_behind` 40% i qoladi, har yiqitilgan qaroqchi 25 tanga
  (martaba bilan ko'proq). Saf tortish, alam va Bahromning gapi qo'riqchilarni kuchaytiradi. Yutqazgach yuk ustiga hayvon ham ketishi mumkin.

| Qo'riqchi | 3 qaroqchi | 5 | 7 | 10 |
|---|---|---|---|---|
| 0 | 5% | 3% | 2% | 1% |
| 3 | 53% | 37% | 27% | 19% |
| 5 | 68% | 52% | 41% | 30% |
| 8 | 79% | 66% | 56% | 44% |
| 12 | 86% | 76% | 68% | 57% |

**3-qadam. Oqibat.**
- *Yutsang:* har qaroqchi uchun 25 tanga. 30% ehtimol bilan bitta qo'riqchi yaralanadi.
- *Yutqazsang:* yukning 50% i, qo'riqchilarning 30% i, 50% ehtimol bilan bitta hayvon ketadi.
- **Alam:** ketma-ket har yutqazishdan keyin yutish ehtimoli +15%. Omadsizlik cheksiz davom etmaydi.

## 13. Yo'l voqealari

Xavfli yerda har kuni 20% ehtimol, bo'ron alohida. Avval ko'rilmagani chiqadi, bittasi 10 kun ichida
qaytmaydi. Hammasi `VOQEALAR.md` da.

## 14. Obro'

To'rt guruh, −3 dan +3 gacha, boshida 0. Ekranda so'z bilan: −2 dan past *dushman*, −1…0 *begona*,
+1 *tanish*, +2 va yuqori *do'st*.

| Guruh | +1 | +2 | +3 | −2 va past |
|---|---|---|---|---|
| **Savdogarlar** | Nasiya 300, kafolat (2.6) | Nasiya 800, buyurtma +10% | Nasiya 2 000 | Olish 5% qimmat |
| **Ko'chmanchilar** | Quduqlar xaritada | Suv 1 kun ko'p yetadi | Cho'lda xavf 20% kam | Ovul suv bermaydi |
| **Hokimlar** | Tamg'a 2% | Tamg'a qog'ozi 20 kun | Shoh va Daryo yo'lida xavf yarmi | Tamg'a 4% |
| **Qaroqchilar** | Gaplashsa bo'ladi | Doim yarim to'lov | Qarnobda xavf yarmi | To'da 2 kishiga ko'p |

## 15. Ko'nikmalar

Tajriba = savdodan qilgan **foydang**. 400, 1 200, 2 800, 5 500, 9 500, 15 000 … tangada bitta ochko.
To'rt yo'l, har birida 3 daraja. Birinchi versiyada 6–7 ochko yig'iladi, ya'ni hammasiga yetmaydi.

| Ko'nikma | Har daraja nima beradi |
|---|---|
| **Muzokara** | Qo'l tashlashda +1%, tamg'a −0,7%, to'lov −6%, buyurtma +4% |
| **Iztoparlik** | Hujum xavfi −12%, aylanib o'tish va postdan yashirinish +10% |
| **Tungi yurish** | Og'ir yuk sekinlashtirishi −8% |
| **Tuya parvarishi** | Har tuyaga +1 joy, yem −10% |

## 16. Hech kim qotib qolmaydi

Pul va yuk 250 tangadan kam qolsa, o'yin uch yo'lni eslatadi: **kira yuk**, **tuya sotish**,
**karvonsaroyda ishlash** (5 kun, 150 tanga). Pul yetmagan to'lov mol bilan olinadi. O'yin "yutqazding" demaydi.

## 17. Halollik

- Ekrandagi foiz va aslidagi foiz bir xil. Yashirin aldash yo'q.
- O'yin istalgan joyda saqlanadi, qayta ochilganda xuddi shu joydan davom etadi.
- Pul tikiladigan o'yin yo'q: u yosh toifasini 13+ ga olib chiqishi mumkin.

## Yo'lovchilar

Yo'lda qarshidan karvon, dehqon, arava va chol, orqadan chopar keladi (`traffic.gd`). 15 metrdan yaqin kelgan bir marta salom beradi.
Kuniga bittasi, uzoqdan kelgani (karvon, arava, chopar), sen bilmagan bitta xabarni aytadi. Hech narsa so'ramaydi va bermaydi.

## Hisob daftari

Har darvozadan chiqishda boylik yoziladi (`ledger.gd`): pul, mol (olingan narxida), hayvonlar va meshlar (do'kon narxida), qarz va
saroyga to'langani. Shuning uchun tuya olish yoki saroyga to'lash "zarar" bo'lib ko'rinmaydi. Ikki yozuv orasidagi farq bitta safar foydasi.

## Topshiriqlar taxtasi

Karvonboshi martabasidan boshlab har shaharda 2–3 qog'oz, 8–12 kun turadi; bir vaqtda uchtasi olinadi (`data/taxta.json`).

- *Uya:* yo'ldan 120–260 m chetda. Bosilsa, haqini istagan shahar beradi; qaytarilsa, ertaga yana urinish mumkin.
- *Mehmon:* yo'lning ikkinchi kuni albatta hujum bo'ladi. Jang yutqazilsa, mehmon ham ketadi. To'lab qutulsa, mehmon qoladi.
- *Yo'qolgan karvon:* uch joyning biri. Izdan adashmay borsa to'liq haq, adashsa yarmi.
- *Xarita parchasi:* narxi haqning 12% i. Ikki belgining teng o'rtasi; 35% ida boshqa to'da ham shu yerda.
- *Xat:* yo'l kuni + 1. Yarimdan og'ir karvon ulgurmaydi. *Katta buyurtma:* bozor narxidan 20% qimmat, bo'lib topshiriladi, bozorni to'ldirmaydi.

Muddati o'tgan yoki voz kechilgan topshiriq o'sha guruh obro'sidan 0,5 oladi, bajarilgani 0,5 qo'shadi. Haq martaba bilan o'sadi:
420, 950, 1 900, 3 400 tanga atrofida.

## Razvedka

Karvonda ot bo'lsa, kuniga bir marta, kechgacha. Sanjar otda bayroqli tepaga chopadi (10 m/s, 42 soniya).

- Shu kechaning qur'asi o'sha payt tashlanadi, ehtimol o'zgarmaydi: faqat oldindan bilasan (`scout.gd`).
- Qaroqchi bo'lsa: *ustiga bosish* (30% kam odam jangga ulguradi), *aylanib o'tish* (aniq, yarim kun ketadi) yoki *tayyor turish*.
- 27 metrdan yaqin borsang, sezib qolishadi va o'sha zahoti hujum qilishadi.

## Boshqa karvonga hujum

Yo'lda karvon, dehqon yoki arava 32 metrdan yaqin o'tsa, "Hujum" tugmasi chiqadi (`raid.gd`, `src/game/robbery.gd`, sonlar `data/qaroqchi.json`).

- *Oldin ko'rinadi:* yuki, narxi, soqchilar soni, yengish ehtimoli va muhri. Jang rejimi: "karvon".
- *Badnomlik (0-100):* hujum 15, har soqchi uchun yana 1, kambag'al dehqon 22. Kuniga 1 kamayadi. Savdogar obro'si 0,5, muhrli yukda hokim obro'si 1 tushadi.
- *30 dan:* boj ikki baravar, yangi buyurtma berilmaydi. *60 dan:* darvoza yopiq: tovon (badnomlik × 25 + olingan mol narxining 40% i),
  kechasi kirish (50% + har tungi yurish darajasi 10%, tutilsa tovon ikki baravar) yoki qaytib ketish.
- *Uch kun:* hujumdan keyin yo'l huvillaydi, hech kim ehtiyotsiz o'tmaydi.
- *O'lchov* (`tests/rules.gd`): bitta hujum martabaga qarab 2 300-5 800 tanga beradi, yarmidan ko'pi tovonga qaytib ketadi.

## O'z qal'asi

Savdogar martabasidan, Q1 dagi hujjat bilan, uch joydan birida (`fort.gd`, sonlar `data/qala.json`, o'yindagi yurishi `src/game/lord.gd`).

- *Besh qadam:* 1 200, 3 500, 8 000, 18 000 va 40 000 tanga. Joy: 6, 12, 20, 32, 48 kishi.
- *Non:* har kishi kuniga 1, soqchi 2. Dehqon 5 (joyiga qarab 4-7,5). Yetmasa xazinadan sotib olinadi, xazina bo'sh bo'lsa har kuni bir oila ketadi.
- *Hunar:* bir kishi kuniga 0,5 sopol, 0,33 gilam, 1,1 meva yoki 0,33 po'lat. Binoning har darajasi 4 kishiga ish beradi.
- *Bozor:* rastachi ombordan kuniga 95 tangalik mol sotadi, narxi 15% arzon. O'zing olib ketib sotsang, qimmatroq.
- *Hujum:* 2-qadamdan, 18-35 kunda bir (Zominda tez-tez, Sarobda ikki baravar kam). Soni: 3 + 2 × qadam + boylikka qarab yana 6 gacha.
  `qaytarish = h^1,8 / (h^1,8 + t^1,8)`, h = devor + soqchi × 2,2 + odam × 0,08. Yutqazilsa ombor va xazinaning 30% i va 12% odam ketadi.
- *Chopar* ikki kun oldin keladi. 2 800 metrdan yaqin bo'lsang, uch qo'riqchi bilan otda yetib borib, darvoza oldidagi jangni o'zing boshqarasan.
- *O'lchov* (`tests/qala.gd`): hammasi 125 ming tanga turadi, 170 kun atrofida o'zini qoplaydi, oxirida kuniga 1 250 tanga beradi.

## Suho: qaroqchi yo'li

Alohida o'yin (`outlaw.gd`, `src/game/band.gd`, `screens/den.gd`, sonlar `data/qaroqchi.json` dagi `suho`). Suho ham `Karvon`: odami `guards`, yuk tuyasi `camels`.

- *Sadoqat (0-100):* yutuq +3, teng bo'lish +5, ko'pini yigitlarga berish +14, o'ziga olish -10, kambag'alni talash -18, och qolish kuniga -9.
  25 dan pastda har kecha bir odam ketadi.
- *Dahshat:* yutuq +5 (muhrli +8). Oshgani sari karvon ham, soqchi ham ko'payadi. "Yarmini tashlab ket" ehtimoli shunga qarab.
- *Quvg'in:* karvon +17 (muhrli +24), uyada kuniga 2-5 kamayadi, yo'lda 0,4 barobar. Yo'lda navkar uchrashi mumkin, 95 dan oshsa uyani bosishadi.
- *Pistirma:* soqchining 30% i ulgurmaydi, kechasi 45% i. Yo'ldan o'tayotgan karvonda hamma uyg'oq.
- *Uya:* to'rt qadam (bepul, 900, 2 800, 7 000), 8-34 kishi. Xaridor narxning 60% ini beradi.
- *O'lchov* (`tests/suho.gd`): adolatli boshliq hikoyani 40 kun atrofida tugatadi, ochko'z boshliqning odami tarqab ketadi, shafqatsizning uyasi tez-tez bosiladi.

## Ikkinchi karvon

Ulug' savdogar martabasidan, ikki shaharda o'z saroying bo'lsa (`second.gd`, sonlar `data/mulk.json`). Sarmoya: 5 000, 15 000 yoki 40 000.
Karvon ikki saroy orasida o'zi qatnaydi, borib kelishi yo'l uzunligiga qarab.

- *Norqul sarbon:* har borib kelganda sarmoyaning 6% i, talanish 3%. *Davron chavandoz:* 12% va 14%. Foyda har safar 0,6–1,4 barobar o'zgaradi.
- Foyda ikki uchidan birida olinadi yoki karvon butunlay qaytariladi. Boylik hisobiga (martaba) sarmoya ham kiradi.
- Talansa, sarmoyaning 35% i ketadi va taxtaga "qaytar" topshirig'i chiqadi: uyani topib bossang, mol qaytadi.
