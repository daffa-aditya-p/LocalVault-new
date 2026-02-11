# 🔒 LocalVault - Multi-User Encrypted File Vault

**LocalVault** adalah aplikasi desktop modern untuk menyimpan file dan folder terenkripsi secara offline. Mendukung multi-user dengan vault terpisah untuk setiap pengguna.

**LocalVault** is a modern desktop application for storing encrypted files and folders offline. Supports multi-user with separate vaults for each user.

---

## ✨ Features / Fitur

- 🔐 **Strong Encryption** - AES-256 encryption dengan PBKDF2 key derivation
- 👥 **Multi-User Support** - Multiple users pada satu komputer
- 🚫 **100% Offline** - Tidak memerlukan koneksi internet
- 🎨 **Modern Dark UI** - Tampilan premium dengan custom styling
- 📁 **Folder Structure Preserved** - Struktur folder tetap terjaga
- 🔄 **Password Recovery** - Reset password menggunakan favorite food
- 🗑️ **Secure Delete** - Hapus file dengan aman
- 📊 **Audit Logs** - Track semua aktivitas user

---

## 🚀 Quick Start

### Installation

1. **Install Python 3.9+**
   - Download dari [python.org](https://www.python.org/downloads/)

2. **Clone atau Extract Project**
   ```bash
   cd project-apk
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run Application**
   ```bash
   python main.py
   ```

---

## 🏗️ Project Structure

```
project-apk/
├── main.py                 # Entry point
├── requirements.txt        # Dependencies
├── database/
│   ├── __init__.py
│   └── db_manager.py      # SQLite operations
├── crypto/
│   ├── __init__.py
│   └── crypto_manager.py  # Encryption/Decryption
├── vault/
│   ├── __init__.py
│   └── vault_manager.py   # Vault operations
├── ui/
│   ├── __init__.py
│   ├── login.py           # Login screen
│   ├── register.py        # Registration screen
│   ├── main_window.py     # Main application window
│   ├── vault_view.py      # Vault file grid view
│   └── styles.qss         # Modern dark theme
├── utils/
│   ├── __init__.py
│   └── helpers.py         # Utility functions
└── vaults/                # User vault storage (auto-created)
    └── user_<id>/
```

---

## 🔒 Security Architecture

### User Registration
1. User provides: `full_name`, `nickname`, `password`, `favorite_food`
2. System generates:
   - `password_hash` = PBKDF2(password, salt, 600000 iterations)
   - `recovery_hash` = PBKDF2(favorite_food, different_salt, 600000 iterations)
   - `encryption_key` = PBKDF2(password, user_specific_salt, 480000 iterations)
3. **NEVER** stores plaintext passwords or favorite_food

### File Encryption
- Algorithm: **AES-256-CBC**
- Each file encrypted with user-specific key
- IV (Initialization Vector) stored with encrypted file
- Original files never modified

### Password Recovery
1. User enters their favorite_food
2. System verifies against `recovery_hash`
3. If match → allow password reset
4. If forgotten → **WIPE USER DATA** (only option)

### Data Isolation
- Each user has separate vault directory: `vaults/user_<id>/`
- No cross-user access possible
- Audit logs track all actions

---

## 🎨 UI/UX Features

- **Dark Mode**: Professional dark theme dengan accent colors
- **Modern Layout**: Card-based grid view untuk files
- **Smooth Animations**: Hover effects dan transitions
- **Context Menus**: Right-click untuk quick actions
- **Thumbnails**: Preview untuk image files
- **Responsive**: Adaptive layout untuk berbagai screen sizes

---

## 📦 Building Executable (.exe)

### Step 1: Install PyInstaller
```bash
pip install pyinstaller
```

### Step 2: Create Executable
```bash
pyinstaller --name="LocalVault" ^
            --onefile ^
            --windowed ^
            --icon=icon.ico ^
            --add-data "ui/styles.qss;ui" ^
            --hidden-import=PySide6 ^
            --hidden-import=cryptography ^
            main.py
```

### Step 3: Find Executable
- Executable akan berada di folder `dist/`
- File: `dist/LocalVault.exe`
- Distribusikan file ini ke users

### Optional: Create with Folder
Jika ingin folder terpisah (lebih cepat startup):
```bash
pyinstaller --name="LocalVault" ^
            --onedir ^
            --windowed ^
            --icon=icon.ico ^
            --add-data "ui/styles.qss;ui" ^
            main.py
```

---

## 💻 System Requirements

### Minimum
- **OS**: Windows 7/8/10/11
- **RAM**: 2 GB
- **Storage**: 100 MB (+ space for vaults)
- **Python**: 3.9+ (untuk development)

### Recommended
- **OS**: Windows 10/11
- **RAM**: 4 GB
- **Storage**: SSD recommended untuk performa optimal

---

## 🔧 Usage Guide

### First Time Setup
1. **Launch LocalVault**
2. **Click "Buat Akun Baru / Create Account"**
3. **Fill registration form**:
   - Nama Lengkap / Full Name
   - Nickname (username)
   - Password (min 8 characters)
   - Makanan Favorit / Favorite Food
4. **Click "Daftar / Register"**

### Login
1. Enter your **nickname** and **password**
2. Click **"Masuk / Login"**

### Adding Files
1. Click **"+ Tambah File"** or drag-and-drop
2. Select files to encrypt
3. Files will be encrypted and stored in your vault

### Adding Folders
1. Click **"+ Tambah Folder"**
2. Select folder to encrypt
3. Folder structure preserved in vault

### Exporting Files
1. Right-click on file card
2. Select **"Export"**
3. Choose destination
4. File will be decrypted and exported

### Password Recovery
1. Click **"Lupa Password? / Forgot Password?"**
2. Enter your **nickname**
3. Enter your **favorite food**
4. If correct → set new password
5. If incorrect → **cannot recover** (must wipe data)

---

## 🛡️ Security Best Practices

### For Users
- ✅ Use strong, unique passwords
- ✅ Remember your favorite food (critical for recovery)
- ✅ Log out when leaving computer
- ✅ Keep backups of important files before encryption
- ❌ Don't share your password
- ❌ Don't use common favorite foods

### For Developers
- ✅ All secrets hashed with PBKDF2 (600k iterations)
- ✅ Separate keys for password vs recovery
- ✅ No plaintext storage ever
- ✅ Secure file deletion
- ✅ Audit logging enabled
- ✅ Auto-lock after inactivity

---

## 🐛 Troubleshooting

### App won't start
- Ensure Python 3.9+ installed
- Run: `pip install -r requirements.txt`
- Check `localvault.db` permissions

### Can't login
- Check nickname spelling (case-sensitive)
- Ensure database file exists
- Try password recovery

### Files not appearing
- Check you're logged into correct account
- Verify `vaults/user_<id>/` directory exists
- Check audit logs for errors

### Forgot password AND favorite food
- **Only solution**: Delete user data
- Database entry and vault folder must be manually removed
- This is intentional for security

---

## 📝 Database Schema

### users table
```sql
- id: INTEGER PRIMARY KEY
- full_name: TEXT
- nickname: TEXT UNIQUE
- password_hash: TEXT
- recovery_hash: TEXT
- created_at: TIMESTAMP
```

### vault_files table
```sql
- id: INTEGER PRIMARY KEY
- user_id: INTEGER (FK → users.id)
- original_name: TEXT
- encrypted_path: TEXT
- size: INTEGER
- file_type: TEXT
- created_at: TIMESTAMP
```

### audit_logs table
```sql
- id: INTEGER PRIMARY KEY
- user_id: INTEGER (FK → users.id)
- action: TEXT
- timestamp: TIMESTAMP
```

---

## 🤝 Contributing

Contributions welcome! Areas for improvement:
- Multi-language support expansion
- Additional file type previews
- Cloud backup option (encrypted)
- Mobile companion app
- Biometric authentication

---

## ⚠️ Disclaimer

- This application provides strong encryption but is not audited by security professionals
- Users responsible for remembering their credentials
- No backdoor or master key exists
- Lost credentials = lost data (by design)
- Keep backups of critical files

---

## 📄 License

This project is provided as-is for educational and personal use.

---

## 🙏 Credits

Built with:
- **PySide6** - Qt for Python UI framework
- **cryptography** - Modern encryption library
- **SQLite** - Embedded database

---

**Selamat menggunakan LocalVault! / Enjoy using LocalVault!** 🔒✨
