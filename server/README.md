# Vositachi server

Do'stlar bitta Wi-Fi'da bo'lmasa, o'yin shu server orqali ulanadi: bittasi xona ochadi, 5 harfli kodni aytadi, qolganlar kod bilan kiradi.
Server o'yinni hisoblamaydi va hech narsa saqlamaydi, shuning uchun eng kichik (yoki bepul) server yetadi.

1. **Joylash.** Docker qabul qiladigan istalgan xosting: shu papkani ko'rsat, port 8080. Kompyuterda sinash: `pip install websockets && python3 vositachi.py`.
2. **Manzilni o'yinga yozish.** `game/data/birga.json` dagi `"server"`: `"wss://sening-manziling"` (sinovda `"ws://192.168.1.5:8080"`).
   Bo'sh bo'lsa, o'yinda "Internet orqali" tugmasi ko'rinmaydi.
3. **Tekshirish.** `python3 vositachi.py 8080` ishlab turganda: `godot --headless --path game -s tests/vositachi.gd`.

Cheklovlar: 500 xona, xonada 8 kishi, bitta xat 16 KB, soniyasiga 240 xat. Xona egasi chiqsa, xona yopiladi.
