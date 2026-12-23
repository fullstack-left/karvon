# Binolar: hisobot

49 ta model, 97 ta GLB (`olov` dan boshqa hammasining `_uzoq` nusxasi bor), jami 6,8 MB. Hammasi `skript/` dagi kod bilan
chizilgan, tayyor model yoki surat olinmagan. Ro'yxat, o'lcham va joylar: `royxat.json`. Umumiy ko'rinish: `korinish.png`.

## Qayta yasash

```
python3 skript/naqsh.py naqsh.png && cp naqsh.png glb/     # koshin varag'i
/tmp/bv/bin/python skript/yasa.py [nom yoki uy_*]           # GLB'lar (hammasi 20 soniyacha)
python3 skript/royxat.py                                    # royxat.json
/tmp/bv/bin/python skript/tekshir.py [nom]                  # teshik va teskari yuzalarni topadi
```

## Godot'da

1. `glb/*` va `godot/*` ni `res://assets/bino/` ga qo'ying.
2. GLB'larni belgilab, Import > Import Script: `bino_import.gd`, Reimport. U hamma binoga bitta `rang.tres`, bitta `naqsh.tres`
   beradi (alangaga `olov.tres`) va soyani o'chiradi. Bu qadamsiz `rang` yuzalari oppoq chiqadi.
3. **Nuqta rangi sRGB yozilgan** (glTF qoidasi bo'yicha linear bo'lishi kerak edi). Sabab o'lchandi: Compatibility rendererda
   0,5 yozilgan rang ekranda ham 0,5 chiqadi, ya'ni linear yozilsa bino qorayib ketadi. Mobile rendererda to'g'ri chiqishi uchun
   materialda `vertex_color_is_srgb` yoqilgan. Boshqa dasturda (Blender) ranglar ochroq ko'rinadi, bu xato emas.
   Linear kerak bo'lsa: `asos.py` da `SRGB = False`.
4. `naqsh.png` ni GLB'lar tashqi fayl sifatida ishlatadi: ular bilan bir papkada tursin.
5. Uzoq nusxaga o'tish masofasi `royxat.json` da (`yaqin_nusxa_m`): uylar 60 m, devor 90 m, katta binolar 120-160 m.
6. Old tomon -Z, markaz yerda. Poydevor 1,5-2 m pastga kiradi, shuning uchun qiya yerda ham osilib qolmaydi.

**Devor yig'ish.** Har bo'lakning uchi bir xil: `qala_devori` x = ±10, `qala_darvoza` x = ±14, `qala_burchak` uchlari (+10, 0, 0) va
(0, 0, +10), shahar ichi shu ikki uch orasida. Burilish: old chap burchak 0°, old o'ng -90°, orqa o'ng 180°, orqa chap 90°.
Yopiq halqa yig'ib ko'rildi, chok ko'rinmaydi.

## Manbalar

| Bino | Manba | Nima olindi |
|---|---|---|
| Minorai Kalon | en.wikipedia.org/wiki/Kalyan_Minaret | bo'yi, past va tepa diametri, o'n qirrali poy, fonusda 16 ravoq |
| Vobkent | en.wikipedia.org/wiki/Vobkent_Minaret | diametrlar (6,19 / 2,81 / 3,66), 10 belbog', 10 ravoq |
| Raboti Malik | en.wikipedia.org/wiki/Rabati_Malik | ravoq eni 5,73, yulduzli o'yma ramka, tepasi ravoqcha bilan ulangan yarim ustunlar |
| Ulug'bek madrasasi | islamansiklopedisi.org.tr/ulug-bey-medresesi, web.mit.edu/4.614/www/madrasaulugh.html | 56 x 81 m, burchak minoralari, gumbazli burchak xonalar, feruza va lojuvard koshin |
| Toqi Zargaron | turkestantravel.com (trading-dome-toqi-zargaron) | katta gumbaz diametri 14 m, atrofida kichik gumbazlar |

Vikipediyadagi rasadxona sahifasi ochilmadi (ruxsat berilmadi), boshqa sahifada o'lcham yo'q edi.

## Taxmin va tiklash

- **Vobkent bo'yi** 38,7 m: ko'p kitoblardagi raqam (xotiradan). Yuqoridagi sahifada 40,3 m.
- **Rasadxona**: binoning faqat poydevori va sekstanti saqlangan. 46 m, 30 m, uch qavat topshiriqdan, ravoqlar soni, koshin va
  peshtoq taxmin.
- **Ulug'bek madrasasi**: peshtoq 34 m va minoralar 33 m xotiradan. Burchak gumbazlari hozir yo'q, tiklab qo'yildi.
- **Toqi Zargaron** 1569-70 yillarda qurilgan, o'yin esa 1449-yil. Shuning uchun fayl `gumbaz_toq` deb atalgan: o'sha turdagi chorsu.
- **Raboti Malik**: peshtoq eni 12 m, balandligi 14 m, devorning singan chizig'i taxmin.
- Qal'a darvozasi, rabotlar, sardoba (13 m), Xorazm qal'asi (Ayozqal'a turi, kichraytirilgan), kema va o'tov: umumiy bilim asosida,
  aniq o'lchov chizmasidan emas.

## Kamchiliklar

- Barglar shakldan yasalgan (shaffof rasm yo'q). 5 metrdan yaqinda qog'ozdek qirrali ko'rinadi.
- Uzoq nusxada g'isht va paxsa naqshi yo'q, 60 metrda almashganda sal seziladi. Fonga qarab `visibility_range` bilan yumshatish mumkin.
- Uzoq devor kunguralarining yon yuzasi yo'q: tepadan qaralsa bilinadi, yerdan ko'rinmaydi.
- Madrasaning hovlisi soddalashtirilgan, eshiklari ochilmaydi. Xona ichlari yo'q. Kirish mumkin: karvonsaroy va rabot hovlisi,
  bozor gumbazi, darvoza.
- Uylar to'rt xil: katta mahallada takror bilinadi, har xil burab qo'yish kerak.
- To'qnashuv shakllari yasalmagan. `royxat.json` da radius va o'tish yo'lining eni bor.
- Hozirgi chang 330 metrda hammasini yopadi: Kalon minorasi 200 metrdan ham juda oqarib ko'rinadi.
- Telefonda sinalmagan, faqat shu mashinada (Compatibility renderer, dasturiy chizish).
