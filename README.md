# ⚔️ BOY WEAPON MERGER

Tool GUI untuk merge multiple FiveM weapon meta files jadi satu package.

![Version](https://img.shields.io/badge/version-2.0-blue)
![Python](https://img.shields.io/badge/python-3.7+-green)

## ✨ Features

- 🎨 Modern Dark Theme UI
- 📁 Select multiple weapon folders sekaligus
- 🔄 Auto merge semua meta files
- 🛠️ Auto fix broken XML
- 📊 Real-time progress logging
- ✅ Detect duplicate weapons

## 📋 Meta Files Yang Disupport

- ✅ `weapons.meta`
- ✅ `weaponarchetypes.meta`
- ✅ `pedpersonality.meta`
- ✅ `weaponanimations.meta`

## 🚀 Installation

### Requirements
- Python 3.7+
- tkinter (biasanya dah include dengan Python)

### Cara Guna

1. **Run aplikasi**
   ```bash
   python weapon_meta_merger.py
   ```

2. **Pilih Folders**
   - Click "📁 Select Folders"
   - Pilih parent folder yang ada weapon folders
   - Guna Ctrl+Click untuk pilih multiple folders
   - Click "Add Selected"

3. **Generate Merged Package**
   - Click "⚡ Generate Merged Folder"
   - Pilih output directory
   - Tunggu merge siap
   - File merged akan ada dalam folder `COMBINED_WEAPONS`

## 📁 Contoh Struktur

**Sebelum:**
```
BOY-WEAPONS/
├── weapon_folder_1/
│   ├── weapons.meta
│   └── weaponarchetypes.meta
├── weapon_folder_2/
│   └── weapons.meta
└── weapon_folder_3/
    └── weapons.meta
```

**Selepas:**
```
BOY-WEAPONS/
└── COMBINED_WEAPONS/
    ├── weapons.meta (merged)
    ├── weaponarchetypes.meta (merged)
    ├── weaponanimations.meta (merged)
    └── pedpersonality.meta (merged)
```

## 🐛 Troubleshooting

### "XML declaration not well-formed"
✅ **Auto fixed** - Tool akan auto fix broken XML encoding

### "No files created"
- Pastikan source folders ada valid `.meta` files
- Check log window untuk error details
- Verify XML files tidak corrupt

### "Python not found"
- Install Python 3.7+ dari [python.org](https://www.python.org/downloads/)
- Check "Add Python to PATH" masa installation

## 📜 License

MIT License - Guna sesuka hati!

## 🙏 Credits

Made with ❤️ by Boyy for FiveM community

---

**⭐ Kalau tool ni berguna, jangan lupa star repo!**
