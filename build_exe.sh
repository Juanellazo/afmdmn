#!/usr/bin/env bash
# Compila AFMDmn (Linux/macOS) con PyInstaller — equivalente a build_exe.bat
set -euo pipefail
cd "$(dirname "$0")"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt pyinstaller
python -m PyInstaller AFMDmn.spec --noconfirm
echo "Listo: dist/AFMDmn"
