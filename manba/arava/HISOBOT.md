# Arava (Qo'qon arbasi): hisobot

Skript bilan noldan yasalgan. Ko'rinishi: `korinish.jpg` (Godot 4.7.2, gl_compatibility). Bitta material, `arava.png` 1024.
Manba: arba g'ildiragi 5–7 fut (1,5–2 m), temir shina o'rniga mix qoqilgan: https://www.geos.ed.ac.uk/~rsgs/ifa/gems/ecstuck.html.
Kegay soni (16), xomut va shoti tafsilotini manbadan tasdiqlay olmadik.

| Tugun | Uchb. | Izoh |
|---|---|---|
| `tana` | 370 | tub, panjara, shoti, o'q, aravakash ko'rpachasi |
| `gildirak_L`, `gildirak_R` | 416 x 2 | 16 kegay; markazi o'qda, X atrofida aylanadi |
| `xomut__egar` | 408 | bo'yinturuq, bel yostig'i, qayishlar |
| `yuk_1` / `yuk_2` / `yuk_3` | 340 / 134 / 320 | qoplar / sandiq va gilamlar / soyabon |
| `orindiq` | - | bo'sh tugun, `otirish` klipi uchun o'tirish sathi |
| `arava_uzoq`, `yuk_uzoq` | 290, 28 | g'ildirak bilan birga; yuk alohida |

Yaqin nusxa jami 2 404 (hamma yuk bilan).

| Metr | `arava.glb` (ot) | `arava_kichik.glb` (eshak, x0,73) |
|---|---|---|
| G'ildirak diametri | 1,90 | 1,39 |
| O'q hayvon markazidan orqada | **2,12** | **1,55** |
| Shoti uchi oldinda / arava oxiri orqada | 0,82 / 3,04 | 0,60 / 2,22 |
| `orindiq` (y, z) | 1,172, -1,50 | 0,856, -1,095 |

## Ulash

1. Arava tuguni hayvon bilan bir joyga, bir burilishda qo'yiladi (bosh nuqta = hayvon markazi, +Z oldinga).
2. G'ildirak: `rotation.x += tezlik * delta / radius` (radius 0,95 yoki 0,69), musbat = oldinga.
3. `xomut__egar` ni hayvonning `egar` suyagiga `BoneAttachment3D` bilan, transform = IDENTITY ulang; aks holda yurganda tanaga botadi. Ot va eshakniki har xil.
4. Eshakka `arava.glb` ni kichraytirmang, `arava_kichik.glb` ni oling (xomuti eshak bo'yniga o'lchangan).
5. `yuk_1` va `yuk_2` bir joyda: bittasi; `yuk_3` ikkalasi bilan ham bo'ladi. Uzoqda faqat `arava_uzoq` (+ `yuk_uzoq`), qolgan hamma tugun yashirin.

## Zaif joylari

- Arava bilan faqat `yurish` va `yelish`. Otning `chopish` ida dumi tubga kiradi (hisobda -1,60 m, tubning oldi -1,33 m).
- Aravakash qo'lidan otga jilov yo'q. Burilishda shoti hayvon bilan birga qattiq buriladi, bo'g'im yo'q.
- Egarli chavandozning oyog'i shotiga tegishi mumkin (tekshirilmagan): ot aravada bo'lsa, `egar` anjomini yashiring.
- Yaqin nusxa bir necha chizish chaqirig'i (tana, 2 g'ildirak, xomut, yuk). Telefonda FPS o'lchanmagan.
