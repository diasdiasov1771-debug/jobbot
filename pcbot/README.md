# 🖥 PC Control Bot — kompyuterni telefondan boshqarish

Bu bot **kompyuteringizda** ishlaydi, siz esa telefondagi Telegram orqali buyruq berasiz.
Faqat sizning Telegram ID'ingiz qabul qilinadi — boshqalar uchun bot hech narsa qilmaydi.

## Imkoniyatlar
| Buyruq / tugma | Nima qiladi |
|---|---|
| 📸 Skrinshot, `/screenshot` | Ekran rasmini yuboradi |
| 📊 Holat, `/status` | CPU, RAM, disk, batareya |
| `/cmd <buyruq>` | Terminal buyrug'ini bajaradi (masalan `/cmd ipconfig`) |
| `/ls [papka]` | Papkadagi fayllar ro'yxati |
| `/get <fayl>` | Faylni telefonga yuboradi (50 MB gacha) |
| Fayl yuborish | Kompyuterdagi `Downloads` papkasiga saqlanadi |
| `/open <url/fayl>` | Sayt yoki faylni ochadi |
| 🔒 `/lock`, 😴 `/sleep` | Bloklash, uyqu |
| 🔄 `/restart`, ⛔ `/shutdown` | Qayta yoqish / o'chirish (30–60 soniya kechikish bilan) |
| ❌ `/cancel` | O'chirishni bekor qilish |

## Sozlash (Windows) — eng oson yo'l

1. **Python** o'rnating: https://www.python.org/downloads/ — **"Add Python to PATH"** belgisini qo'ying.
2. Telegram'da @BotFather → `/newbot` → token oling. Telefonda shu botga `/start` yozing.
3. ID'ingizni @userinfobot dan oling.
4. `pcbot` papkasini kompyuterga yuklab oling va **`install.bat` ni ikki marta bosing**.
   U token va ID'ni so'raydi, tekshiradi, kompyuter yonganda avtomatik ishga tushadigan qiladi
   va botni darhol fonda yoqadi. Telefonga `🟢 ... yoqildi` xabari keladi.

Token/ID `config.json` ga saqlanadi (GitHub'ga yuklamang). Muammo bo'lsa — `pcbot.log` faylini oching.

Bot o'zi:
- internet yo'q bo'lsa (kompyuter endi yonganda) to'xtamay qayta urinadi;
- xato bo'lsa 15 soniyadan keyin qayta ishga tushadi;
- eski nusxa ishlab qolgan bo'lsa uni to'xtatadi (`Conflict` xatosi bo'lmaydi);
- buyruq xato bersa Telegramga `⚠️ Xato` deb yozadi.

## Linux / macOS
```
pip install -r requirements.txt
export PC_BOT_TOKEN="..." PC_BOT_OWNER_ID="..."
python3 pc_bot.py
```

## ⚠️ Xavfsizlik
- `/cmd` kompyuteringizda istalgan buyruqni bajaradi. Tokenni **hech kimga bermang** va GitHub'ga yozmang.
- Token oshkor bo'lsa: @BotFather → `/revoke`.
- `PC_BOT_OWNER_ID` dan boshqa foydalanuvchilar rad etiladi.
