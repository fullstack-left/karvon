# Eshak: hisobot

Skript bilan noldan yasalgan (ot skriptlari asosida), begona model yo'q. Ko'rinishi: `korinish.jpg` (Godot 4.7.2, gl_compatibility).

| Fayl | Nima |
|---|---|
| `eshak.glb` | `eshak_yaqin` 4 484, `eshak_orta` 1 484, `eshak_uzoq` 364 uchburchak; bitta skelet; +Z ga qaraydi, oyoq y=0 |
| `eshak_kulrang.png`, `eshak_qongir.png` | 1024, UV bir xil |
| `eshak_anjom.glb` + `eshak_anjom.png` (1024) | `toqim__egar` 156, `yugan__yugan` 150, `jilov__jilov` 48, `yuk_1__egar` 416 (ikki qop), `yuk_2__egar` 364 (xurjun, to'rva, qovoq idish). Jami 1 134 |
| `skript/hammasi.sh` | hammasini qayta yig'adi; `skript/sinov` rasm va oyoq sinovi |

O'lchami (to'rdan hisoblangan): yag'rin 1,14 m, quloq uchi 1,62 m, uzunligi 1,66 m.

| Klip | Uzunligi | Takror | Yer tezligi |
|---|---|---|---|
| `turish` | 6,0 s | ha | 0 |
| `yurish` | 0,867 s | ha | **1,4 m/s** |
| `yelish` | 0,533 s | ha | **3,2 m/s** |
| `hurkish` | 1,7 s | yo'q | 0 |

Tayanch tuyog' sirpanishi, Godot'da 120 Hz o'lchandi: yurish 1,1 sm/s, yelish 11 sm/s (joyidan ko'pi bilan 1,2 mm). Import'da animatsiya `optimizer/enabled = false` qilib o'lchangan.

## Ulash

1. Suyaklar otniki bilan bir xil: `orindiq`, `egar`, `yugan`, `boyinbog`, `jilov`. `chopish` klipi YO'Q: ot kodi uni so'rasa, `yelish` bering.
2. Anjom: `BoneAttachment3D.bone_name` = nomdagi `__` dan keyingi qism, `transform` = IDENTITY.
3. `yuk_1` va `yuk_2` bir joyda turadi: bir vaqtda faqat bittasi.
4. `jilov__jilov` faqat chavandoz bo'lganda ko'rsatiladi (aks holda uchi havoda qoladi).
5. Tezlik: `speed_scale = tezlik / 1.4` (yelishda `/ 3.2`). Aravaga qo'shganda `toqim` va yuklarni yashiring, `yugan` qolsin.

## Zaif joylari

- Yelishda old oyoq qo'ltig'ida teri cho'ziladi (x2,2). Chap va o'ng tomon bir xil. Yukning uzoq nusxasi yo'q.
- Qop arqonlari qop bilan to'qim orasida havodan o'tadi; juda yaqindan bilinadi. Telefonda FPS o'lchanmagan.
