# Do'konga chiqarish: Google Play

> Hamma matn, rasm va fayl shu yerda va `dokon/` papkasida tayyor. Akkaunt, to'lov va kalit faqat sendan.
> Talablar 25-dekabr 2026 da tekshirilgan: yangi ilova Android 16 (API 36) ga mo'ljallangan bo'lishi shart, bizniki shunday.

## Sen qiladigan ishlar (tartib bilan)

1. **Akkaunt:** play.google.com/console, bir martalik to'lov. Shaxsiy akkaunt bo'lsa, Google yangi ilovani avval yopiq sinovdan o'tkazishni so'raydi:
   sinovchilar ro'yxatini oldindan yig'.
2. **Kalit** (bir marta, kompyuterda, Java o'rnatilgan bo'lsa):
   `keytool -genkeypair -v -keystore upload.keystore -alias karvon -keyalg RSA -keysize 2048 -validity 10000`
   Fayl va parolni ikki joyda saqla. Repoga qo'yma.
3. **Sirlar:** GitHub, repo, Settings, Secrets and variables, Actions. Uchta sir: `KALIT_BASE64` (faylning base64 ko'rinishi), `KALIT_PAROL`, `KALIT_NOMI`
   (`karvon`). Windows'da base64: `certutil -encode upload.keystore kalit.txt` (birinchi va oxirgi qatorini olib tashla).
4. **Yig'ish:** Actions, "Do'kon", Run workflow, versiya raqami 1. Tugagach, sahifa pastidan `karvon-aab` ni yukla.
5. **Sahifa:** pastdagi matnlar va `dokon/` dagi rasmlar. Maxfiylik siyosati havolasi kerak: `dokon/maxfiylik.html`.
6. **So'rovnomalar:** pastdagi "Javoblar" bo'limi.

**Ilova nomi (paket):** `uz.karvon.oyin`. Birinchi yuklashdan keyin hech qachon o'zgarmaydi. Boshqasini xohlasang, `.github/workflows/dokon.yml` dagi
`PAKET` ni undan oldin almashtir.

## Sahifa matni

**O'zbekcha**

- Nomi: `Karvon: Ipak yo'li`
- Qisqa: `15-asr Ipak yo'li. Karvon yurit, savdo qil, qal'a qur, otangni izla.`
- To'liq: `dokon/matn_uz.txt`

**Русский**

- Nomi: `Karvon: Шёлковый путь`
- Qisqa: `Шёлковый путь XV века. Веди караван, торгуй, строй крепость, ищи отца.`
- To'liq: `dokon/matn_ru.txt`

**English**

- Nomi: `Karvon: Silk Road Caravan`
- Qisqa: `15th-century Silk Road. Lead a caravan, trade, build a fort, find your father.`
- To'liq: `dokon/matn_en.txt`

## Rasmlar (`dokon/`)

| Fayl | Nima | O'lcham |
|---|---|---|
| `ikonka-512.png` | Ilova belgisi | 512 × 512 |
| `sarlavha.png` | Sahifa tepasidagi rasm | 1024 × 500 |
| `rasm_1..8.jpg` | Skrinshotlar: yo'l, savdo, jang, qal'a, shahar, xarita, Suho uyasi, poyga | 1920 × 1080 |

## Javoblar (Play Console so'rovnomalari)

| Savol | Javob |
|---|---|
| Ma'lumot yig'iladimi? | Yo'q. Hech narsa yig'ilmaydi va yuborilmaydi |
| Hisob (akkaunt) kerakmi? | Yo'q |
| Reklama | Yo'q |
| Ilova ichida sotib olish | Hozircha yo'q |
| Zo'ravonlik | Bor, yengil: qilich jangi, qonsiz, yiqilgan tizzalaydi |
| Qo'rqinchli, qimor, giyohvand modda, so'kinish | Yo'q |
| Yosh | 12+ (so'rovnoma o'zi belgilaydi) |
| Kimlar uchun | 13 yoshdan katta. Bolalar bo'limiga qo'yilmaydi |
| Toifa | O'yin, Sarguzasht |
| Teglar | Sarguzasht, Strategiya, Ochiq dunyo, Tarixiy |
