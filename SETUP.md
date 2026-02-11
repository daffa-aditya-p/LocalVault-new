# 🔒 LocalVault - Setup & Installation Guide

Complete guide untuk menginstall dan menjalankan LocalVault.
Complete guide to install and run LocalVault.

---

## 📋 Prerequisites / Persyaratan

### 1. Python Installation

**Windows:**
1. Download Python 3.9 atau lebih tinggi dari [python.org](https://www.python.org/downloads/)
2. ✅ **PENTING:** Centang "Add Python to PATH" saat instalasi
3. Verifikasi instalasi:
   ```cmd
   python --version
   ```

**Alternatif - Anaconda:**
```cmd
conda create -n localvault python=3.10
conda activate localvault
```

---

## 🚀 Quick Start (5 Minutes)

### Step 1: Extract Project
```cmd
cd C:\Users\USER\project-apk
```

### Step 2: Install Dependencies
```cmd
pip install -r requirements.txt
```

**Jika ada error SSL:**
```cmd
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
```

### Step 3: Run Application
```cmd
python main.py
```

✅ **Selesai! / Done!** Aplikasi akan terbuka.

---

## 📦 Detailed Installation Steps

### Method 1: Using pip (Recommended)

```cmd
# 1. Navigate to project
cd C:\Users\USER\project-apk

# 2. (Optional) Create virtual environment
python -m venv venv
venv\Scripts\activate

# 3. Install dependencies
pip install PySide6==6.6.1
pip install cryptography==41.0.7
pip install Pillow==10.1.0

# 4. Run
python main.py
```

### Method 2: Using conda

```cmd
# 1. Create environment
conda create -n localvault python=3.10

# 2. Activate
conda activate localvault

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run
python main.py
```

---

## 🔧 Troubleshooting

### Error: "No module named 'PySide6'"

**Solution:**
```cmd
pip install PySide6
```

### Error: "No module named 'cryptography'"

**Solution:**
```cmd
pip install cryptography
```

### Error: Microsoft Visual C++ Required (Windows)

**Solution:**
1. Download dan install [Microsoft Visual C++ Redistributable](https://aka.ms/vs/17/release/vc_redist.x64.exe)
2. Restart komputer
3. Jalankan `pip install cryptography` lagi

### Application Won't Start

**Check:**
```cmd
# Verify Python version (harus 3.9+)
python --version

# Test imports
python -c "import PySide6; print('PySide6 OK')"
python -c "import cryptography; print('Cryptography OK')"

# Check for errors
python main.py
```

### Database Locked Error

**Solution:**
```cmd
# Hapus file database dan mulai fresh
del localvault.db
python main.py
```

---

## 🎨 First Time Usage

### 1. Register Account

1. Klik **"Buat Akun Baru / Create Account"**
2. Isi form:
   - **Nama Lengkap:** Nama asli Anda
   - **Nickname:** Username unik (untuk login)
   - **Password:** Min 8 karakter (gunakan password kuat!)
   - **Makanan Favorit:** Untuk recovery password (PENTING!)
3. Klik **"Daftar / Register"**

⚠️ **PENTING:** Ingat makanan favorit Anda! Ini satu-satunya cara untuk reset password.

### 2. Login

1. Masukkan **Nickname** dan **Password**
2. Klik **"Masuk / Login"**

### 3. Add Files to Vault

**Method 1: Single File**
- Klik **"+ Tambah File / Add File"**
- Pilih file
- File akan dienkripsi dan disimpan

**Method 2: Folder**
- Klik **"+ Tambah Folder / Add Folder"**
- Pilih folder
- Semua file dalam folder akan dienkripsi

**Method 3: Drag & Drop** (Future Feature)

### 4. Export Files

1. **Klik kanan** pada file card
2. Pilih **"Export / Ekspor"**
3. Pilih folder tujuan
4. File akan didekripsi dan disimpan

### 5. Delete Files

1. **Klik kanan** pada file card
2. Pilih **"Delete / Hapus"**
3. Konfirmasi penghapusan

---

## 🔐 Password Recovery

### If You Remember Favorite Food:

1. Klik **"Lupa Password? / Forgot Password?"**
2. Masukkan **Nickname**
3. Masukkan **Makanan Favorit**
4. Set password baru

### If You Forgot BOTH Password AND Favorite Food:

❌ **Data tidak dapat dipulihkan / Data cannot be recovered**

**Only Option:** Wipe user data
- Contact admin atau hapus manual dari database
- Vault files akan hilang permanen

**Prevention:**
- ✅ Gunakan password manager
- ✅ Simpan favorite food di tempat aman
- ✅ Backup files penting sebelum enkripsi

---

## ⚙️ Advanced Configuration

### Change Database Location

Edit `database/db_manager.py`:
```python
def __init__(self, db_path: str = "D:/MyVault/localvault.db"):
```

### Change Vault Storage Location

Edit `vault/vault_manager.py`:
```python
self.vault_dir = f"D:/MyVaults/user_{user_id}"
```

### Enable Debug Logging

Add to `main.py`:
```python
import logging
logging.basicConfig(level=logging.DEBUG, filename='localvault.log')
```

---

## 💾 Backup & Restore

### Backup Your Vault

Backup 2 hal penting:
1. **Database:** `localvault.db`
2. **Vault Folder:** `vaults/`

```cmd
# Backup command
xcopy localvault.db D:\Backup\ /Y
xcopy vaults D:\Backup\vaults\ /E /I /Y
```

### Restore from Backup

```cmd
# Restore command
copy D:\Backup\localvault.db .
xcopy D:\Backup\vaults vaults\ /E /I /Y
```

⚠️ **PENTING:** Backup tidak akan berguna jika lupa password, karena files terenkripsi!

---

## 🖥️ System Requirements

### Minimum Specifications:
- **OS:** Windows 7/8/10/11
- **RAM:** 2 GB
- **Storage:** 100 MB (+ space for vaults)
- **Python:** 3.9+

### Recommended Specifications:
- **OS:** Windows 10/11
- **RAM:** 4 GB
- **Storage:** SSD (untuk performa optimal)
- **Python:** 3.10+

### Low-Spec Optimizations:

Aplikasi sudah dioptimasi untuk perangkat low-spec:
- ✅ Minimal memory usage
- ✅ No heavy animations
- ✅ Efficient database queries
- ✅ Lazy loading
- ✅ Small file size (~50MB after build)

---

## 🔄 Updates & Maintenance

### Check for Updates

```cmd
pip install --upgrade PySide6
pip install --upgrade cryptography
```

### Clear Cache & Temp Files

```cmd
# Remove Python cache
rmdir /s /q __pycache__
del /s *.pyc

# Remove logs
del localvault_errors.log
```

### Reset Application

```cmd
# ⚠️ WARNING: This deletes ALL data!
del localvault.db
rmdir /s /q vaults
python main.py
```

---

## 📞 Support & Help

### Common Questions

**Q: Apakah data saya aman?**
A: Ya! File dienkripsi dengan AES-256. Tanpa password, file tidak bisa dibuka.

**Q: Bisakah multiple users di satu komputer?**
A: Ya! Setiap user punya vault terpisah dan isolated.

**Q: Apakah perlu internet?**
A: Tidak! 100% offline, tidak perlu koneksi internet.

**Q: Bisa di Mac/Linux?**
A: Ya! Python cross-platform. Ikuti langkah instalasi yang sama.

**Q: Berapa lama enkripsi file besar?**
A: Tergantung ukuran. ~10-20 MB/detik pada sistem modern.

### Error Reporting

Jika menemukan bug, catat:
1. Error message (screenshot)
2. Steps to reproduce
3. Python version: `python --version`
4. OS version
5. File `localvault_errors.log` jika ada

---

## 🎓 Best Practices

### Security:
- ✅ Gunakan password kuat (min 12 karakter, campuran huruf/angka/simbol)
- ✅ Jangan share password dengan siapa pun
- ✅ Gunakan favorite food yang hanya Anda tahu
- ✅ Logout setelah selesai menggunakan
- ✅ Backup database secara berkala

### Performance:
- ✅ Jangan simpan file terlalu besar (>1GB per file)
- ✅ Hapus file yang tidak diperlukan
- ✅ Close aplikasi setelah selesai (free memory)

### Organization:
- ✅ Gunakan nama file yang deskriptif
- ✅ Group files by type/project
- ✅ Regular cleanup

---

**Selamat menggunakan LocalVault! / Enjoy using LocalVault!** 🔒✨

Untuk build EXE, lihat: [BUILD.md](BUILD.md)
