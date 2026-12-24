---
name: karvon-tezlik
description: Karvon o'yinining tezligini o'lchash va yaxshilash. FPS, qotish, xotira, yuklanish yoki APK hajmi haqida gap ketganda, shader, o'simlik, odam, tuya, soya yoki har kadrda ishlaydigan kod o'zgarganda ishlatiladi.
---

# Tezlik

Tartib: o'lcha, bitta narsani tuzat, yana o'lcha, rasmni solishtir. Son yaxshilanmasa, o'zgarishni qaytar.

## O'lchash
- Sonlar: `game/tools/tezlik.gd` (ishlatilishi fayl boshida). 16 joy: menyu, shaharlar, yo'l, jang, gulxan, o'yinlar.
  - Oynasiz (`--headless --fixed-fps 60`): skript vaqti. Kamida 3 marta, eng yaxshisi olinadi.
  - Oyna bilan (`xvfb-run`, `opengl3`): chaqiriq, uchburchak, xotira. Papka berilsa, har joyning rasmi.
- Bir xil joyning rasmi nuqtama-nuqta bir xil chiqadi. Oldingi va keyingi rasmni solishtir: farq bo'lsa, sababini ayt.
- Serverda videokarta yo'q: chizish vaqti telefon vaqti EMAS. "mehnat" ustuni faqat shaderning og'irligini oldin-keyin solishtirish uchun.
- Haqiqiy FPS faqat telefonda: ekrandagi raqam va sozlamadagi `oxirgi.txt` qatori (`guard.gd`).
- `XDG_DATA_HOME=/tmp/...` qo'y, aks holda ikki nusxa bitta saqlangan o'yinni buzadi.
- Sinov: `game/tests/speed.gd` (chegaralar keng, faqat katta o'sishni ushlaydi).

## Byudjet (`docs/DUNYO.md`)
- 60 FPS da kadr 16,7 ms, 30 FPS da 33 ms. Skriptlar serverda 1 ms dan oshmasin (telefonda bir necha baravar sekin).
- Uchburchak: yengil 120 ming, yaxshi 180 ming va soyada yana 170 ming. 3D chaqiriq 150.

## Nima topildi
- Yaxshi darajada ishning eng katta qismi yer shaderi. U ikkinchi materialni faqat ko'rinadigan joyda o'qiydi.
- O't: yalang'och joydagi tup xaritani 14 emas, 3 marta o'qiydi; burchaklar umumiy (indeks). `sunlit` tushda va tunda yurmaydi.
- Chizish tartibi (`render_priority`): jonivor va bino 0, yer 1, suv va osmon 2, kesma barglar 3.
- Kamera ortidagilar siyrak qimirlaydi (`Quality "unseen"`, `CameraRig.sees`).
- Butun ekranni yopgan oyna `Cover` ni ishlatsin: ortida 3D chizilmaydi va dunyo hisoblanmaydi.
- `Journey.ride`, `Places`, `Heaven`, `Sound`: joy yoki vaqt o'zgarmagan bo'lsa, hisoblamaydi.

## Tuzoqlar
- Compatibility: MSAA bilan glow, rang sozlamasi yoki 3D masshtab birga yoqilmaydi (godot#126228, xotira oqadi).
- Shart ichida `texture()` emas, `textureGrad()`: hosila shartdan tashqarida hisoblanadi.
- Yangi material `Warm` da bir marta chizilsin, aks holda birinchi ko'ringanda qotadi. Tekshirish: toza `XDG_DATA_HOME` bilan
  `user://shader_cache` fayllari yuklanishdan keyin ko'paymasligi kerak.
- `exclude_filter` (`export_presets.cfg`): kod o'qiydigan fayl tushib qolmasin. `scripts/tekshir.py` qaraydi, lekin sinovlar
  loyiha papkasida ishlaydi, shuning uchun yig'ilganini ham och.
- O'simlik ekish vaqt bilan cheklangan (`Scatter.BUDGET`): band kompyuterda rasm olishdan oldin tugashini kut.

## Manbalar
- Godot, GPU: github.com/godotengine/godot-docs/blob/master/tutorials/performance/gpu_optimization.rst
- Adreno (faqat mavzular ro'yxati o'qildi: discard, vertexda rasm o'qish, LRZ): docs.qualcomm.com/doc/80-78185-2/topic/gpu.html
- Androidda sekinlashish, sababi aniqlanmagan (Swappy, kirish): github.com/godotengine/godot/issues/109251
