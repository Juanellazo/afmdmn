# -*- mode: python ; coding: utf-8 -*-
"""Spec de PyInstaller para AFMDmn (Diagrama AFM ternario (GUI del diagrama A–F–M)).

Uso (desde la raíz del repo):
    pyinstaller AFMDmn.spec --noconfirm

Genera dist/AFMDmn.exe (Windows) o dist/AFMDmn (Linux/macOS).
Los hooks de PyInstaller resuelven PySide6, matplotlib, pandas y openpyxl;
los datos de ejemplo se embeben en data/ dentro del paquete.
"""

a = Analysis(
    ['afm_gui.py'],
    pathex=[],
    binaries=[],
    datas=[('data/muestras_mayores.xlsx', 'data')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='AFMDmn',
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
)
