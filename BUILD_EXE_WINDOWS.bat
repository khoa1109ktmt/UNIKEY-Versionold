@echo off
setlocal
cd /d "%~dp0"
py -3 -m pip install --upgrade pip
py -3 -m pip install -r requirements.txt pyinstaller
py -3 -m PyInstaller --noconfirm --clean --onefile --windowed --name UNIKEY-Setup --paths app app\main.py
if errorlevel 1 (
  echo Build failed.
  exit /b 1
)
echo Build complete: dist\UNIKEY-Setup.exe
endlocal
