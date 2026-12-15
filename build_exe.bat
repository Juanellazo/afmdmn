@echo off
REM ============================================================
REM  Compila AFMDmn.exe (Windows) con PyInstaller
REM  Requiere Python 3.10+ en el PATH (https://python.org)
REM ============================================================
cd /d "%~dp0"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt pyinstaller
python -m PyInstaller AFMDmn.spec --noconfirm
echo.
echo Listo: dist\AFMDmn.exe
pause
