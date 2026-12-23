# Tuya modeli: hisobot

Ikki o'rkachli tuya noldan, skript bilan yasalgan. Begona model yoki rasm ishlatilmagan, litsenziya cheklovi yo'q.
Ko'rinishi: `korinish.png` (hamma kadr Godot 4.7.2, gl_compatibility'da olingan).

## Fayllar

| Fayl | Nima |
|---|---|
| `tuya.glb` | 3 xil nusxa, bitta skelet, 6 harakat, ichida `tuya_oddiy` rangi |
| `tuya_oddiy.png`, `tuya_oqbosh.png`, `tuya_toq.png` | 1024x1024 rang teksturalari (UV bir xil, almashtirsa bo'ldi) |
| `yuk.glb`, `yuk.png` | Egar, yuk, yugan, qo'ng'iroq: 10 ta alohida to'r, bitta 1024 tekstura |
| `manba/` | Skriptlar. `manba/hammasi.sh` hammasini qayta yig'adi, `tekshir.py` oyoq va yerni tekshiradi |

## Uchburchaklar

- `tuya_yaqin` 7 742, `tuya_orta` 2 484, `tuya_uzoq` 480.
- Yuk jami 2 452: namat 412, egar 326, toylar 268 x 2, meshlar 160 x 2, qo'ng'iroq 202, bo'yinbog' 96, yugan 420, arqon 140.
- Skelet: 28 ta harakatlanuvchi suyak, 1 ildiz, 7 ushlagich. Har nuqtada ko'pi bilan 4 suyak.

## Harakatlar (30 kadr/s)

| Nomi | Uzunligi | Takror | Yer tezligi |
|---|---|---|---|
| `turish` | 5,0 s | ha | 0 |
| `yurish` | 1,067 s | ha | **1,6 m/s** (qadam davri 1,71 m) |
| `yelish` | 0,6 s | ha | **5,0 m/s** (3,0 m) |
| `chok` | 3,5 s | yo'q | 0 |
| `yotish` | 5,0 s | ha | 0 |
| `turush` | 3,33 s | yo'q | 0 |

Boshqa tezlikda: `speed_scale = tezlik / 1.6` (yelishda `/ 5.0`). Godot'da o'lchandi: tayanch oyoq 2 sm/s dan kam sirpanadi.
Fayl ichida nomlar `-loop` bilan tugaydi, Godot import qilganda uni olib tashlab, takrorlashni o'zi yoqadi.

## Godot'da ulash

- Tuya **+Z** tomonga qaraydi.
- Nusxalar: `visibility_range` bilan yaqin 0-12 m, o'rta 12-45 m, uzoq 45 m dan (taklif, telefonda sinalmagan).
- Yuk nomi `nima__ushlagich`: `BoneAttachment3D.bone_name = ushlagich`, to'rning `transform` i birlik (IDENTITY) qilinadi.
- Ushlagichlar: `orindiq` (chavandoz, ikki o'rkach orasi, 1,75 m), `egar`, `boyinbog`, `qongiroq`, `yugan`, `arqon`, `arqon_orqa` (keyingi tuyaning arqoni).

## Manbalar

- O'lchamlar: 477 ta baktrian tuyasi o'lchovi, https://www.mdpi.com/2076-2615/15/21/3157 (yag'rin 1,81 m, bo'yin 1,10 m, bosh 0,46 m).
- Tayyor bepul va mos modelni topmadik. Eng yaqini: https://www.sketchfab.com/3d-models/bactrian-camel-low-poly-1fb4d897df2e4d12ab185302a36b3d5f
  (Nyilonelycompany, 27 ming uchburchak), lekin litsenziyasi CC BY-NC-SA: pullik o'yinga **mumkin emas**.

## Zaif joylari

- Jun chizilgan, alohida tolalar yo'q. Juda yaqindan kokil va soqol tutamlari yo'g'on ko'rinadi.
- Chap va o'ng tomon bir xil (tekstura ko'zguda takrorlanadi).
- `tuya_uzoq` da dum yo'q, soqoli qirrali: faqat uzoqdan ko'rsatiladi.
- Yotganda mesh (suv idishi) old oyoqqa tegib turadi.
- Yuk 10 ta alohida to'r, ya'ni bitta yukli tuya 11 ta chizish chaqirig'i. Karvondagi boshqa tuyalar uchun `egar` dagi oltitasini
  bitta to'rga birlashtirish kerak, aks holda 150 talik chegara tez to'ladi. Yukning yengil nusxasi ham yo'q.
- Chavandoz hali o'tqazib ko'rilmagan. Telefon va brauzerda FPS o'lchanmagan. Burilish va chopish harakati yo'q.
