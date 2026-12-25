# AI yordamchilar uchun

Hamma qoida va fayllar xaritasi `CLAUDE.md` da. Qaysi AI bo'lsang ham, avval uni o'qi, keyin `docs/BOSQICHLAR.md` dagi "Joriy vazifa" ni.
Loyiha tajribasi ikki faylda: `.claude/skills/karvon-studiya/SKILL.md` (yangi narsa qo'shishdan oldin) va
`.claude/skills/karvon-tezlik/SKILL.md` (tezlik, shader, o'simlik, odam va tuyaga tegishdan oldin).

## Kompyuterda (Windows, VS Code)

1. Godot **4.7.2** (standard, .NET emas). Boshqa versiya `.scn` va import fayllarini o'zgartirib yuboradi.
2. Python 3 va Git. `scripts/*.sh` Git Bash terminalida ishlaydi (VS Code: Terminal, Select Default Profile, Git Bash).
3. Birinchi ochish: `godot --headless --path game --import` (bir necha daqiqa), keyin `godot --path game`.
4. Sinov: `sh scripts/test.sh /c/yo'l/Godot_v4.7.2-stable_win64_console.exe` (hammasi, 15-30 daqiqa) yoki oxiriga nomini yoz:
   `sh scripts/test.sh <godot> rules jang`. Sinov o'yinchining saqloviga tegmaydi: alohida papkada ishlaydi. Bitta sinovni qo'lda
   (`-s tests/...`) ishlatsang, ba'zilari saqlovni o'chiradi.
5. 3D manbalar (`manba/`): `pip install bpy numpy pillow`. O'yinning o'ziga kerak emas, tayyor fayllar `game/assets` da.

## Ish

- To'g'ridan `main` ga. Commit nomida `[apk]` bo'lsa, GitHub APK va Windows nusxasini yig'adi (Releases, "sinov"). Har pushda "Botlar" to'liq sinovni yuritadi.
- `game/data/*.json` ga matn qo'shish: `scripts/yoz.py` uch tilni birga yozadi va tekshiradi (misol fayl boshida).
- Do'kon rasmlari: `godot --path game --resolution 1920x1080 -s tools/dokon.gd -- /papka`.
- `*.keystore`, parol va kalitlar hech qachon repoga kirmaydi: repo ochiq.
- `muhit` va `sinov-0.7` shoxlari eski oraliq nusxalar, ishlari `main` da bor.
