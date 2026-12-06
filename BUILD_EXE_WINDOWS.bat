@echo off
setlocal
cd /d "%~dp0"

py -3 -m pip install --upgrade pip
py -3 -m pip install pyinstaller

py -3 -m PyInstaller ^
  --noconfirm ^
  --clean ^
  --onefile ^
  --windowed ^
  --name UNIKEY-Setup ^
  --paths app ^
  app\main.py

echo.
echo Build complete. Output: dist\UNIKEY-Setup.exe
pause
