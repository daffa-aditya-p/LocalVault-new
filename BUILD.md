# 📦 Building LocalVault as Executable (.exe)

Panduan lengkap untuk membuat file .exe dari LocalVault.
Complete guide to build LocalVault as standalone executable.

---

## 🎯 Overview

Mengubah aplikasi Python menjadi `.exe` memungkinkan:
- ✅ Distribusi tanpa perlu install Python
- ✅ Single file executable
- ✅ Professional deployment
- ✅ Easy for end-users

---

## 🛠️ Method 1: PyInstaller (Recommended)

### Step 1: Install PyInstaller

```cmd
pip install pyinstaller
```

### Step 2: Create Build Spec File (Optional)

Create `LocalVault.spec`:
```python
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[('ui/styles.qss', 'ui')],
    hiddenimports=['PySide6', 'cryptography'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='LocalVault',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico'  # Optional: add your icon
)
```

### Step 3: Build Single File EXE

**Basic Build:**
```cmd
pyinstaller --name="LocalVault" ^
            --onefile ^
            --windowed ^
            --add-data "ui/styles.qss;ui" ^
            main.py
```

**Advanced Build (with optimizations):**
```cmd
pyinstaller --name="LocalVault" ^
            --onefile ^
            --windowed ^
            --add-data "ui/styles.qss;ui" ^
            --hidden-import=PySide6 ^
            --hidden-import=cryptography ^
            --exclude-module=matplotlib ^
            --exclude-module=numpy ^
            --exclude-module=pandas ^
            --icon=icon.ico ^
            --clean ^
            main.py
```

**Using Spec File:**
```cmd
pyinstaller LocalVault.spec
```

### Step 4: Find Your Executable

Executable location: `dist/LocalVault.exe`

File size: ~60-80 MB (compressed with UPX)

---

## 🛠️ Method 2: PyInstaller + UPX Compression

UPX mengurangi ukuran file hingga 50%.

### Step 1: Download UPX

