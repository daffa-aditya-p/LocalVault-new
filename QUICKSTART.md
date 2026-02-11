# 🚀 LocalVault - Quick Start Guide

Panduan cepat untuk memulai menggunakan LocalVault dalam 5 menit!
Quick guide to start using LocalVault in 5 minutes!

---

## ⚡ 5-Minute Setup

### Step 1: Install Dependencies (2 minutes)

```cmd
cd C:\Users\USER\project-apk
pip install -r requirements.txt
```

### Step 2: Run Application (1 minute)

```cmd
python main.py
```

### Step 3: Create Account (2 minutes)

1. Click **"Buat Akun Baru / Create Account"**
2. Fill in:
   - **Full Name**: Your name
   - **Nickname**: Your username (for login)
   - **Password**: Min 8 characters
   - **Favorite Food**: For password recovery (IMPORTANT!)
3. Click **"Daftar / Register"**

✅ **Done! Your vault is ready!**

---

## 📁 Using Your Vault

### Add Files

**Method 1:** Click **"+ Tambah File"** → Select files → Done!

**Method 2:** Click **"+ Tambah Folder"** → Select folder → Done!

### View Files

All your encrypted files appear as cards in the vault view.

### Export Files

1. **Right-click** on any file card
2. Select **"Export / Ekspor"**
3. Choose destination folder
4. File will be decrypted and saved

### Delete Files

1. **Right-click** on file card
2. Select **"Delete / Hapus"**
3. Confirm deletion

---

## 🔐 Security Tips

### Strong Password
- ✅ Use 12+ characters
- ✅ Mix letters, numbers, symbols
- ✅ Don't use common words
- ✅ Don't share with anyone

### Remember Your Favorite Food!
⚠️ **CRITICAL:** This is the ONLY way to recover your password!
- Choose something unique
- Don't forget it
- Write it down in a safe place

### Backup
- Backup `localvault.db` and `vaults/` folder regularly
- Store backups in secure location
- Backups are useless without your password!

---

## 🎯 Common Tasks

### Change Password
Currently use **Password Recovery**:
1. Logout
2. Click **"Lupa Password?"**
3. Enter nickname + favorite food
4. Set new password

### Multiple Users
Each user:
1. Register with unique nickname
2. Login with their credentials
3. Has completely separate vault
4. Cannot access other users' files

### Search Files
Use the **🔍 search bar** at top of vault view.

### View Statistics
Click **"📊 Statistics"** in sidebar to see:
- Total files
- Storage used
- Total actions

---

## ❓ Quick Troubleshooting

### "No module named 'PySide6'"
```cmd
pip install PySide6
```

### "Permission Denied"
Run as Administrator or check file permissions.

### "Database is locked"
Close other instances of LocalVault.

### Forgot Password AND Favorite Food
❌ **Cannot recover.** Data will be lost.
Only option: Create new account.

---

## 📖 Full Documentation

- **Setup Guide**: See [SETUP.md](SETUP.md)
- **Build EXE**: See [BUILD.md](BUILD.md)
- **Security**: See [SECURITY.md](SECURITY.md)
- **README**: See [README.md](README.md)

---

## 🎉 You're Ready!

Start encrypting your files securely with LocalVault!

**Need Help?** Check the full documentation files.

🔒 **Stay Secure!** ✨
