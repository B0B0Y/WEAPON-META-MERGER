# ⚔️ FiveM Weapon Meta Merger

A modern, user-friendly GUI tool to merge multiple FiveM weapon meta files into one combined package.

![Version](https://img.shields.io/badge/version-2.0-blue)
![Python](https://img.shields.io/badge/python-3.7+-green)
![License](https://img.shields.io/badge/license-MIT-orange)

## ✨ Features

- 🎨 **Modern Dark Theme UI** - Beautiful VSCode-inspired interface
- 📁 **Multi-Folder Selection** - Select multiple weapon folders at once
- 🔄 **Automatic Merging** - Combines all meta files intelligently
- 🛠️ **XML Fixing** - Automatically fixes broken XML encoding declarations
- 📊 **Real-time Progress** - Live logging of merge process
- ✅ **Duplicate Detection** - Prevents duplicate weapons in merged output
- 🎯 **Smart Detection** - Supports multiple weapon meta structures

## 📋 Supported Meta Files

The tool merges the following meta files:
- ✅ `weapons.meta` - Weapon definitions and properties
- ✅ `weaponarchetypes.meta` - 3D model definitions
- ✅ `pedpersonality.meta` - NPC personality weapon assignments
- ✅ `weaponanimations.meta` - Animation definitions

**Note:** `contentunlocks.meta`, `loadouts.meta`, and `pickups.meta` are skipped by default.

## 🚀 Installation

### Requirements
- Python 3.7 or higher
- tkinter (usually comes with Python)

### Steps

1. **Clone the repository**
```bash
git clone https://github.com/YOUR_USERNAME/fivem-weapon-meta-merger.git
cd fivem-weapon-meta-merger
```

2. **Run the application**
```bash
python weapon_meta_merger.py
```

No additional dependencies required! 🎉

## 📖 Usage

### Basic Usage

1. **Launch the application**
   ```bash
   python weapon_meta_merger.py
   ```

2. **Select Folders**
   - Click "📁 Select Folders" button
   - Browse to your parent folder containing weapon folders
   - Use Ctrl+Click to select multiple folders
   - Use Shift+Click to select range
   - Click "Add Selected"

3. **Generate Merged Package**
   - Click "⚡ Generate Merged Folder" button
   - Choose output directory
   - Wait for merge to complete
   - Find merged files in `COMBINED_WEAPONS` folder

### Example Folder Structure

**Before:**
```
WEAPON-XEA/
├── weapon_folder_1/
│   ├── weapons.meta
│   ├── weaponarchetypes.meta
│   └── weaponanimations.meta
├── weapon_folder_2/
│   ├── weapons.meta
│   └── weaponarchetypes.meta
└── weapon_folder_3/
    └── weapons.meta
```

**After:**
```
WEAPON-XEA/
└── COMBINED_WEAPONS/
    ├── weapons.meta (merged)
    ├── weaponarchetypes.meta (merged)
    ├── weaponanimations.meta (merged)
    └── pedpersonality.meta (merged)
```

## 🔧 Features in Detail

### XML Encoding Fix
The tool automatically fixes broken XML declarations:
- Converts `encoding="UTF - 8"` to `encoding="UTF-8"`
- Handles both single and double quotes
- Prevents XML parsing errors

### Multi-Structure Support
Supports weapons in different XML structures:
- `Infos/Item[1]/Infos/Item[@type='CWeaponInfo']`
- `Infos/Item[2]/Infos/Item[@type='CWeaponInfo']`

### Smart Merging
- Removes duplicate weapons across folders
- Preserves weapon slots and properties
- Maintains proper XML formatting
- Updates weapon counts automatically

## 🐛 Troubleshooting

### "XML declaration not well-formed"
✅ **Fixed automatically** - The tool now fixes broken XML encoding declarations

### "No files created in output folder"
- Ensure source folders contain valid `.meta` files
- Check log window for specific errors
- Verify XML files are not corrupted

### "Python not found"
- Install Python 3.7+ from [python.org](https://www.python.org/downloads/)
- Make sure to check "Add Python to PATH" during installation

## 📝 Example Log Output

```
Created output folder: C:\Users\User\Desktop\COMBINED_WEAPONS
Python version: 3.12.0

Merging weaponarchetypes.meta...
  [OK] Found 1 models in weapon_folder_1
  [OK] Found 1 models in weapon_folder_2
  ✓ Successfully wrote: weaponarchetypes.meta

Merging weapons.meta...
  [OK] Found 1 weapons in weapon_folder_1
  [OK] Found 1 weapons in weapon_folder_2
  ✓ Successfully wrote: weapons.meta

✓ Successfully merged 2 folders!
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

### Development Setup

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Made with ❤️ for the FiveM community
- Inspired by the need for easier weapon pack management
- Thanks to all contributors and testers

## 📞 Support

If you encounter any issues or have questions:
- 🐛 [Report a Bug](https://github.com/YOUR_USERNAME/fivem-weapon-meta-merger/issues)
- 💡 [Request a Feature](https://github.com/YOUR_USERNAME/fivem-weapon-meta-merger/issues)
- 💬 [Discussion Forum](https://github.com/YOUR_USERNAME/fivem-weapon-meta-merger/discussions)

## 🔄 Changelog

### Version 2.0
- ✨ Modern dark theme UI
- 🐛 Fixed XML encoding parsing issues
- 📊 Added real-time folder counter
- 🎨 Improved button hover effects
- 📝 Enhanced logging with emojis
- ⚡ Better error handling

### Version 1.0
- 🎉 Initial release
- Basic merging functionality

---

**⭐ If you find this tool useful, please star the repository!**