1. Download dari [GitHub](https://github.com/upx/upx/releases)
2. Extract ke folder (contoh: `C:\upx`)
3. Tambahkan ke PATH atau letakkan di folder project

### Step 2: Build with UPX

```cmd
pyinstaller --name="LocalVault" ^
            --onefile ^
            --windowed ^
            --add-data "ui/styles.qss;ui" ^
            --upx-dir=C:\upx ^
            --icon=icon.ico ^
            main.py
```

Result: File size berkurang dari ~80MB ke ~40MB

---

## 🛠️ Method 3: Directory Build (Faster Startup)

Jika single file terlalu lambat startup:

```cmd
pyinstaller --name="LocalVault" ^
            --onedir ^
            --windowed ^
            --add-data "ui/styles.qss;ui" ^
            --icon=icon.ico ^
            main.py
```

Result: Folder `dist/LocalVault/` berisi:
- `LocalVault.exe`
- DLL files
- Dependencies

Distribusi: Zip the entire `LocalVault` folder

---

## 🎨 Adding Custom Icon

### Step 1: Create Icon

- Format: `.ico`
- Recommended size: 256x256 pixels
- Tools:
  - Online: [convertio.co](https://convertio.co/png-ico/)
  - Software: GIMP, Photoshop

### Step 2: Place Icon

```
project-apk/
├── icon.ico  <-- Place here
├── main.py
└── ...
```

### Step 3: Build with Icon

```cmd
pyinstaller --icon=icon.ico ... main.py
```

---

## 📋 Build Command Reference

### Minimal Build (Quick Test)
```cmd
pyinstaller --onefile --windowed main.py
```

### Production Build (Recommended)
```cmd
pyinstaller --name="LocalVault" ^
            --onefile ^
            --windowed ^
            --add-data "ui/styles.qss;ui" ^
            --hidden-import=PySide6.QtCore ^
            --hidden-import=PySide6.QtGui ^
            --hidden-import=PySide6.QtWidgets ^
            --hidden-import=cryptography.hazmat.primitives.ciphers ^
            --exclude-module=matplotlib ^
            --exclude-module=numpy ^
            --clean ^
            --icon=icon.ico ^
            main.py
```

### Debug Build (Show Console)
```cmd
pyinstaller --onefile --console main.py
```

---

## 🧪 Testing the Executable

### Step 1: Clean Test Environment

```cmd
# Create test folder
mkdir C:\Test_LocalVault
cd C:\Test_LocalVault

# Copy executable
copy dist\LocalVault.exe .

# Run
LocalVault.exe
```

### Step 2: Test Checklist

- [ ] Application starts without errors
- [ ] UI loads correctly (no missing styles)
- [ ] Can register new user
- [ ] Can login
- [ ] Can add files to vault
- [ ] Can export files
- [ ] Can delete files
- [ ] Database created successfully
- [ ] Vault folders created
- [ ] Password recovery works

### Step 3: Test on Clean Windows

Test pada komputer yang:
- Tidak ada Python installed
- Tidak ada Visual C++ Runtime (test edge case)
- Fresh Windows installation

---

## 📦 Distribution Package

### Create Installer (Optional)

**Using Inno Setup:**

1. Download [Inno Setup](https://jrsoftware.org/isdl.php)

2. Create `installer.iss`:
```iss
[Setup]
AppName=LocalVault
AppVersion=1.0.0
DefaultDirName={pf}\LocalVault
DefaultGroupName=LocalVault
OutputDir=output
OutputBaseFilename=LocalVault_Setup
Compression=lzma2
SolidCompression=yes

[Files]
Source: "dist\LocalVault.exe"; DestDir: "{app}"
Source: "README.md"; DestDir: "{app}"; Flags: isreadme

[Icons]
Name: "{group}\LocalVault"; Filename: "{app}\LocalVault.exe"
Name: "{commondesktop}\LocalVault"; Filename: "{app}\LocalVault.exe"

[Run]
Filename: "{app}\LocalVault.exe"; Description: "Launch LocalVault"; Flags: postinstall nowait skipifsilent
```

3. Compile:
   - Open Inno Setup
   - Load `installer.iss`
   - Click "Compile"
   - Result: `output/LocalVault_Setup.exe`

---

## 🚀 Deployment Checklist

### Before Distribution:

- [ ] Test EXE on multiple Windows versions (7, 10, 11)
- [ ] Test on clean system (no Python)
- [ ] Verify file size acceptable
- [ ] Check startup time
- [ ] Test all features
- [ ] Scan for viruses (false positives common with PyInstaller)
- [ ] Create README.txt for users
- [ ] Include LICENSE file
- [ ] Version number in filename: `LocalVault_v1.0.0.exe`

### Distribution Files:

```
LocalVault_v1.0.0/
├── LocalVault.exe          <-- Main executable
├── README.txt              <-- User guide
├── LICENSE.txt             <-- License
└── CHANGELOG.txt           <-- Version history
```

### Package as ZIP:

```cmd
# PowerShell
Compress-Archive -Path LocalVault_v1.0.0 -DestinationPath LocalVault_v1.0.0.zip
```

---

## 🐛 Troubleshooting Build Issues

### Error: "Failed to execute script"

**Solution:**
```cmd
# Build with console to see errors
pyinstaller --onefile --console main.py

# Run and check error message
dist\main.exe
```

### Error: "No module named 'PySide6'"

**Solution:**
```cmd
pyinstaller --hidden-import=PySide6 main.py
```

### Error: Missing DLL

**Solution:**
```cmd
# Install Visual C++ Redistributable
# Then rebuild
pyinstaller --clean main.py
```

### EXE Too Large

**Solutions:**
1. Exclude unused modules:
   ```cmd
   --exclude-module=matplotlib
   --exclude-module=numpy
   --exclude-module=pandas
   ```

2. Use UPX compression

3. Use `--onedir` instead of `--onefile`

### Slow Startup Time

**Solutions:**
1. Use `--onedir` instead of `--onefile`
2. Reduce hidden imports
3. Use PyInstaller 5.0+ (faster)

### False Positive Virus Detection

**This is NORMAL with PyInstaller**

**Solutions:**
1. Submit to antivirus companies as false positive
2. Sign your executable with code signing certificate
3. Use other tools: Nuitka, cx_Freeze

**Explanation to Users:**
```
⚠️ Windows Defender may flag this as suspicious.
This is a FALSE POSITIVE common with Python executables.

To allow:
1. Click "More info"
2. Click "Run anyway"

Or add to Windows Defender exceptions.
```

---

## 🔐 Code Signing (Advanced)

### Why Sign Your EXE?

- ✅ Reduces false virus alerts
- ✅ Shows verified publisher
- ✅ Professional appearance
- ✅ Users trust it more

### How to Sign:

1. Buy code signing certificate (~$70-200/year)
2. Use `signtool.exe`:
   ```cmd
   signtool sign /f certificate.pfx /p password /t http://timestamp.digicert.com LocalVault.exe
   ```

---

## 📊 Build Comparison

| Method | Size | Startup | Pros | Cons |
|--------|------|---------|------|------|
| --onefile | ~80MB | Slow | Easy distribution | Slow startup |
| --onefile + UPX | ~40MB | Slow | Smaller size | Slow startup |
| --onedir | ~150MB | Fast | Fast startup | Many files |
| Nuitka | ~30MB | Very Fast | Best performance | Long build time |

**Recommendation:** `--onefile` for ease of distribution.

---

## 🎯 Alternative Tools

### Nuitka (Best Performance)

```cmd
pip install nuitka
python -m nuitka --standalone --onefile --windows-disable-console main.py
```

Pros:
- ✅ Smallest size (~30MB)
- ✅ Fastest execution
- ✅ True compilation (not packaging)

Cons:
- ❌ Very long build time (30-60 minutes)
- ❌ More complex setup

### cx_Freeze

```cmd
pip install cx_Freeze
cxfreeze main.py --target-dir dist
```

Pros:
- ✅ Simple
- ✅ Good compatibility

Cons:
- ❌ Larger file size
- ❌ Less popular than PyInstaller

---

## 📝 Build Script (Automation)

Create `build.bat`:

```batch
@echo off
echo ========================================
echo Building LocalVault Executable
echo ========================================

echo.
echo [1/4] Cleaning previous builds...
rmdir /s /q build dist
del /q *.spec

echo.
echo [2/4] Building with PyInstaller...
pyinstaller --name="LocalVault" ^
            --onefile ^
            --windowed ^
            --add-data "ui/styles.qss;ui" ^
            --hidden-import=PySide6 ^
            --icon=icon.ico ^
            --clean ^
            main.py

echo.
echo [3/4] Testing executable...
start dist\LocalVault.exe

echo.
echo [4/4] Build complete!
echo Executable location: dist\LocalVault.exe
echo.

pause
```

Run: Double-click `build.bat`

---

## ✅ Final Checklist

- [ ] EXE builds without errors
- [ ] EXE runs on test machine (no Python)
- [ ] All features work
- [ ] File size acceptable
- [ ] Startup time acceptable
- [ ] No console window (if windowed build)
- [ ] Icon displays correctly
- [ ] Antivirus scanned
- [ ] Documentation included
- [ ] Version number added
- [ ] Ready for distribution! 🎉

---

**Selamat! Anda telah berhasil membuat executable LocalVault!**
**Congratulations! You've successfully built LocalVault executable!**

🔒✨
