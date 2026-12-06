@echo off
setlocal
cd /d "%~dp0"

py -3 -m pip install --upgrade pip
py -3 -m pip install pyinstaller

py -3 -m PyInstaller ^
  --noconfirm ^
  --clean ^
  --windowed ^
  --name UNIKEY-Versionold ^
  --paths app ^
  app\main.py

echo.
echo Build complete. Output: dist\UNIKEY-Versionold\
pause
