# -*- mode: python ; coding: utf-8 -*-
"""
LocalVault PyInstaller Specification File
------------------------------------------
Build strategy to AVOID Windows Defender false positives:

1. ONE-DIR mode  — onefile packs everything into a self-extracting archive
   that writes to %TEMP%, which looks like malware to heuristic scanners.
   One-dir keeps files side-by-side and runs directly.
2. NO UPX          — UPX compression modifies PE headers in a way that
   many AV engines flag as packed/obfuscated malware.
3. Version Info    — Proper Windows version resource with company name,
   description, and copyright makes the EXE look legitimate.
4. Icon            — Professional icon signals a real application.
5. No console      — Windowed mode only (no cmd flash).
6. Exclude unused  — Smaller footprint = less surface for false heuristics.

Usage:
    pyinstaller LocalVault.spec --clean
"""

import sys
import os

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('ui/styles.qss', 'ui'),
        ('icon.ico', '.'),
    ],
    hiddenimports=[
        'PySide6.QtCore',
        'PySide6.QtGui',
        'PySide6.QtWidgets',
        'PySide6.QtSvg',
        'cryptography',
        'cryptography.hazmat.primitives.ciphers',
        'cryptography.hazmat.primitives.ciphers.algorithms',
        'cryptography.hazmat.primitives.ciphers.modes',
        'cryptography.hazmat.primitives.kdf.pbkdf2',
        'cryptography.hazmat.primitives.hashes',
        'cryptography.hazmat.primitives.padding',
        'cryptography.hazmat.backends',
        'cryptography.hazmat.backends.openssl',
        'sqlite3',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib', 'numpy', 'pandas', 'scipy',
        'pytest', 'IPython', 'jupyter', 'notebook',
        'tkinter', '_tkinter', 'PySide6.QtQml',
        'PySide6.QtQuick', 'PySide6.QtWebEngine',
        'PySide6.QtNetwork', 'PySide6.QtMultimedia',
        'PySide6.QtBluetooth', 'PySide6.QtPositioning',
        'PySide6.Qt3DCore', 'PySide6.Qt3DRender',
        'PySide6.QtCharts', 'PySide6.QtDataVisualization',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# =======================
# ONE-DIR EXE (anti-AV)
# =======================
exe = EXE(
    pyz,
    a.scripts,
    [],                        # <-- empty = one-dir mode (binaries NOT merged into EXE)
    exclude_binaries=True,     # <-- binaries go into COLLECT folder
    name='LocalVault',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,                 # *** CRITICAL: no UPX to avoid AV flags ***
    console=False,             # Windowed, no console
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico',
    version='version_info.txt',   # Windows version resource
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,                 # *** No UPX on DLLs either ***
    upx_exclude=[],
    name='LocalVault',
)
